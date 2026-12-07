import hashlib
import subprocess
import sys
from pathlib import Path

from .config import settings

_whisper = None


def transcribe(path: str) -> str:
    """Speech-to-text with faster-whisper (CPU int8 works on a small GPU laptop)."""
    global _whisper
    from faster_whisper import WhisperModel  # optional dependency

    if _whisper is None:
        _whisper = WhisperModel(settings.whisper_model, device=settings.whisper_device, compute_type="int8")
    segments, _ = _whisper.transcribe(path, language="es", vad_filter=True)
    return " ".join(s.text.strip() for s in segments)


def synthesize(text: str, out: Path) -> Path:
    """Text-to-speech with Piper. PIPER_VOICE = path to the voice's .onnx file (or a bare voice name)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    voice = Path(settings.piper_voice)
    errors = []
    for module in ("piper_tts", "piper"):  # recent releases renamed the module
        cmd = [sys.executable, "-m", module, "-m", voice.stem, "--data-dir", str(voice.parent), "-f", str(out), "--", text]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode == 0:
            return out
        errors.append(r.stderr.decode("utf-8", "ignore")[-200:])
    raise RuntimeError("Piper failed: " + " | ".join(errors))


def audio_path(text: str) -> Path:
    """Stable cache path for the audio of a sentence (shared by the API and the pre-generation script)."""
    return Path("data/audio") / (hashlib.sha1(text.encode("utf-8")).hexdigest()[:16] + ".wav")
