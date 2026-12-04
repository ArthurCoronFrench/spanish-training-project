import re
import unicodedata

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
