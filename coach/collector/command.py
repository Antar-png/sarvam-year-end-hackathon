import sys

from ..shared.logs import LogStore
from ..shared.reading import dig
from . import readers


def collect(parser, words):
    parser.add_argument("source", help=f"a product ({', '.join(readers.names())}) or a log file")
    parser.add_argument("--app", help="the app name used with the recorder")
    parser.add_argument("--path", help="where the product keeps its log, if not the usual place")
    args = parser.parse_args(words)
    store, app = LogStore(), args.app or (args.source if args.source in readers.names() else None)
    if not app:
        sys.exit("Add --app with the name of the app this log belongs to.")
    sessions = {call["session"] for call in store.api(app) if call["session"]}
    try:
        events = readers.read(args.source, args.path, sessions)
    except OSError as error:
        sys.exit(f"Can't read the log: {error}")
    print(f"Collected {store.add_product(app, events)} event(s) from {app}.")
    saved = store.card(app)
    if not saved:
        print(f"This app hasn't been studied yet. Next: .venv/bin/python -m coach study {app}")
    elif events and any(all(dig(e, path) in (None, "") for e in events) for path in saved["rules"].values()):
        print(f"The log may have changed. Consider: .venv/bin/python -m coach study {app}")
