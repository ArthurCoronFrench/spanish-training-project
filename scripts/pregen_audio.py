"""Pre-generate the audio of every dictation / speaking item with Piper, so sessions start instantly.

    python -m scripts.pregen_audio
"""
import json
from pathlib import Path

from app import speech


def main() -> None:
    for f in sorted(Path("content/items").glob("*.json")):
        for it in json.loads(f.read_text(encoding="utf-8")):
            text = it["payload"].get("text")
            if it["kind"] in ("dictation", "speak") and text:
                out = speech.audio_path(text)
                if not out.exists():
                    speech.synthesize(text, out)
                    print("generated", out.name)


if __name__ == "__main__":
    main()
