import os
import tempfile

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("sqlmodel")
pytest.importorskip("httpx")


@pytest.fixture(scope="module")
def client():
    os.environ["DB_URL"] = f"sqlite:///{tempfile.mkdtemp()}/t.db"
    from fastapi.testclient import TestClient

    from app.main import app
    from scripts import seed

    seed.main()
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="module")
def uid(client):
    return client.post("/api/users", params={"name": "t"}).json()["id"]


def test_session_hides_answers_and_grading_feeds_stats(client, uid):
    items = client.get(f"/api/session/{uid}").json()
    assert items and all("answer" not in i["payload"] for i in items)
    it = next(i for i in items if i["kind"] in ("vocab", "cloze", "conj"))
    r = client.post("/api/answer", json={"user_id": uid, "item_id": it["id"], "given": "zzz"}).json()
    assert r["verdict"] == "wrong" and r["xp"] == 2
    st = client.get(f"/api/stats/{uid}").json()
    assert st["today"] == 2 and st["weak"]


def test_writing_errors_become_review_cards(client, uid, monkeypatch):
    from app import llm

    async def fake(text, level, help_lang):
        return {"corrected": "Estoy bien.", "natural": "Estoy bien.",
                "errors": [{"span": "soy bien", "fix": "estoy bien", "tag": "ser_estar", "why": "estar"}]}

    monkeypatch.setattr(llm, "correct_writing", fake)
    r = client.post("/api/writing", json={"user_id": uid, "text": "Soy bien."}).json()
    assert r["new_cards"] == 1
    again = client.post("/api/writing", json={"user_id": uid, "text": "Soy bien."}).json()
    assert again["new_cards"] == 0  # same mistake: no duplicate card
    items = client.get(f"/api/session/{uid}", params={"n": 60}).json()
    fix = next(i for i in items if i["kind"] == "fix")
    assert fix["payload"]["wrong"] == "soy bien" and "answer" not in fix["payload"]
