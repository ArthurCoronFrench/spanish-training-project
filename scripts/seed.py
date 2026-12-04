"""Load every content/items/*.json (plus generated conjugations) into the database."""
import json
from pathlib import Path

from sqlmodel import Session

from app.generators import conjugation_items
from app.models import Item, engine, init_db


def main() -> None:
    init_db()
    rows = list(conjugation_items())
    for f in sorted(Path("content/items").glob("*.json")):
        rows += json.loads(f.read_text(encoding="utf-8"))
    with Session(engine) as s:
        for r in rows:
            s.merge(Item(id=r["id"], kind=r["kind"], tag=r.get("tag"), cefr=r.get("cefr", "B1"),
                         payload=json.dumps(r["payload"], ensure_ascii=False)))
        s.commit()
    print(f"{len(rows)} items loaded")


if __name__ == "__main__":
    main()
