"""Spaced-repetition scheduler (SM-2-lite, same rules as the web prototype).
Keep the `review` signature stable so it can be swapped for FSRS later."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class CardState:
    ease: float = 2.3
    interval: int = 0  # days
    reps: int = 0
    lapses: int = 0
    due: int = 0  # day number (days since epoch)


def review(c: CardState, correct: bool, today: int) -> CardState:
    if correct:
        reps = c.reps + 1
        interval = 1 if reps == 1 else 3 if reps == 2 else round(c.interval * c.ease)
        return replace(c, reps=reps, interval=interval, ease=min(2.8, c.ease + 0.05), due=today + interval)
    return replace(c, reps=0, interval=0, lapses=c.lapses + 1, ease=max(1.3, c.ease - 0.2), due=today)


def is_due(c: CardState, today: int) -> bool:
    return c.due <= today
