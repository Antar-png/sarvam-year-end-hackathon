"""Which day a call belongs to. Days are Indian days, so a day's total matches the user's day."""
from datetime import datetime, timedelta, timezone

INDIA = timezone(timedelta(hours=5, minutes=30))


def india_day(time):
    return datetime.fromisoformat(time).astimezone(INDIA).date()


def india_today():
    return datetime.now(INDIA).date()
