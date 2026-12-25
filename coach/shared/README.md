# 11 Shared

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

## What each file does

1. `ledger.py` and `logs.py` open the database, and add any new tables or columns it needs
2. `reading.py` reads saved calls and events, and hides likely secrets
3. `prices.py` turns tokens into rupees, with exact sums
4. `days.py` decides which Indian day a call belongs to
5. `sarvam.py` talks to Sarvam, and records what our own AI calls cost
6. `waste_kinds.py` holds the name, meaning and fix for each kind of waste

**Status:** not confirmed by the owner yet.

## What worked

- Parts share data only through the database, so breaking one on purpose left the others working

## What failed, and what changed

| What went wrong | What we did |
| --- | --- |
| Two commands updating the database at the same moment crashed | One now waits for the other. Tested with 8 at once |
| A command's cost included other commands running at the same time | Each command counts only its own calls |
| Everything used to be in one folder, so any change could hurt anything | Split into parts, with a test that keeps them apart |

## To decide or confirm

1. Prices are typed in by hand, so they can go out of date. Check them again just before submitting?
2. There are two records of spending, `calls` and `api_log`. Should they become one?
3. Hiding secrets can't catch everything. Is it good enough?
