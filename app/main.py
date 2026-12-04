import hashlib
import json
import tempfile
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlmodel import Session, select

from . import llm, speech
from .grading import grade_typed
from .models import Card, Item, Review, User, engine, init_db
from .srs import CardState
from .srs import review as srs_review


@asynccontextmanager
async def lifespan(_):
    init_db()
    yield


app = FastAPI(title="Español Diario", lifespan=lifespan)
today = lambda: int(time.time() // 86400)


def db():
    with Session(engine) as s:
        yield s


@app.post("/api/users")
def create_user(name: str, help_lang: str = "en", s: Session = Depends(db)):
    u = User(name=name, help_lang=help_lang)
    s.add(u); s.commit(); s.refresh(u)
    return u


@app.get("/api/session/{user_id}")
def session(user_id: int, n: int = 20, s: Session = Depends(db)):
    """~60% due reviews (oldest first), the rest new items."""
    due = s.exec(select(Card).where(Card.user_id == user_id, Card.due <= today(), Card.reps >= 0)
                 .order_by(Card.due).limit(n * 6 // 10)).all()
    ids = [c.item_id for c in due]
    seen = select(Card.item_id).where(Card.user_id == user_id)
    new = s.exec(select(Item).where(Item.id.not_in(seen)).limit(n - len(ids))).all()
    items = [s.get(Item, i) for i in ids] + list(new)
    out = []
    for it in items:
        p = json.loads(it.payload)
        p.pop("answer", None)
        out.append({"id": it.id, "kind": it.kind, "tag": it.tag, "payload": p})
    return out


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
    expected = str(json.loads(item.payload)["answer"])
    verdict = grade_typed(a.given, expected, vocab=item.kind == "vocab")
    ok = verdict != "wrong"
    card = s.get(Card, (a.user_id, a.item_id)) or Card(user_id=a.user_id, item_id=a.item_id)
    new = srs_review(CardState(card.ease, card.interval, card.reps, card.lapses, card.due), ok, today())
    card.ease, card.interval, card.reps, card.lapses, card.due = new.ease, new.interval, new.reps, new.lapses, new.due
    s.add(card); s.add(Review(user_id=a.user_id, item_id=a.item_id, correct=ok, ms=a.ms)); s.commit()
    return {"verdict": verdict, "answer": expected, "next_due": new.due}


class Essay(BaseModel):
    text: str
    level: str = "B2"
    help_lang: str = "English"


@app.post("/api/writing")
async def writing(e: Essay):
    return await llm.correct_writing(e.text, e.level, e.help_lang)


@app.post("/api/speaking")
async def speaking(target: str, audio: UploadFile):
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
        f.write(await audio.read())
    try:
        heard = speech.transcribe(f.name)
    finally:
        Path(f.name).unlink(missing_ok=True)
    return {"heard": heard, "score": speech.speak_score(target, heard)}


@app.get("/api/tts")
def tts(text: str):
    out = Path("data/audio") / (hashlib.sha1(text.encode()).hexdigest()[:16] + ".wav")
    if not out.exists():
        speech.synthesize(text, out)
    return FileResponse(out, media_type="audio/wav")


if Path("static").exists():  # drop the web app (index.html) here
    app.mount("/", StaticFiles(directory="static", html=True), name="static")
