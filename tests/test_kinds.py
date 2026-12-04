import json

from app.grading import grade_item


def test_reading_grades_every_question():
    p = {"questions": [{"answer": "a"}, {"answer": "b"}]}
    assert grade_item("text", p, json.dumps(["a", "b"]))[0] == "exact"
    verdict, _, marks = grade_item("text", p, json.dumps(["a", "x"]))
    assert verdict == "wrong" and marks == [True, False]
    assert grade_item("text", p, "not json")[0] == "wrong"
