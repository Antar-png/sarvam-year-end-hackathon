"""Commands: ask, report, record, collect and logs. Run with --help to see them."""
import argparse
import json
import os
import sys

from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

from . import readers, timeline
from .ledger import DEFAULT_PATH, Ledger
from .logs import LogStore
from .recorder import PORT, make_server
from .report import as_text, rupees, summarise
from .tracker import Tracker


def run_record(args):
    server = make_server(DEFAULT_PATH, args.port)
    print(f"Recording. Use this address in your app instead of https://api.sarvam.ai:\n"
          f"  http://127.0.0.1:{args.port}/YOUR-APP-NAME\nPress Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


def run_collect(args):
    store, app = LogStore(), args.app or (args.source if args.source in readers.names() else None)
    if not app:
        sys.exit("Add --app with the name of the app this log belongs to.")
    sessions = {call["session"] for call in store.api(app) if call["session"]}
    try:
        events = readers.read(args.source, args.path, sessions)
    except OSError as error:
        sys.exit(f"Can't read the log: {error}")
    print(f"Collected {store.add_product(app, events)} event(s) from {app}.")


def run_logs(args):
    store = LogStore()
    if args.full is None:
        print(timeline.as_text(store.api(args.app), store.product(args.app)))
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


COMMANDS = {"record": run_record, "collect": run_collect, "logs": run_logs}


def main():
    parser = argparse.ArgumentParser(prog="coach")
    commands = parser.add_subparsers(dest="command", required=True)
    ask = commands.add_parser("ask", help="ask sarvam-105b and record the cost")
    ask.add_argument("question")
    ask.add_argument("--label", default="general", help="which app or task this is for")
    commands.add_parser("report", help="show costs and repeats")
    record = commands.add_parser("record", help="start the recorder and leave it running")
    record.add_argument("--port", type=int, default=PORT)
    collect = commands.add_parser("collect", help="bring in a product's own log")
    collect.add_argument("source", help=f"a product ({', '.join(readers.names())}) or a log file")
    collect.add_argument("--app", help="the app name used with the recorder")
    collect.add_argument("--path", help="where the product keeps its log, if not the usual place")
    logs = commands.add_parser("logs", help="show API calls and app activity together")
    logs.add_argument("--app", help="only this app")
    logs.add_argument("--full", type=int, metavar="NUMBER", help="everything saved for one API call")
    args = parser.parse_args()
    if args.command in COMMANDS:
        COMMANDS[args.command](args)
        return

    ledger = Ledger()
    if args.command == "report":
        print(as_text(summarise(ledger.calls())))
        return

    load_dotenv(DEFAULT_PATH.parent.parent / ".env")
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        sys.exit("SARVAM_API_KEY is empty. Add it to the .env file.")
    try:
        response = Tracker(SarvamAI(api_subscription_key=key, timeout=60), ledger).chat(
            model="sarvam-105b", label=args.label, max_tokens=800,
            messages=[{"role": "user", "content": args.question}],
        )
    except ApiError as error:
        sys.exit(f"Sarvam returned an error: HTTP {error.status_code}. See BUILD_NOTES.md.")
    print((response.choices[0].message.content or "(no answer)").strip())
    cost = ledger.calls()[-1]["cost"]
    print(f"\nCost: {'unknown' if cost is None else rupees(cost)}")


main()
