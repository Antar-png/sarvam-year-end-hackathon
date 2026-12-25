"""Tests the "turn thinking off" fix for real, instead of only promising a saving.

It sends a few of the same requests again with thinking off, then lets Prism compare
the two answers without knowing which is which.
"""
import json
from decimal import Decimal

from ..shared.prices import cost_in_rupees
from ..shared.reading import answer_of, load, shrink

KEEP = ("temperature", "top_p", "max_tokens", "seed", "stop", "response_format")
COMPARE = {
    "type": "choice", "instructions": "Which reply answers the request better?",
    "criteria": {"a": "Reply A is clearly better", "b": "Reply B is clearly better",
                 "same": "Both are about equally good"}}


def prove(app, store, tracker, count=3):
    findings, _ = store.waste(app)
    wanted = {f["call"] for f in findings if f["kind"] == "thinking"}
    different = {c["request"]: c for c in store.api(app) if c["id"] in wanted}
    calls = list(different.values())[:count]
    if not calls:
        raise ValueError(f"No 'too much thinking' was found for '{app}', so there is nothing to test.")
    before, after, as_good, examples = Decimal(0), Decimal(0), 0, []
    for number, call in enumerate(calls):
        request, old = load(call["request"]), answer_of(call)["text"]
        settings = {name: request[name] for name in KEEP if request.get(name) is not None}
        settings["max_tokens"] = min(settings.get("max_tokens", 1000), 1000)
        reply = tracker.chat(model=call["model"], messages=request["messages"], label="money-coach",
                             reasoning_effort="none", **settings)
        new, usage = (reply.choices[0].message.content or "").strip(), reply.usage
        new_is_a = number % 2 == 0  # swap places each time, so position can't decide it
        answer = tracker.decide(
            model="sarvam-prism", label="money-coach", questions={"better": COMPARE},
            state=json.dumps({"request": shrink(call["asked"], 1200), "reply_a": new if new_is_a else old,
                              "reply_b": old if new_is_a else new}, ensure_ascii=False)).answers["better"]
        # The new answer passes unless Prism prefers the old one.
        good = bool(new) and answer.choice != ("b" if new_is_a else "a")
        as_good += good
        # Same input price for both, so a lucky cached prompt doesn't flatter the result.
        before += cost_in_rupees(call["model"], call["input_tokens"], 0, call["output_tokens"])
        after += cost_in_rupees(call["model"], usage.prompt_tokens, 0, usage.completion_tokens)
        examples.append({"call": call["id"], "before": old[:300], "after": new[:300], "as_good": good})
    proof = {"fix": "thinking", "tested": len(calls), "as_good": as_good,
             "cost_before": float(before), "cost_after": float(after), "examples": examples}
    store.save_waste_proof(app, proof)
    return proof
