from decimal import Decimal

from ..shared.logs import LogStore
from ..shared.prices import rupees
from ..shared.sarvam import run_and_cost
from ..shared.waste_kinds import KINDS
from .find import find
from .prove import prove


def waste(parser, words):
    parser.add_argument("app")
    parser.add_argument("--limit", type=int, default=200, help="most calls to ask Prism about in one go")
    parser.add_argument("--prove", action="store_true",
                        help="also send up to 3 requests again with thinking off, to test the saving")
    args = parser.parse_args(words)
    store = LogStore()
    asked, cost = run_and_cost(lambda tracker: find(args.app, store, tracker, args.limit))
    print(as_text(args.app, *store.waste(args.app)))
    print(f"\nAsked Prism about {asked} call(s) for {rupees(cost)}.")
    if args.prove:
        proof, cost = run_and_cost(lambda tracker: prove(args.app, store, tracker))
        print(f"\nTEST: thinking off, {proof['tested']} request(s) sent again")
        print(f"  Just as good or better: {proof['as_good']} of {proof['tested']}")
        print(f"  Cost: {rupees(proof['cost_before'])} -> {rupees(proof['cost_after'])}")
        for e in proof["examples"]:
            print(f"  #{e['call']} before: {e['before'][:100]}\n      after:  {e['after'][:100]}")
        print(f"  The test cost {rupees(cost)}.")


def as_text(app, findings, runs):
    run = runs[app]
    total = sum((f["saving"] for f in findings), Decimal(0))
    share = float(total) / run["spent"] * 100 if run["spent"] else 0
    lines = [f"WASTE: {app}", f"Spent {rupees(run['spent'])}. Possible waste {rupees(total)} ({share:.0f}%).",
             f"Checked {run['checked']} of {run['calls']} calls."]
    if run["checked"] < run["calls"]:
        lines[-1] += " The rest cost too little to check, or can't be judged yet."
    if run["left"]:
        lines.append(f"{run['left']} call(s) are left. Run it again to continue.")
    groups = {kind: [f for f in findings if f["kind"] == kind] for kind in KINDS}
    for kind, found in sorted(groups.items(), key=lambda g: -sum(f["saving"] for f in g[1])):
        if found:
            about = KINDS[kind]
            amount = rupees(sum(f["saving"] for f in found)) + ("" if about["exact"] else " (estimate)")
            lines += ["", f"{about['title']}: {len(found)} call(s), {amount}", f"  {about['meaning']}",
                      f"  Fix: {about['fix']}", "  Calls: " + ", ".join(f"#{f['call']}" for f in found)]
    return "\n".join(lines + ([] if findings else ["", "No waste found."]))
