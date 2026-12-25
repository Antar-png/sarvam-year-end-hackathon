import sys

from ..shared.logs import LogStore
from ..shared.prices import rupees
from ..shared.sarvam import run_and_cost
from .study import as_text
from .study import study as study_app


def study(parser, words):
    parser.add_argument("app")
    parser.add_argument("--note", help="tell 105B something it got wrong or can't see")
    args = parser.parse_args(words)
    saved, cost = run_and_cost(lambda tracker: study_app(args.app, LogStore(), tracker, args.note))
    print(as_text(args.app, saved))
    print(f"This study cost {rupees(cost)}.\n\n"
          f"Is it right?  .venv/bin/python -m coach card {args.app} --confirm\n"
          f"Not right?    .venv/bin/python -m coach study {args.app} --note \"what to fix\"")


def card(parser, words):
    parser.add_argument("app")
    parser.add_argument("--confirm", action="store_true", help="mark the card as correct")
    args = parser.parse_args(words)
    store = LogStore()
    if not store.card(args.app):
        sys.exit(f"'{args.app}' has no card yet. Run: .venv/bin/python -m coach study {args.app}")
    if args.confirm:
        store.confirm_card(args.app)
    print(as_text(args.app, store.card(args.app)))
