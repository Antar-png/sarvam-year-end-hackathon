"""Adds up the record and finds repeats. Plain sums only, no AI."""
from collections import defaultdict
from decimal import Decimal


def rupees(amount):
    return f"₹{amount:,.2f}" if amount >= 1 or amount == 0 else f"₹{amount:.5f}"


def summarise(calls):
    by_label = defaultdict(Decimal)
    groups = defaultdict(list)
    for call in calls:
        by_label[call["label"]] += call["cost"] or 0
        groups[call["fingerprint"]].append(call)

    # The first ask is needed. Every identical ask after it is a repeat.
    repeats = [
        {"question": group[0]["question"], "label": group[0]["label"],
         "extra_calls": len(group) - 1,
         "extra_cost": sum((c["cost"] or 0 for c in group[1:]), Decimal(0))}
        for group in groups.values() if len(group) > 1
    ]
    return {
        "calls": len(calls),
        "total": sum(by_label.values(), Decimal(0)),
        "unknown": sum(call["cost"] is None for call in calls),
        "by_label": sorted(by_label.items(), key=lambda item: -item[1]),
        "repeats": sorted(repeats, key=lambda r: -r["extra_cost"]),
        "repeat_cost": sum((r["extra_cost"] for r in repeats), Decimal(0)),
    }


def as_text(summary):
    if not summary["calls"]:
        return 'Nothing recorded yet. Try: .venv/bin/python -m coach ask "What is a budget?"'
    lines = [f"Calls recorded: {summary['calls']}",
             f"Total cost:     {rupees(summary['total'])} (before GST)"]
    if summary["unknown"]:
        lines.append(f"Not in total:   {summary['unknown']} call(s) with an unknown price")
    lines += ["", "Where it went:"]
    lines += [f"  {label}: {rupees(cost)}" for label, cost in summary["by_label"]]
    lines += ["", "Repeats (exactly the same request sent again):"]
    if not summary["repeats"]:
        return "\n".join(lines + ["  None found."])
    lines += [f"  \"{r['question']}\" - {r['extra_calls']} extra, {rupees(r['extra_cost'])}"
              for r in summary["repeats"]]
    share = summary["repeat_cost"] / summary["total"] * 100 if summary["total"] else 0
    lines.append(f"  Possible saving: {rupees(summary['repeat_cost'])} ({share:.0f}% of the total)")
    return "\n".join(lines)
