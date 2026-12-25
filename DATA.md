# Data for the web page

The engine writes one JSON file and the page reads it. The page does no sums of
its own and never needs the Sarvam key.

- **To design with:** `demo/data.json`. These are real Sarvam calls made by a small demo
  shop app that wastes money on purpose, so it is demo data. The page must say so when `demo` is `true`.
- **For real data:** `.venv/bin/python -m coach data --save FILE`. It contains full
  messages, so never put that file on GitHub or a public link.

## Shape

| Field | Meaning |
| --- | --- |
| `demo` | `true` means show a clear "Demo data" label |
| `made_at` | When the file was made (UTC) |
| `currency`, `before_gst` | Rupees, before GST |
| `totals` | `calls`, `cost`, `calls_with_unknown_cost`, `problem_calls`, `problem_cost`, `coach_cost` |
| `days[]` | `day` (Indian date), `calls`, `cost`, `calls_with_unknown_cost` |
| `apps[]` | One app card each, highest cost first |
| `timeline[]` | Everything that happened, oldest first |
| `waste` | What could have been saved, see below. `null` until the waste finder has been run |
| `advice[]` | Tips to save money, see below. `null` until they have been written |
| `forecast` | What the next 7 days may cost, see below. `null` until it has been run |

**`apps[]`:** `id`, `type`, `about`, `unsure[]`, `studied`, `confirmed`, `calls`, `cost`,
`calls_with_unknown_cost`, and `tasks[]` (`name`, `description`, `calls`, `cost`,
`calls_with_unknown_cost`).

**`timeline[]`** has two sorts of row. Check `source`:

- `"sarvam"` (an AI call): `time`, `app`, `call`, `model`, `task`, `task_sure`, `asked`,
  `reply`, `tools[]`, `tokens` (`in`, `reused`, `out`, `thinking`), `seconds`, `problem`, `cost`,
  `waste[]` (`kind`, `saving`, `sure` from 0 to 1; empty if no waste was found)
- `"app"` (what the app did): `time`, `app`, `action`, `summary`, `session`, `caused_by_call`
  (matches a `call` number, or `null`)

**`waste`:**

- `saving`, `spent`, `percent`: possible saving out of what was spent
- `calls`, `checked_calls`: how many calls could be checked
- `kinds[]`, biggest saving first: `id`, `title`, `meaning`, `fix`, `calls`, `saving`,
  `estimate` (`true` means the saving is an estimate, so say so)
- `proofs[]`: a real test of the "turn thinking off" fix. `app`, `fix` (matches a kind's `id`),
  `tested`, `as_good` (how many new answers were at least as good), `cost_before`,
  `cost_after`, `examples[]` (`call`, `before`, `after`, `as_good`)

**`advice[]`** has one entry for each app and language: `app`, `language`, `made`, and
`tips[]`, biggest saving first:

- `title`, `text`: the tip, written by AI in that language
- `kind` (matches `waste.kinds[].id`), `tasks[]`, `calls[]` (the calls it is about)
- `saving`, `estimate`: what it could have saved, worked out by code
- `how`: the exact change to make, always in English
- `test`: `null`, or `tested` and `as_good` from a real test
- `try_first`: `true` means show "Try it on a few requests first, and check the answers are still good"
- `written_by`: `"105B"`, or `"code"` if the standard English text was used

**`forecast`:**

- `made`, `from`, `to`: when it was made, and the 7 days it is for
- `cost`, `low`, `high`: the estimate and its likely range
- `if_fixed`: the estimate if all the waste found were fixed, a best case. `null` if waste wasn't checked
- `week_before`: the cost of the 7 days before the last 7. `null` with less than 14 days
- `check`: a test on the last 7 days. `predicted`, `low`, `high`, `real` and `in_range`, or `null`
- `calls_with_unknown_cost`: in the last 7 days
- `days[]`: up to 28 days it is based on, oldest first: `day`, `cost` and `typed_in`
  (`true` means the user typed it in, and it wasn't recorded)

## Rules for the page

- Always call the forecast an estimate, and show its range.
- Mark `typed_in` days differently from recorded ones. **In `demo/data.json` they are made up**,
  so say "made-up days" there. They aren't part of `totals` or the top-level `days`.

- Always show the `try_first` warning when it is `true`. The page must translate it itself.
- An empty `tips` list means no waste was found.

- Call `waste.saving` "possible saving". An empty `kinds` list means no waste was found.
- `checked_calls` can be lower than `calls`. Show both, so nobody thinks everything was checked.
- Show failed tests in `proofs` too, not only the good ones.

- Any field can be `null`. An app that isn't studied yet has no `type` or `about`.
- `cost: null` means unknown. Show "cost unknown", never ₹0.
- If `calls_with_unknown_cost` is above 0, say the total is not complete.
- `confirmed: false` means the card is an AI guess. Say so.
- Task names can also be `something else`, `not sure` or `not matched yet`.
- Times are UTC. Show them in the viewer's own time.
- Costs can be tiny, like `0.000176`. Don't round them down to ₹0.00.
- `asked`, `reply` and `summary` are cut at 500 characters. They come from other apps,
  so always show them as plain text, never as HTML.
- `coach_cost` is what this tool itself spent on AI. Keep it apart from the user's spending.
  It is `null` in a file made for one app.

New fields may be added later. Existing ones won't be renamed without updating this file.
