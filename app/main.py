import hashlib
import json
import random
import tempfile
from collections import Counter
from contextlib import asynccontextmanager
from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import func
from sqlmodel import Session, select

from . import llm, speech
from .grading import grade_item, speak_score
from .models import Card, Item, Review, User, Writing, engine, init_db
from .config import settings
from .srs import CardState
from .srs import review as srs_review
from .timeutil import day_of, today

XP = {"exact": 10, "accent": 7, "wrong": 2}


@asynccontextmanager
async def lifespan(_):
    init_db()
    yield


app = FastAPI(title="Español Diario", lifespan=lifespan)


def db():
    with Session(engine) as s:
        yield s


def _content(name: str):
    return json.loads(Path("content", name).read_text(encoding="utf-8"))


def _public(it: Item) -> dict:
    """Item as sent to the client: answers never leave the server."""
    p = json.loads(it.payload)
    p.pop("answer", None)
    for q in p.get("questions", []):
        q.pop("answer", None)
    return {"id": it.id, "kind": it.kind, "tag": it.tag, "cefr": it.cefr, "payload": p}


@app.post("/api/users")
def get_or_create_user(name: str, s: Session = Depends(db)):
    u = s.exec(select(User).where(User.name == name)).first()
    if not u:
        u = User(name=name)
        s.add(u); s.commit(); s.refresh(u)
    return u


@app.get("/api/rules")
def rules():
    return _content("rules.json")


@app.get("/api/sheet")
def sheet():
    return _content("sheet.json")


@app.get("/api/session/{user_id}")
def session(user_id: int, n: int = 20, s: Session = Depends(db)):
    """~60% due reviews (oldest first), the rest new items; shuffled to interleave skills."""
    due = s.exec(select(Card).where(Card.user_id == user_id, Card.due <= today())
                 .order_by(Card.due).limit(n * 6 // 10)).all()
    seen = select(Card.item_id).where(Card.user_id == user_id)
    new = s.exec(select(Item).where(Item.id.not_in(seen)).order_by(func.random()).limit(n - len(due))).all()
    items = [s.get(Item, c.item_id) for c in due] + list(new)
    random.shuffle(items)
    return [_public(i) for i in items]


class Answer(BaseModel):
    user_id: int
    item_id: str
    given: str
    ms: int | None = None


@app.post("/api/answer")
def answer(a: Answer, s: Session = Depends(db)):
    item = s.get(Item, a.item_id)
    if not item:
        raise HTTPException(404, "unknown item")
    p = json.loads(item.payload)
    verdict, expected, detail = grade_item(item.kind, p, a.given)
    ok = verdict != "wrong"
    card = s.get(Card, (a.user_id, a.item_id)) or Card(user_id=a.user_id, item_id=a.item_id)
    new = srs_review(CardState(card.ease, card.interval, card.reps, card.lapses, card.due), ok, today())
    card.ease, card.interval, card.reps, card.lapses, card.due = new.ease, new.interval, new.reps, new.lapses, new.due
    s.add(card)
    s.add(Review(user_id=a.user_id, item_id=a.item_id, correct=ok, verdict=verdict, xp=XP[verdict], ms=a.ms))
    s.commit()
    return {"verdict": verdict, "answer": expected, "detail": detail, "xp": XP[verdict],
            "explain": p.get("why"), "next_due": new.due}


@app.get("/api/stats/{user_id}")
def stats(user_id: int, s: Session = Depends(db)):
    d = today()
    by_day = Counter()
    for r in s.exec(select(Review).where(Review.user_id == user_id)).all():
        by_day[day_of(r.at)] += r.xp
    cur, streak = (d if by_day[d] else d - 1), 0
    while by_day[cur]:
        streak += 1
        cur -= 1
    wrong = s.exec(select(Item.tag).join(Review, Review.item_id == Item.id)
                   .where(Review.user_id == user_id, Review.verdict == "wrong")).all()
    seen = select(Card.item_id).where(Card.user_id == user_id)
    return {
        "xp": sum(by_day.values()), "today": by_day[d], "streak": streak,
        "days": [by_day[d - 13 + i] for i in range(14)],
        "weak": Counter(t for t in wrong if t).most_common(3),
        "due": len(s.exec(select(Card).where(Card.user_id == user_id, Card.due <= d)).all()),
        "new": s.exec(select(func.count()).select_from(Item).where(Item.id.not_in(seen))).one(),
    }


class Essay(BaseModel):
    user_id: int
    text: str
    level: str = "B2"
    help_lang: str = "English"


@app.post("/api/writing")
async def writing(e: Essay, s: Session = Depends(db)):
    """LLM correction. Every error becomes a 'fix' card due today, so it comes back in the next session."""
    try:
        res = await llm.correct_writing(e.text, e.level, e.help_lang)
    except httpx.HTTPError as ex:  # server down, model not pulled, timeout...
        body = getattr(getattr(ex, "response", None), "text", "") or ""
        raise HTTPException(503, f"{settings.llm_base_url} (model {settings.llm_model}): {type(ex).__name__}: {ex} {body[:200]}".strip())
    except (ValueError, KeyError, TypeError) as ex:
        raise HTTPException(502, f"The model returned unusable output: {ex}")
    new = 0
    for err in res.get("errors", []):
        if not isinstance(err, dict):
            continue
        span, fix = (err.get("span") or "").strip(), (err.get("fix") or "").strip()
        if not span or not fix or span == fix:
            continue
        iid = "w:" + hashlib.sha1(f"{span}|{fix}".encode()).hexdigest()[:10]
        if not s.get(Item, iid):
            s.add(Item(id=iid, kind="fix", tag=err.get("tag"), cefr=e.level,
                       payload=json.dumps({"wrong": span, "answer": fix, "why": err.get("why", "")}, ensure_ascii=False)))
        if not s.get(Card, (e.user_id, iid)):
            s.add(Card(user_id=e.user_id, item_id=iid, due=today()))
            new += 1
    s.add(Writing(user_id=e.user_id, text=e.text, result=json.dumps(res, ensure_ascii=False)))
    s.commit()
    return {**res, "new_cards": new}


@app.post("/api/speaking")
async def speaking(target: str, audio: UploadFile):
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
        f.write(await audio.read())
    try:
        heard = speech.transcribe(f.name)
    except Exception as ex:  # missing package, model download failure, undecodable audio...
        raise HTTPException(503, f"Speech model unavailable: {type(ex).__name__}: {ex}")
    finally:
        Path(f.name).unlink(missing_ok=True)
    return {"heard": heard, "score": speak_score(target, heard)}


@app.get("/api/tts")
def tts(text: str):
    out = speech.audio_path(text)
    if not out.exists():
        try:
            speech.synthesize(text, out)
        except Exception as ex:
            raise HTTPException(503, f"Piper unavailable: {ex}")
    return FileResponse(out, media_type="audio/wav")


if Path("static").exists():
    app.mount("/", StaticFiles(directory="static", html=True), name="static")
