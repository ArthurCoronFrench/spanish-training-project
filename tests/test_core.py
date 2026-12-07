from app.generators import YO, present_subjunctive
from app.grading import grade_typed
from app.srs import CardState, review


def test_srs_growth_and_lapse():
    c = review(CardState(), True, 100)
    assert (c.interval, c.due) == (1, 101)
    c = review(c, True, 101)
    assert c.interval == 3
    c = review(c, False, 104)
    assert (c.reps, c.due, c.lapses) == (0, 104, 1)


def test_subjunctive_generator():
    assert present_subjunctive("tener", YO["tener"], 1) == "tengas"
    assert present_subjunctive("hablar", YO["hablar"], 4) == "habléis"
    assert present_subjunctive("conocer", YO["conocer"], 0) == "conozca"
    assert present_subjunctive("ir", "", 3) == "vayamos"


def test_grading():
    assert grade_typed("arbitro", "el árbitro", vocab=True) == "accent"
    assert grade_typed("el árbitro", "árbitro", vocab=True) == "exact"
    assert grade_typed("ano", "año") == "wrong"


def test_day_of_accepts_naive_and_aware_datetimes():
    from datetime import datetime, timedelta, timezone

    from app.timeutil import day_of

    naive = datetime(2026, 12, 7, 23, 30)
    aware = datetime(2026, 12, 8, 0, 30, tzinfo=timezone(timedelta(hours=1)))  # 23:30 UTC on the 7th
    assert day_of(naive) == day_of(aware)
