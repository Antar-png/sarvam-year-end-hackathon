"""Shows both logs together, in the order things happened."""
from ..shared.prices import rupees
from ..shared.reading import answer_of


def short(text, size=90):
    text = " ".join(str(text or "").split())
    return text if len(text) <= size else text[:size - 1] + "…"


def as_text(api_calls, events):
    if not api_calls and not events:
        return "Nothing recorded yet. Start with: .venv/bin/python -m coach record"
    rows, made_by = [], {}
    for call in api_calls:
        answer = answer_of(call)
        for link in (call["request_id"], *(t["id"] for t in answer["tools"])):
            made_by[link] = call["id"]
        text = answer["text"] or ", ".join(f"use {t['name']}" for t in answer["tools"]) or call["reply"]
        task = f"  for: {call['task']}" if call["task"] else ""
        cost = "cost unknown" if call["cost"] is None else rupees(call["cost"])
        problem = f" | PROBLEM: {call['problem']}" if call["problem"] else ""
        rows.append((call["time"], f"{call['time'][11:19]}  API #{call['id']}  {call['app']} -> "
                     f"{call['model'] or call['path']}  {cost}{task}{problem}\n            reply: {short(text)}"))
    for event in events:
        link = f"  (from API #{made_by[event['link']]})" if event["link"] and event["link"] in made_by else ""
        rows.append((event["time"], f"{event['time'][11:19]}  APP     {event['app']} "
                     f"[{event['kind'] or 'event'}] {short(event['summary'] or event['data'])}{link}"))
    return "Times are in UTC.\n" + "\n".join(text for _, text in sorted(rows, key=lambda r: r[0]))
