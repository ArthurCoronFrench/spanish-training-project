import json

from app.grading import grade_item


def test_reading_grades_every_question():
    p = {"questions": [{"answer": "a"}, {"answer": "b"}]}
    assert grade_item("text", p, json.dumps(["a", "b"]))[0] == "exact"
    verdict, _, marks = grade_item("text", p, json.dumps(["a", "x"]))
    assert verdict == "wrong" and marks == [True, False]
    assert grade_item("text", p, "not json")[0] == "wrong"


def test_dictation_ignores_punctuation_and_case():
    p = {"answer": "¿Qué hiciste el fin de semana?"}
    assert grade_item("dictation", p, "¿Qué hiciste el fin de semana")[0] == "exact"
    assert grade_item("dictation", p, "que hiciste el fin de semana")[0] == "accent"
    assert grade_item("dictation", p, "que hicieron el fin")[0] == "wrong"


def test_speaking_scores_recognised_words():
    p = {"answer": "Hace tiempo que no veo un partido en directo."}
    assert grade_item("speak", p, "hace tiempo que no veo un partido en directo")[0] == "exact"
    assert grade_item("speak", p, "hace tiempo veo partido")[0] == "wrong"
