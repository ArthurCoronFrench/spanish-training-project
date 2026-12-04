"""Deterministic generators: conjugations are computed, never left to an LLM.
Covers regular verbs, yo-go / c->zc verbs (via the YO table) and a few fully irregular ones.
Stem-changing verbs (pensar, sentir...) must be added to SPECIAL."""
PERSONS = ["yo", "tú", "él/ella", "nosotros", "vosotros", "ellos/ellas"]
_AR = ["e", "es", "e", "emos", "éis", "en"]
_ER = ["a", "as", "a", "amos", "áis", "an"]

YO = {  # verb -> yo-form, present indicative
    "tener": "tengo", "hacer": "hago", "venir": "vengo", "salir": "salgo", "poner": "pongo",
    "decir": "digo", "conocer": "conozco", "pedir": "pido", "traer": "traigo", "oír": "oigo",
    "hablar": "hablo", "comer": "como", "vivir": "vivo", "trabajar": "trabajo", "escribir": "escribo",
}
SPECIAL = {
    "ser": ["sea", "seas", "sea", "seamos", "seáis", "sean"],
    "estar": ["esté", "estés", "esté", "estemos", "estéis", "estén"],
    "ir": ["vaya", "vayas", "vaya", "vayamos", "vayáis", "vayan"],
    "saber": ["sepa", "sepas", "sepa", "sepamos", "sepáis", "sepan"],
    "dar": ["dé", "des", "dé", "demos", "deis", "den"],
    "haber": ["haya", "hayas", "haya", "hayamos", "hayáis", "hayan"],
}


def present_subjunctive(verb: str, yo: str, person: int) -> str:
    if verb in SPECIAL:
        return SPECIAL[verb][person]
    endings = _AR if verb.endswith("ar") else _ER
    return yo[:-1] + endings[person]


def conjugation_items():
    """Yield seed rows for every verb x person."""
    for verb in [*YO, *SPECIAL]:
        for p, who in enumerate(PERSONS):
            yield {
                "id": f"k:{verb}:{p}", "kind": "conj", "tag": "k", "cefr": "B1",
                "payload": {"verb": verb, "person": who, "answer": present_subjunctive(verb, YO.get(verb, ""), p)},
            }
