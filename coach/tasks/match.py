"""Prism matches each call to one of the tasks on the app's card.

This answers "why was this call made?". Prism picks from the list and says how
sure it is. If it isn't sure enough, the call is marked "not sure", never guessed.
"""
import json
from concurrent.futures import ThreadPoolExecutor

from ..shared.reading import describe

MODEL = "sarvam-prism"
SURE_ENOUGH = 0.6
OTHER, NOT_SURE = "something else", "not sure"


def ask_prism(tracker, card, call):
    """Give back (task, how sure Prism is from 0 to 1)."""
    names = {f"task_{i}": t["name"] for i, t in enumerate(card["tasks"], 1)}
    options = {f"task_{i}": f"{t['name']}: {t['description']}" for i, t in enumerate(card["tasks"], 1)}
    options["other"] = "None of the other options fits this call"
    answer = tracker.decide(
        model=MODEL, label="money-coach",
        state=json.dumps({"app": card["about"], "ai_call": describe(call)}, ensure_ascii=False),
        questions={"task": {"type": "choice", "criteria": options,
                            "instructions": "Which of the app's tasks was this one AI call made for?"}},
    ).answers["task"]
    sure = answer.probabilities[answer.choice]
    if sure < SURE_ENOUGH:
        return NOT_SURE, sure
    return names.get(answer.choice, OTHER), sure


def match(app, store, tracker, limit=200):
    """Label the calls that have no task yet. Identical requests are only asked about once."""
    saved = store.card(app)
    if not saved:
        raise ValueError(f"'{app}' has no card yet. Run: .venv/bin/python -m coach study {app}")
    calls = [c for c in store.api(app) if c["status"] == 200]
    known = {(c["path"], c["request"]): (c["task"], c["task_sure"]) for c in calls if c["task"]}
    new = {}
    for call in calls:
        if not call["task"] and (call["path"], call["request"]) not in known:
            new.setdefault((call["path"], call["request"]), call)
    ask = dict(list(new.items())[:limit])
    with ThreadPoolExecutor(4) as pool:
        jobs = {key: pool.submit(ask_prism, tracker, saved["card"], call) for key, call in ask.items()}
    failed = None
    for key, job in jobs.items():
        if job.exception():
            failed = failed or job.exception()
        else:
            known[key] = job.result()
    done = {c["id"]: known[(c["path"], c["request"])] for c in calls
            if not c["task"] and (c["path"], c["request"]) in known}
    store.set_tasks(done)  # keep what worked, even if some calls failed
    if failed:
        raise failed
    return {"matched": len(done), "asked": len(ask), "left": sum(not c["task"] for c in calls) - len(done)}
