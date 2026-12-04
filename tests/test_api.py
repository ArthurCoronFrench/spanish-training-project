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
