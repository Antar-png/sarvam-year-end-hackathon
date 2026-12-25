"""Finds waste. Code finds repeats and does every sum. Prism judges the rest.

Fair rules:
- If Prism isn't sure enough, the call counts as needed.
- No rupee is counted twice, so waste can never be more than what was spent.
- A call too cheap to be worth checking is left alone.
"""
import json
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

from ..shared.prices import MILLION, PRICES
from ..shared.reading import answer_of, load, shrink

PRISM = "sarvam-prism"
SURE_ENOUGH = 0.7
REUSE_SURE = 0.9  # stricter: a wrong saved answer is worse than paying twice
MIN_COST = Decimal("0.002")       # about what one check costs
MIN_THINKING, MIN_ANSWER = 50, 80  # tokens; smaller amounts aren't worth mentioning
# Models where thinking can be switched off with reasoning_effort "none".
CAN_STOP_THINKING = ("sarvam-105b", "gemma4", "deepseekv4.1-flash-1017", "deepseekv4.1-flash-1214",
                     "qwen38-27b")

QUESTIONS = {
    "thinking": {
        "type": "choice", "instructions": "What kind of thinking does this request need?",
        "criteria": {
            "none": "No working out: a greeting, a short customer reply, a known fact, a label, "
                    "a translation, a small edit or a simple sentence",
            "some": "Explaining or writing something longer that needs organising",
            "careful": "Working out: maths, logic, money decisions, planning, comparing, "
                       "writing or fixing code"}},
    "needed": {
        "type": "choice",
        "instructions": "How much of the reply did the person need to get everything they asked for?",
        "criteria": {
            "all": "Nearly all of it. It is short, or its length and detail fit what was asked",
            "half": "About half. The rest repeats, pads or adds things nobody asked for",
            "little": "Only a small part. A sentence or two would have fully answered the request"}},
    "pick": {
        "type": "noul",
        "instructions": "Do the instructions ask the AI only to choose from a fixed set of answers, "
                        "such as yes or no, a category or a score?",
        "criteria": {"true": "The answer must be yes or no, one label from a known list, or a rating on a scale",
                     "false": "The answer is free text, a fact, a name, a translation or something "
                              "written by the AI"}},
}
REUSE = {
    "type": "noul",
    "instructions": "If exactly this request comes again later, maybe from someone else, "
                    "would the same reply still be right?",
    "criteria": {"true": "The right answer stays the same: a fact, a fixed rule, opening hours, a translation",
                 "false": "It depends on who is asking or on the moment: an order, a balance, a delivery, "
                          "news, the time, or something that should be different each time"}}
UNNEEDED = {"half": Decimal("0.5"), "little": Decimal("0.75")}


def summary_for_prism(call):
    request = load(call["request"])
    messages = [m for m in request.get("messages") or [] if isinstance(m, dict)]
    talk = [m for m in messages if m.get("role") != "system"]
    system = next((m.get("content") for m in messages if m.get("role") == "system"), "")
    return json.dumps({
        "instructions": shrink(system, 800),
        "earlier_messages": [shrink(m.get("content"), 200) for m in talk[-4:-1]],
        "request": shrink(call["asked"], 1200), "reply": shrink(answer_of(call)["text"], 3000),
    }, ensure_ascii=False)


def can_judge(call):
    """Prism judges finished chat answers. Tool work, like coding agents do, is left alone."""
    request = load(call["request"])
    return (call["cost"] is not None and call["cost"] >= MIN_COST and call["output_tokens"]
            and not call["problem"] and bool(request.get("messages")) and not request.get("tools")
            and bool(answer_of(call)["text"]))


def repeats(calls):
    """{later call: first call} for identical requests that already had a good answer."""
    first, later = {}, {}
    for call in calls:
        key = (call["path"], call["request"])
        if key in first:
            later[call["id"]] = first[key]
        elif not call["problem"]:
            first[key] = call
    return later


def ask_prism(tracker, call, questions):
    answers = tracker.decide(model=PRISM, label="money-coach", state=summary_for_prism(call),
                             questions=questions).answers
    short = {}
    for name, answer in answers.items():
        short[name] = answer.noul if answer.type == "noul" else [
            answer.choice, answer.probabilities[answer.choice]]
    return short


def judge(call, answers, repeated):
    """Turn Prism's answers into findings. All the money sums are here."""
    cost = call["cost"]
    if cost is None or not cost:
        return []
    if call["problem"] == "hit the length limit before answering":
        return [("no_answer", cost, 1.0)]
    if repeated and answers.get("reuse", 0) >= REUSE_SURE:
        return [("repeat", cost, answers["reuse"])]
    if "pick" not in answers or call["model"] not in PRICES:
        return []
    if answers["pick"] >= SURE_ENOUGH and call["model"] != PRISM:
        saving = cost - call["input_tokens"] * Decimal(PRICES[PRISM][0]) / MILLION
        return [("wrong_tool", saving, answers["pick"])] if saving > 0 else []
    found, price = [], Decimal(PRICES[call["model"]][2]) / MILLION
    thinking = call["thinking_tokens"] or 0
    answer = call["output_tokens"] - thinking
    kind, sure = answers["thinking"]
    if (kind == "none" and sure >= SURE_ENOUGH and thinking >= MIN_THINKING
            and call["model"] in CAN_STOP_THINKING):
        found.append(("thinking", thinking * price, sure))
    kind, sure = answers["needed"]
    if kind in UNNEEDED and sure >= SURE_ENOUGH and answer >= MIN_ANSWER:
        found.append(("too_long", answer * UNNEEDED[kind] * price, sure))
    return found


def find(app, store, tracker, limit=200):
    calls = [c for c in store.api(app) if c["status"] == 200]
    if not calls:
        raise ValueError(f"Nothing is recorded for '{app}' yet.")
    later, known = repeats(calls), store.waste_checks()
    jobs = {}
    for call in calls:
        questions = {}
        if call["id"] in later and call["cost"]:
            questions["reuse"] = REUSE
        if can_judge(call):
            questions.update(QUESTIONS)
        have = known.get(call["id"], {})
        questions = {n: q for n, q in questions.items() if n not in have}
        if questions:
            jobs[call["id"]] = (call, questions)
    ask = dict(list(jobs.items())[:limit])
    failed = None
    with ThreadPoolExecutor(4) as pool:
        running = {number: pool.submit(ask_prism, tracker, *job) for number, job in ask.items()}
    for number, job in running.items():
        if job.exception():
            failed = failed or job.exception()
        else:
            known[number] = {**known.get(number, {}), **job.result()}
            store.save_waste_check(number, known[number])  # keep it, even if another check fails
    if failed:
        raise failed
    findings = [{"call": c["id"], "kind": kind, "saving": saving, "sure": round(sure, 3)}
                for c in calls for kind, saving, sure in judge(c, known.get(c["id"], {}), c["id"] in later)]
    # A call counts as checked if code or Prism could say something about it.
    checked = sum(1 for c in calls if c["id"] in known or any(f["call"] == c["id"] for f in findings))
    summary = {"calls": len(calls), "checked": checked, "left": len(jobs) - len(ask),
               "spent": float(sum((c["cost"] or 0 for c in calls), Decimal(0)))}
    store.save_waste(app, findings, summary)
    return len(ask)
