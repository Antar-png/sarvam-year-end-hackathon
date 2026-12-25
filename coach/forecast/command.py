from datetime import date, timedelta

from ..shared.days import india_today
from ..shared.logs import LogStore
from ..shared.prices import rupees
from .predict import predict, read_days


def forecast(parser, words):
    parser.add_argument("app", nargs="?", help="leave it out for all apps together")
    parser.add_argument("--days", metavar="FILE", help="older days to add, one `day,cost` on each line")
    args = parser.parse_args(words)
    store = LogStore()
    try:
        if args.days:
            if not args.app:
                raise ValueError("Say which app these days belong to.")
            store.save_typed_days(args.app, read_days(args.days))
        result = predict(args.app, store)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
    print(as_text(args.app or "all apps", result))


def as_text(name, result, today=None):
    last = date.fromisoformat(result["from"]) - timedelta(1)
    lines = [f"NEXT 7 DAYS: {name}  ({result['from']} to {result['to']})",
             f"About {rupees(result['cost'])} (estimate). Likely between {rupees(result['low'])} "
             f"and {rupees(result['high'])}.",
             "Why: the last 7 full days cost this much. The range comes from how much days go up and down."]
    if (today or india_today()) - last > timedelta(1):
        lines.append(f"The newest full day with data is {last}, so the forecast starts after it.")
    if result["week_before"] is not None:
        lines.append(f"The 7 days before that cost {rupees(result['week_before'])}.")
        check = result["check"]
        lines.append(f"Check: for the last 7 days it would have said {rupees(check['predicted'])}. "
                     f"The real cost was {rupees(check['real'])}, "
                     f"{'inside' if check['in_range'] else 'OUTSIDE'} its range.")
    if result["if_fixed"] is not None:
        lines.append(f"If all the waste found were fixed: about {rupees(result['if_fixed'])} (estimate, best case).")
    if result["calls_with_unknown_cost"]:
        lines.append(f"{result['calls_with_unknown_cost']} call(s) have no known price, so the real cost may be higher.")
    typed = sum(d["typed_in"] for d in result["days"])
    if typed:
        lines.append(f"{typed} of the last {len(result['days'])} days were typed in, not recorded.")
    return "\n".join(lines)
