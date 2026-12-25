# Shared

The cupboard every part uses. **A change here can affect every part, so run all the tests.**

| File | What it holds |
| --- | --- |
| `logs.py` | Reads and writes `api_log`, `product_log`, `app_card` and what the other parts find |
| `ledger.py` | Reads and writes `calls`, the spending record |
| `reading.py` | Helpers that read saved calls and events, and hide likely secrets |
| `days.py` | Which Indian day a call belongs to |
| `prices.py` | Sarvam's prices, the cost sum and how rupees are shown |
| `waste_kinds.py` | Name, meaning and fix for each kind of waste |
| `sarvam.py` | Talks to Sarvam and records what our own AI calls cost |

Test everything, free: `.venv/bin/python -m unittest discover -s coach -t .`
