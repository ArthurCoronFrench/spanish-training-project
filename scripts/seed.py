"""Load content/seed.json + generated conjugations into the database."""
import json
import sys
from pathlib import Path

from sqlmodel import Session

from app.generators import conjugation_items
from app.models import Item, engine, init_db


def main(path: str = "content/seed.json") -> None:
    init_db()
    rows = json.loads(Path(path).read_text(encoding="utf-8")) + list(conjugation_items())
    with Session(engine) as s:
        for r in rows:
            s.merge(Item(id=r["id"], kind=r["kind"], tag=r.get("tag"), cefr=r.get("cefr", "B1"),
                         payload=json.dumps(r["payload"], ensure_ascii=False)))
        s.commit()
    print(f"{len(rows)} items loaded")


if __name__ == "__main__":
    main(*sys.argv[1:])
