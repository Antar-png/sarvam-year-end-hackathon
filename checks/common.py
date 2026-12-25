"""Shared helper: loads the key from .env and reports errors without showing the key."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI
from sarvamai.core.api_error import ApiError

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "output" / "marathi.wav"
MARATHI = "नमस्कार, आज हवामान खूप छान आहे."


def get_client():
    load_dotenv(ROOT / ".env")
    key = os.environ.get("SARVAM_API_KEY", "").strip()
    if not key:
        sys.exit("FAILED: SARVAM_API_KEY is empty. Add it to the .env file.")
    return SarvamAI(api_subscription_key=key, timeout=45)


def run(name, check):
    try:
        check(get_client())
    except ApiError as e:
        body = e.body if isinstance(e.body, dict) else {}
        error = body.get("error") if isinstance(body.get("error"), dict) else {}
        sys.exit(f"FAILED {name}: HTTP {e.status_code} {error.get('code', '')} {error.get('message', '')}")
    except Exception as e:
        sys.exit(f"FAILED {name}: {type(e).__name__}: {e}")
    print(f"PASSED {name}")
