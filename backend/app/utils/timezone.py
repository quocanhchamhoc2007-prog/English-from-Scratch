from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

from app.core.config import get_settings


def get_tz() -> ZoneInfo:
    return ZoneInfo(get_settings().TIMEZONE)


def now_vn() -> datetime:
    """Return current timezone-aware datetime in Asia/Ho_Chi_Minh."""
    return datetime.now(get_tz())


def today_vn() -> date:
    """Return today's calendar date in Asia/Ho_Chi_Minh."""
    return now_vn().date()


def utc_now_naive() -> datetime:
    """Return UTC naive datetime for consistent DB DATETIME storage."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
