"""Commands: `ask` sends one recorded question, `report` shows the spending."""
import argparse
import os
import sys

from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

from .ledger import DEFAULT_PATH, Ledger
from .report import as_text, rupees, summarise
from .tracker import Tracker


def main():
    parser = argparse.ArgumentParser(prog="coach")
    commands = parser.add_subparsers(dest="command", required=True)
    ask = commands.add_parser("ask", help="ask sarvam-105b and record the cost")
    ask.add_argument("question")
    ask.add_argument("--label", default="general", help="which app or task this is for")
    commands.add_parser("report", help="show costs and repeats")
    args = parser.parse_args()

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
