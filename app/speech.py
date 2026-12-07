import hashlib
import re
import subprocess
from difflib import SequenceMatcher
from pathlib import Path

from .config import settings

_whisper = None


def transcribe(path: str) -> str:
    """Speech-to-text with faster-whisper (CPU int8 works on a small GPU laptop)."""
    global _whisper
    from faster_whisper import WhisperModel  # optional dependency

    if _whisper is None:
        _whisper = WhisperModel(settings.whisper_model, device="auto", compute_type="int8")
    segments, _ = _whisper.transcribe(path, language="es", vad_filter=True)
    return " ".join(s.text.strip() for s in segments)


def speak_score(target: str, heard: str) -> float:
    """Rough proxy: word-level similarity between the target and the ASR transcript (0..1)."""
    words = lambda s: re.findall(r"\w+", s.lower())
    return SequenceMatcher(None, words(target), words(heard)).ratio()


def synthesize(text: str, out: Path) -> Path:
    """Text-to-speech with the Piper CLI (es_ES voice)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["piper", "--model", settings.piper_voice, "--output_file", str(out)],
                   input=text.encode("utf-8"), check=True)
    return out


def audio_path(text: str) -> Path:
    """Stable cache path for the audio of a sentence (shared by the API and the pre-generation script)."""
    return Path("data/audio") / (hashlib.sha1(text.encode("utf-8")).hexdigest()[:16] + ".wav")
