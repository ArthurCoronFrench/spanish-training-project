"""Turn a Spanish source text into a validated reading item (LLM-assisted, runs on your local model).

    python -m scripts.make_reading source.txt "Title" B2 > content/items/reading_extra.json

Review the output before committing it. Use sources whose licence allows it (Wikinews, Tatoeba: CC BY).
"""
import asyncio
import json
import sys
from pathlib import Path

from app import llm

PROMPT = ("Write 3 multiple-choice comprehension questions (3 options each) about this Spanish text, "
          "answerable from the text only. JSON only: "
          '{"questions":[{"q":str,"options":[str,str,str],"answer":str}]}')


def valid(qs) -> bool:
    return bool(qs) and all(q["answer"] in q["options"] and len(set(q["options"])) == 3 for q in qs)


async def main(path: str, title: str, cefr: str = "B2") -> None:
    text = Path(path).read_text(encoding="utf-8").strip()
    for _ in range(3):
        try:
            raw = await llm.chat([{"role": "system", "content": PROMPT}, {"role": "user", "content": text}], json_mode=True)
            qs = json.loads(raw)["questions"]
            if valid(qs):
                item = {"id": "t:" + title.lower().replace(" ", "-"), "kind": "text", "tag": "reading", "cefr": cefr,
                        "payload": {"title": title, "text": text, "questions": qs}}
                print(json.dumps([item], ensure_ascii=False, indent=1))
                return
        except (KeyError, TypeError, ValueError):
            pass
    sys.exit("The model's output failed validation 3 times; try a larger model.")


if __name__ == "__main__":
    asyncio.run(main(*sys.argv[1:4]))
