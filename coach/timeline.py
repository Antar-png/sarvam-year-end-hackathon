"""Shows both logs together, in the order things happened."""
import json

from .report import rupees


def short(text, size=90):
    text = " ".join(str(text or "").split())
    return text if len(text) <= size else text[:size - 1] + "…"


def as_text(api_calls, events):
    if not api_calls and not events:
        return "Nothing recorded yet. Start with: .venv/bin/python -m coach record"
    rows, made_by = [], {}
    for call in api_calls:
        try:
            reply = json.loads(call["reply"])
        except ValueError:
            reply = {}
        reply = reply if isinstance(reply, dict) else {}
        message = ((reply.get("choices") or [{}])[0].get("message")) or reply
        tools = message.get("tool_calls") or []
        if call["request_id"]:
            made_by[call["request_id"]] = call["id"]
        for tool in tools:
            made_by[tool.get("id")] = call["id"]
        answer = (message.get("content") or "").strip() or ", ".join(
            "use " + (t.get("name") or (t.get("function") or {}).get("name") or "tool") for t in tools)
        if not answer:
            answers = reply.get("answers")
            answer = json.dumps(answers, ensure_ascii=False) if answers else call["reply"]
        cost = "cost unknown" if call["cost"] is None else rupees(call["cost"])
        problem = f" | PROBLEM: {call['problem']}" if call["problem"] else ""
        rows.append((call["time"], f"{call['time'][11:19]}  API #{call['id']}  {call['app']} -> "
                     f"{call['model'] or call['path']}  {cost}{problem}\n            reply: {short(answer)}"))
    for event in events:
        link = f"  (from API #{made_by[event['link']]})" if event["link"] in made_by else ""
        rows.append((event["time"], f"{event['time'][11:19]}  APP     {event['app']} "
                     f"[{event['kind'] or 'event'}] {short(event['summary'] or event['data'])}{link}"))
    return "Times are in UTC.\n" + "\n".join(text for _, text in sorted(rows, key=lambda r: r[0]))
