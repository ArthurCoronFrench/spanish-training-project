"""Day arithmetic shared by the API and the tests (UTC days since 1970-01-01)."""
import time
from datetime import datetime, timezone

EPOCH = datetime(1970, 1, 1)


def today() -> int:
    return int(time.time() // 86400)


def day_of(dt: datetime) -> int:
    """Day number of a stored datetime, naive (assumed UTC) or timezone-aware."""
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return (dt - EPOCH).days
