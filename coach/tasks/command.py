from ..shared.logs import LogStore
from ..shared.prices import rupees
from ..shared.sarvam import run_and_cost
from .match import match


def tasks(parser, words):
    parser.add_argument("app")
    parser.add_argument("--limit", type=int, default=200, help="most questions to ask Prism in one go")
    args = parser.parse_args(words)
    store = LogStore()
    result, cost = run_and_cost(lambda tracker: match(args.app, store, tracker, args.limit))
    print(f"Matched {result['matched']} call(s). Asked Prism {result['asked']} time(s) for {rupees(cost)}.")
    if result["left"]:
        print(f"{result['left']} call(s) are left. Run it again to continue.")
    found = {}
    for call in store.api(args.app):
        if call["task"]:
            found.setdefault(call["task"], []).append(call["cost"] or 0)
    for name, costs in found.items():
        print(f"  {name}: {len(costs)} call(s), {rupees(sum(costs))}")
