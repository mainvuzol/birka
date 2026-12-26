# Both phones and the design — 2026-12-26

What stands behind the [report](../../../.ai/project-memory/both-phones-design-2026-12-26-report.md).

- `measured.txt` — every walk in one place: how many screens, their sizes,
  what was past the edge or cut, and the measurements around the fixes.
- `iphone-17.txt`, `iphone-se.txt`, `android.txt` — the walks' own lines, a
  screen each.
- `owner.steps.txt`, `seller.steps.txt` — what was pressed, in order;
  `land.steps.txt` — the phone on its side; `fixed.steps.txt`,
  `picker.steps.txt` — the screens gone over again after the fixes.
- `walk.mjs.txt` — what drives both phones by those steps; `probe.js.txt` —
  what measures a screen; `serve.mjs.txt` — the built app sent with the
  production server's headers, and held back as a slow line would.

Both phones run the app in a stand-in for Telegram's window, not in
Telegram: the same engine, Telegram's launch signed as the journeys sign it,
none of Telegram's own buttons drawn.
