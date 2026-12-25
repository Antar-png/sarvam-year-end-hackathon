import json
from pathlib import Path

from ..shared.ledger import Ledger
from ..shared.logs import LogStore
from .build import build


def data(parser, words):
    parser.add_argument("--app", help="only this app")
    parser.add_argument("--demo", action="store_true", help="mark it as demo data")
    parser.add_argument("--save", metavar="FILE", help="write to a file instead of the screen")
    args = parser.parse_args(words)
    text = json.dumps(build(LogStore(), Ledger(), args.app, args.demo), indent=2, ensure_ascii=False)
    if not args.save:
        print(text)
        return
    Path(args.save).write_text(text + "\n")
    print(f"Saved {args.save}")
