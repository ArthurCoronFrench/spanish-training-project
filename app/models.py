from datetime import datetime, timezone
from pathlib import Path

from sqlmodel import Field, SQLModel, create_engine

from .config import settings


def utcnow() -> datetime:
    return datetime.now(timezone.utc)  # recent SQLModel versions reject naive datetimes


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    help_lang: str = "en"


class Item(SQLModel, table=True):
    id: str = Field(primary_key=True)  # "c:serEvt", "k:tener:2", "v:arbitro"
    kind: str  # vocab | cloze | conj | order | text | audio
    tag: str | None = None  # grammar rule or theme
    cefr: str = "B1"
    payload: str  # JSON; "answer" is stripped before it reaches the client


class Card(SQLModel, table=True):
    user_id: int = Field(foreign_key="user.id", primary_key=True)
    item_id: str = Field(foreign_key="item.id", primary_key=True)
    ease: float = 2.3
    interval: int = 0
    reps: int = 0
    lapses: int = 0
    due: int = 0


class Review(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    item_id: str = Field(foreign_key="item.id")
    at: datetime = Field(default_factory=utcnow)
    correct: bool
    verdict: str = ""
    xp: int = 0
    ms: int | None = None


class Writing(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id")
    at: datetime = Field(default_factory=utcnow)
    text: str
    result: str  # JSON returned by the LLM


engine = create_engine(settings.db_url, connect_args={"check_same_thread": False})


def init_db() -> None:
    Path("data").mkdir(exist_ok=True)
    SQLModel.metadata.create_all(engine)
