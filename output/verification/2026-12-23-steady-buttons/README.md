# Buttons that move as a page loads — 2026-12-23

What stands behind the [report](../../../.ai/project-memory/steady-buttons-2026-12-23-report.md).

- `before.txt` — 755 journeys in Chrome's engine on `3742586`, every answer
  made 0.15 to 0.6 s late: in how many journeys (first column) an answer moved
  a control by more than half its height, on which screen, after which answer,
  from how many pixels to how many. Four journeys or more; Telegram's own big
  button, drawn for a browser, left out.
- `after.txt` — the same for the journeys of the changed screens (`receive`,
  `orders-new`, `openings`, `stocktake`, `till-search`,
  `till-two-warehouses`, `goods-places`, `suppliers`), after the change. It
  measures the page, not the tap: the rule for the finger does not show here.
  One journey, `suppliers.spec.ts:383`, breaks off under the recorder, on the
  old code as on the new: the recorder holds an answer inside the page, and the
  journey takes it for read.
- `moves.py.txt` — puts the recorder into a copy of `e2e/fixtures.ts`;
  `table.py.txt` makes the tables.

The jumps of about a thousand pixels are the test shop's twenty warehouses,
two or three to a row; a shop has one or two.
