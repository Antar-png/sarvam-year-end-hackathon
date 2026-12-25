"""Estimates the next 7 days. Plain sums only, no AI.

Estimate: the total of the last 7 full days. A full week always has one of each weekday.
Range:    6 x the usual difference between days, up and down.
Both were chosen by trying a few simple methods on pretend apps. See README.md.
"""
import csv
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from statistics import stdev

from ..shared.days import india_day, india_today

WEEK = 7
SWING = 6


def read_days(path, today=None):
    """Read a file with `day,cost` on each line, like 2026-12-20,4.50"""
    today, days = today or india_today(), {}
    with open(path, newline="", encoding="utf-8-sig") as file:
        for number, row in enumerate(csv.reader(file), 1):
            if not row or row[0].startswith("#") or row[0].strip().lower() == "day":
                continue
            try:
                day, cost = date.fromisoformat(row[0].strip()), Decimal(row[1].strip())
                good = len(row) == 2 and cost.is_finite() and cost >= 0
            except (ValueError, IndexError, InvalidOperation):
                good = False
            if not good:
                raise ValueError(f"Line {number} should look like 2026-12-20,4.50")
            if day >= today:
                raise ValueError(f"Line {number}: {day} isn't over yet. Use only full past days.")
            if day in days:
                raise ValueError(f"Line {number}: {day} is there twice.")
            days[day] = cost
    if not days:
        raise ValueError("There are no days in that file.")
    return days


def daily_costs(calls, typed, today):
    """[(day, cost, typed in?)] with no gaps. A quiet day costs 0. Today isn't over, so it is left out.

    Typed days win: they are full days, but the first recorded day may have started late.
    """
    apps = {}
    for call in calls:
        day, days = india_day(call["time"]), apps.setdefault(call["app"], {})
        if day < today:
            days[day] = days.get(day, Decimal(0)) + (call["cost"] or 0)
    known = {}
    for app in {*apps, *typed}:  # app by app, so one app's typed days can't hide another app's calls
        for day, cost in {**apps.get(app, {}), **typed.get(app, {})}.items():
            known[day] = known.get(day, Decimal(0)) + cost
    typed = {day for days in typed.values() for day in days}
    if not known:
        return []
    first, count = min(known), (max(known) - min(known)).days + 1
    return [(day, known.get(day, Decimal(0)), day in typed)
            for day in (first + timedelta(n) for n in range(count))]


def estimate(costs):
    """(low, middle, high) for the next 7 days, from the days before."""
    middle = sum(costs[-WEEK:], Decimal(0))
    swing = SWING * stdev(costs[-2 * WEEK:])
    return max(middle - swing, Decimal(0)), middle, middle + swing


def predict(app, store, today=None):
    """`app` None means all apps together. Saves the forecast and gives it back."""
    calls = store.api(app)
    days = daily_costs(calls, store.typed_days(app), today or india_today())
    if len(days) < WEEK:
        raise ValueError(f"A forecast needs {WEEK} full days, and there are {len(days)}. Wait a little, "
                         "or type in older days with --days FILE.")
    costs, last = [cost for _, cost, _ in days], days[-1][0]
    low, middle, high = estimate(costs)
    result = {
        "from": str(last + timedelta(1)), "to": str(last + timedelta(WEEK)),
        "low": float(low), "cost": float(middle), "high": float(high),
        "week_before": None, "check": None, "if_fixed": None,
        "calls_with_unknown_cost": sum(c["cost"] is None and c["status"] == 200 and
                                       0 <= (last - india_day(c["time"])).days < WEEK for c in calls),
        "days": [{"day": str(day), "cost": float(cost), "typed_in": typed} for day, cost, typed in days[-28:]]}
    if len(costs) >= 2 * WEEK:
        # Honest check: hide the last week, predict it, then compare with what really happened.
        was_low, was_middle, was_high = estimate(costs[:-WEEK])
        result["week_before"] = float(sum(costs[-2 * WEEK:-WEEK]))
        result["check"] = {"low": float(was_low), "predicted": float(was_middle), "high": float(was_high),
                           "real": float(middle), "in_range": bool(was_low <= middle <= was_high)}
    findings, runs = store.waste(app)
    spent = sum((c["cost"] or 0 for c in calls), Decimal(0))
    if runs and spent:
        wasted = min(sum((f["saving"] for f in findings), Decimal(0)) / spent, Decimal(1))
        result["if_fixed"] = float(middle * (1 - wasted))
    store.save_forecast(app, result)
    return result
