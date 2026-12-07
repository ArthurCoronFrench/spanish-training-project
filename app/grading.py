import json
import re
import unicodedata
from difflib import SequenceMatcher

_ART = re.compile(r"^(el|la|los|las|un|una) ")


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def strip_accents(s: str) -> str:
    s = s.replace("ñ", "\0")  # keep ñ: año != ano
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return s.replace("\0", "ñ")


def grade_typed(given: str, expected: str, vocab: bool = False) -> str:
    """'exact', 'accent' (right word, wrong accents) or 'wrong'."""
    g, e = norm(given), norm(expected)
    if vocab:
        g, e = _ART.sub("", g), _ART.sub("", e)
    if g == e:
        return "exact"
    return "accent" if strip_accents(g) == strip_accents(e) else "wrong"


_model = None


def similarity(a: str, b: str) -> float:
    """Semantic similarity (0..1) to accept 'right but different' translations."""
    global _model
    from sentence_transformers import SentenceTransformer, util  # optional dependency

    if _model is None:
        _model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    return float(util.cos_sim(*_model.encode([a, b])))


GRADERS = {}


def grader(kind: str):
    """Register a grading function for an item kind: fn(payload, given) -> (verdict, expected, detail)."""
    def deco(fn):
        GRADERS[kind] = fn
        return fn
    return deco


def grade_item(kind: str, payload: dict, given: str):
    """Verdict is 'exact', 'accent' (right, but accents/approximate) or 'wrong'."""
    if kind in GRADERS:
        return GRADERS[kind](payload, given)
    expected = str(payload["answer"])
    return grade_typed(given, expected, vocab=kind == "vocab"), expected, None


@grader("text")
def _grade_text(payload, given):
    """Reading comprehension: `given` is a JSON list with the chosen option of each question."""
    want = [q["answer"] for q in payload["questions"]]
    try:
        got = json.loads(given)
    except ValueError:
        got = []
    marks = [i < len(got) and got[i] == w for i, w in enumerate(want)]
    return ("exact" if all(marks) else "wrong"), want, marks


def _words(s: str) -> list[str]:
    return re.findall(r"\w+", s.lower())


@grader("dictation")
def _grade_dictation(payload, given):
    """Dictation: punctuation and case don't matter; wrong accents only are 'accent' (half-right)."""
    expected = str(payload["answer"])
    g, e = " ".join(_words(given)), " ".join(_words(expected))
    return ("exact" if g == e else "accent" if strip_accents(g) == strip_accents(e) else "wrong"), expected, None


def speak_score(target: str, heard: str) -> float:
    """Word-level similarity between the target sentence and the ASR transcript (0..1)."""
    return SequenceMatcher(None, _words(target), _words(heard)).ratio()


@grader("speak")
def _grade_speak(payload, given):
    """Shadowing: `given` is what Whisper heard. Proxy for pronunciation = words recognised, in order."""
    expected = str(payload["answer"])
    r = speak_score(expected, given)
    return ("exact" if r >= 0.85 else "accent" if r >= 0.65 else "wrong"), expected, round(r, 2)
