"""Everything the web page needs, as one JSON file. The shape is explained in DATA.md."""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from ..shared.reading import answer_of

INDIA = timezone(timedelta(hours=5, minutes=30))
COACH = "money-coach"  # our own AI calls, always shown apart from the user's spending


def total(calls):
    return {"calls": len(calls),
            "cost": float(sum((c["cost"] or 0 for c in calls), Decimal(0))),
            "calls_with_unknown_cost": sum(c["cost"] is None and c["status"] == 200 for c in calls)}


def group(calls, key):
    groups = {}
    for call in calls:
        groups.setdefault(key(call), []).append(call)
    return groups


def app_data(app, calls, saved):
    card = saved["card"] if saved else {}
    by_task = group(calls, lambda c: c["task"] or "not matched yet")
    about = {t["name"]: t["description"] for t in card.get("tasks", [])}
    names = [*about, *(n for n in by_task if n not in about)]
    return {"id": app, "type": card.get("type"), "about": card.get("about"),
            "unsure": card.get("unsure", []), "studied": bool(saved),
            "confirmed": bool(saved and saved["confirmed"]), **total(calls),
            "tasks": [{"name": n, "description": about.get(n), **total(by_task.get(n, []))} for n in names]}


def build(store, ledger, app=None, demo=False):
    calls, events = store.api(app), store.product(app)
    made_by, timeline = {}, []
    for call in calls:
        answer = answer_of(call)
        for link in (call["request_id"], *(t["id"] for t in answer["tools"])):
            made_by[link] = call["id"]
        timeline.append({
            "source": "sarvam", "time": call["time"], "app": call["app"], "call": call["id"],
            "model": call["model"], "task": call["task"], "task_sure": call["task_sure"],
            "asked": call["asked"][:500], "reply": answer["text"][:500],
            "tools": [t["name"] for t in answer["tools"]],
            "tokens": {"in": call["input_tokens"], "reused": call["cached_tokens"],
                       "out": call["output_tokens"], "thinking": call["thinking_tokens"]},
            "seconds": call["total_seconds"], "problem": call["problem"],
            "cost": None if call["cost"] is None else float(call["cost"])})
    for event in events:
        timeline.append({"source": "app", "time": event["time"], "app": event["app"],
                         "action": event["kind"], "summary": (event["summary"] or "")[:500],
                         "session": event["session"],
                         "caused_by_call": made_by.get(event["link"]) if event["link"] else None})
    problems = [c for c in calls if c["problem"]]
    days = group(calls, lambda c: datetime.fromisoformat(c["time"]).astimezone(INDIA).date().isoformat())
    apps = group(calls, lambda c: c["app"])
    return {
        "demo": demo, "made_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "currency": "INR", "before_gst": True,
        "totals": {**total(calls), "problem_calls": len(problems), "problem_cost": total(problems)["cost"],
                   # Our own costs aren't split by app, so a one-app file leaves this empty.
                   "coach_cost": None if app else total([{**c, "status": 200} for c in ledger.calls()
                                        if c["label"] == COACH])["cost"]},
        "days": [{"day": day, **total(group_)} for day, group_ in sorted(days.items())],
        "apps": sorted((app_data(a, c, store.card(a)) for a, c in apps.items()), key=lambda a: -a["cost"]),
        "timeline": sorted(timeline, key=lambda row: row["time"]),
        "waste": None, "advice": None, "forecast": None,
    }
