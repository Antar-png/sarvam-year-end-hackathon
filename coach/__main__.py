"""Commands: ask, report, record, collect, logs, study, card, tasks and data. Run with --help to see them."""
import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

from . import data, readers, study, tasks, timeline
from .ledger import DEFAULT_PATH, Ledger
from .logs import LogStore, dig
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
    saved = store.card(app)
    if not saved:
        print(f"This app hasn't been studied yet. Next: .venv/bin/python -m coach study {app}")
    elif events and any(all(dig(e, path) in (None, "") for e in events) for path in saved["rules"].values()):
        print(f"The log may have changed. Consider: .venv/bin/python -m coach study {app}")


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


def run_study(args):
    store, ledger = LogStore(), Ledger()
    before = len(ledger.calls())
    try:
        saved = study.study(args.app, store, Tracker(sarvam(), ledger), args.note)
    except ValueError as error:
        sys.exit(str(error))
    except ApiError as error:
        sys.exit(f"Sarvam returned an error: HTTP {error.status_code}. See BUILD_NOTES.md.")
    print(study.as_text(args.app, saved))
    cost = sum(call["cost"] or 0 for call in ledger.calls()[before:])
    print(f"This study cost {rupees(cost)}.\n\n"
          f"Is it right?  .venv/bin/python -m coach card {args.app} --confirm\n"
          f"Not right?    .venv/bin/python -m coach study {args.app} --note \"what to fix\"")


def run_card(args):
    store = LogStore()
    if not store.card(args.app):
        sys.exit(f"'{args.app}' has no card yet. Run: .venv/bin/python -m coach study {args.app}")
    if args.confirm:
        store.confirm_card(args.app)
    print(study.as_text(args.app, store.card(args.app)))


def run_tasks(args):
    store, ledger = LogStore(), Ledger()
    before = len(ledger.calls())
    try:
        result = tasks.match(args.app, store, Tracker(sarvam(), ledger), args.limit)
    except ValueError as error:
        sys.exit(str(error))
    except ApiError as error:
        sys.exit(f"Sarvam returned an error: HTTP {error.status_code}. Matched calls were kept.")
    cost = sum(call["cost"] or 0 for call in ledger.calls()[before:])
    print(f"Matched {result['matched']} call(s). Asked Prism {result['asked']} time(s) for {rupees(cost)}.")
    if result["left"]:
        print(f"{result['left']} call(s) are left. Run it again to continue.")
    card = data.build(store, ledger, args.app)["apps"][0]
    for task in card["tasks"]:
        print(f"  {task['name']}: {task['calls']} call(s), {rupees(task['cost'])}")


def run_data(args):
    text = json.dumps(data.build(LogStore(), Ledger(), args.app, args.demo), indent=2, ensure_ascii=False)
    if not args.save:
        print(text)
        return
    Path(args.save).write_text(text + "\n")
    print(f"Saved {args.save}")


def sarvam():
    load_dotenv(DEFAULT_PATH.parent.parent / ".env")
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        sys.exit("SARVAM_API_KEY is empty. Add it to the .env file.")
    return SarvamAI(api_subscription_key=key, timeout=60)


COMMANDS = {"record": run_record, "collect": run_collect, "logs": run_logs,
            "study": run_study, "card": run_card, "tasks": run_tasks, "data": run_data}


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
    look = commands.add_parser("study", help="105B looks at an app once and writes its card")
    look.add_argument("app")
    look.add_argument("--note", help="tell 105B something it got wrong or can't see")
    card = commands.add_parser("card", help="show an app's card")
    card.add_argument("app")
    card.add_argument("--confirm", action="store_true", help="mark the card as correct")
    match = commands.add_parser("tasks", help="Prism matches each call to a task on the app's card")
    match.add_argument("app")
    match.add_argument("--limit", type=int, default=200, help="most questions to ask Prism in one go")
    page = commands.add_parser("data", help="everything the web page needs, as JSON")
    page.add_argument("--app", help="only this app")
    page.add_argument("--demo", action="store_true", help="mark it as demo data")
    page.add_argument("--save", metavar="FILE", help="write to a file instead of the screen")
    args = parser.parse_args()
    if args.command in COMMANDS:
        COMMANDS[args.command](args)
        return

    ledger = Ledger()
    if args.command == "report":
        print(as_text(summarise(ledger.calls())))
        return

    try:
        response = Tracker(sarvam(), ledger).chat(
            model="sarvam-105b", label=args.label, max_tokens=800,
            messages=[{"role": "user", "content": args.question}],
        )
    except ApiError as error:
        sys.exit(f"Sarvam returned an error: HTTP {error.status_code}. See BUILD_NOTES.md.")
    print((response.choices[0].message.content or "(no answer)").strip())
    cost = ledger.calls()[-1]["cost"]
    print(f"\nCost: {'unknown' if cost is None else rupees(cost)}")


main()
