from ..shared.logs import LogStore
from ..shared.prices import rupees
from ..shared.sarvam import run_and_cost
from .write import LANGUAGES, advise


def advice(parser, words):
    parser.add_argument("app")
    parser.add_argument("--language", default="English", type=str.title, choices=list(LANGUAGES))
    parser.add_argument("--tips", type=int, default=3, choices=range(1, 6), help="how many tips, 1 to 5")
    args = parser.parse_args(words)
    tips, cost = run_and_cost(lambda tracker: advise(
        args.app, LogStore(), tracker, args.language, args.tips))
    print(as_text(args.app, tips))
    print(f"\nWriting this cost {rupees(cost)}.")


def as_text(app, tips):
    if not tips:
        return f"TIPS: {app}\nNo waste was found, so there is nothing to change."
    lines = [f"TIPS: {app}  (words by AI, sums by code)"]
    for number, tip in enumerate(tips, 1):
        guess = " (estimate)" if tip["estimate"] else ""
        lines += ["", f"{number}. {tip['title']}", f"   {tip['text']}",
                  f"   Could have saved {rupees(tip['saving'])}{guess} on {len(tip['calls'])} call(s).",
                  f"   Exact change: {tip['how']}"]
        if tip["test"]:
            lines.append(f"   Tested: {tip['test']['as_good']} of {tip['test']['tested']} answers were as good or better.")
        if tip["try_first"]:
            lines.append("   Careful: try it on a few requests first, and check the answers are still good.")
        if tip["written_by"] == "code":
            lines.append("   (105B's words couldn't be used, so this is the standard text.)")
    return "\n".join(lines)
