"""Sends a chat request to Sarvam and records what it cost."""
import hashlib
import json
import os
import sys

from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

from .ledger import DEFAULT_PATH, Ledger
from .prices import cost_in_rupees


def fingerprint(model, messages, settings):
    """Same model + same messages + same settings = same fingerprint."""
    text = json.dumps([model, messages, settings], sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(text.encode()).hexdigest()


def last_question(messages):
    for message in reversed(messages):
        if message.get("role") == "user" and isinstance(message.get("content"), str):
            return " ".join(message["content"].split())[:80]
    return ""


class Tracker:
    def __init__(self, client, ledger):
        self.client = client
        self.ledger = ledger
        self.costs = []  # only what this tracker paid for

    def chat(self, *, model, messages, label="general", **settings):
        """Works like Sarvam's completions_v2. `label` says which app or task paid for it."""
        if settings.get("stream"):
            raise ValueError("Streaming calls can't be recorded yet. Remove stream=True.")
        response = self.client.chat.completions_v2(model=model, messages=messages, **settings)
        usage = response.usage
        tokens_in = tokens_cached = tokens_out = cost = None
        if usage:
            details = usage.prompt_tokens_details
            tokens_in, tokens_out = usage.prompt_tokens, usage.completion_tokens
            tokens_cached = (details.cached_tokens if details else 0) or 0
            cost = cost_in_rupees(model, tokens_in, tokens_cached, tokens_out)
        self.ledger.add(
            label=label, model=model, question=last_question(messages),
            fingerprint=fingerprint(model, messages, settings),
            input_tokens=tokens_in, cached_tokens=tokens_cached,
            output_tokens=tokens_out, cost=cost,
        )
        self.costs.append(cost or 0)
        return response

    def decide(self, *, model, state, questions, label="general"):
        """Ask Prism a typed question and record the cost."""
        response = self.client.decisions.create(model=model, state=state, questions=questions)
        tokens = response.usage.input_tokens if response.usage else None
        cost = None if tokens is None else cost_in_rupees(model, tokens, 0, 0)
        self.ledger.add(
            label=label, model=model, question=" ".join(str(state).split())[:80],
            fingerprint=fingerprint(model, state, questions),
            input_tokens=tokens, cached_tokens=0, output_tokens=0,
            cost=cost,
        )
        self.costs.append(cost or 0)
        return response


def connect():
    """A client for Sarvam, using the key from .env or the environment."""
    load_dotenv(DEFAULT_PATH.parent.parent / ".env")
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        sys.exit("SARVAM_API_KEY is empty. Add it to the .env file.")
    return SarvamAI(api_subscription_key=key, timeout=60)


def run_and_cost(work):
    """Do some work with Sarvam. Gives back its result and what it cost."""
    tracker = Tracker(connect(), Ledger())
    try:
        result = work(tracker)
    except ValueError as error:
        sys.exit(str(error))
    except ApiError as error:
        sys.exit(f"Sarvam returned an error: HTTP {error.status_code}. See BUILD_NOTES.md.")
    return result, sum(tracker.costs)
