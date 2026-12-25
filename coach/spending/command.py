from ..shared.ledger import Ledger
from ..shared.prices import rupees
from ..shared.sarvam import run_and_cost
from .report import as_text, summarise


def ask(parser, words):
    parser.add_argument("question")
    parser.add_argument("--label", default="general", help="which app or task this is for")
    args = parser.parse_args(words)
    response, _ = run_and_cost(lambda tracker: tracker.chat(
        model="sarvam-105b", label=args.label, max_tokens=800,
        messages=[{"role": "user", "content": args.question}]))
    print((response.choices[0].message.content or "(no answer)").strip())
    cost = Ledger().calls()[-1]["cost"]
    print(f"\nCost: {'unknown' if cost is None else rupees(cost)}")


def report(parser, words):
    parser.parse_args(words)
    print(as_text(summarise(Ledger().calls())))
