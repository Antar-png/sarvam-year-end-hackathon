# Data for the web page

The engine writes one JSON file and the page reads it. The page does no sums of
its own and never needs the Sarvam key.

- **To design with:** `demo/data.json`. These are real Sarvam calls made by a small demo
  shop app, so it is demo data. The page must say so when `demo` is `true`.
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
| `waste`, `advice`, `forecast` | `null` until the engine can do them. Show "coming soon" or hide them |

**`apps[]`:** `id`, `type`, `about`, `unsure[]`, `studied`, `confirmed`, `calls`, `cost`,
`calls_with_unknown_cost`, and `tasks[]` (`name`, `description`, `calls`, `cost`,
`calls_with_unknown_cost`).

**`timeline[]`** has two sorts of row. Check `source`:

- `"sarvam"` (an AI call): `time`, `app`, `call`, `model`, `task`, `task_sure`, `asked`,
  `reply`, `tools[]`, `tokens` (`in`, `reused`, `out`, `thinking`), `seconds`, `problem`, `cost`
- `"app"` (what the app did): `time`, `app`, `action`, `summary`, `session`, `caused_by_call`
  (matches a `call` number, or `null`)

## Rules for the page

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
