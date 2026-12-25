import json
import sys

from ..shared.logs import LogStore
from .show import as_text


def logs(parser, words):
    parser.add_argument("--app", help="only this app")
    parser.add_argument("--full", type=int, metavar="NUMBER", help="everything saved for one API call")
    args = parser.parse_args(words)
    store = LogStore()
    if args.full is None:
        print(as_text(store.api(args.app), store.product(args.app)))
        return
    call = next((c for c in store.api() if c["id"] == args.full), None)
    if not call:
        sys.exit(f"There is no API call #{args.full}.")
    for name in ("client", "request", "reply"):
        try:
            call[name] = json.loads(call[name])
        except ValueError:
            pass
    print(json.dumps(call, indent=2, ensure_ascii=False, default=str))
