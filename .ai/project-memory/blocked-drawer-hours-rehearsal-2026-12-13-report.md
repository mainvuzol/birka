# A blocked store's drawer close kept for under ten minutes, and past 06:00 — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 12 checks held on the first run. One thing was
staged: one phone's clock (below). The app's code is main's, unchanged;
nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-blocked-drawer-hours/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The blocked store's two counts of the same night held a kept close until it
was too late, over ten minutes, and left two items unrun
([report](blocked-counts-rehearsal-2026-12-13-report.md), «Not rehearsed»):
- a block shorter than ten minutes, where the close should go through once
  the store trades;
- a block that outlasts 06:00, where the count is of another drawer's day
  and the page is to say to close as usual in the evening (`cash/errors.ts`).

The user asked, after PR #286 was merged, for as many items as the night
allows, one by one.

A close reaching the server over ten minutes after it was counted is
refused (`COUNT_IS_STALE`, G31). `close_day` asks whether the store trades
first, then the count's age, by the phone's clock measured at each send.
The page's words then depend on the drawer's day of the count and of now,
by the phone's clock, 06:00 to 06:00 (`staleToday`, owner decision
2026-10-21, В3). For a store that traded, those words were seen across a
real 06:00 on 2026-12-09 ([report](drawer-gaps-rehearsal-2026-12-09-report.md));
here the count waits out a block.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The blocked store's two
counts of the same night are loaded for its install, people, phones, the
block, the first count and the kept close.

1. **Installed at main.** Зоряна, a seller of SECOND, makes SECOND's first
   count, 500, on her page. It is moved a business day back (the counts
   pair's staging), so that the next close is an ordinary one.
2. **Under ten minutes.** With no network, Зоряна closes the drawer, 500.
   The owner blocks SECOND. Her page back on the network. The owner lets
   SECOND trade again at once; her app is opened in SECOND.
3. **Past 06:00.** The closes are moved a business day back again. With no
   network, Тетяна, a seller of SECOND, closes the drawer, 500. The owner
   blocks SECOND. Her page back on the network. Her phone's clock is moved
   to 06:05 that morning. The owner lets SECOND trade again; her app is
   opened in SECOND.

**Staged, and only so:** Тетяна's phone's clock, moved with Playwright's
clock on her page (`setSystemTime`). It kept running from 06:05 and stayed
across her app's reopening. The phones' driver is the 2026-12-04
`phones.mjs`, copied at the run's start into the work directory with that
one more command, `clock`. The server's clock stayed as it was (01:17). Its
refusal is by the count's age alone, the same on either side of 06:00; only
the page's words depend on the hour.

## What held

| Part | What was done | What held |
|---|---|---|
| First count | Зоряна on her page | «Перший підрахунок записано», 500; moved a business day back. |
| Kept, short | Зоряна's close with no network, 01:17:21 | «Підрахунок ще не підтверджено» on her page; the server holds no close. |
| Blocked | The owner; her page back on the network | Sent once and refused (403): nothing recorded. Her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.». |
| Trades again, 8 s after her count | Her app opened in SECOND | Sent once by itself and recorded (201): «Касу закрито», «закриття 12.12», «Мало бути 500,00 грн · Порахували 500,00 грн · Збіглося до копійки», «Підрахунок записано один раз.» Her phone keeps nothing; no word of a count come too late. |
| Kept, past 06:00 | Тетяна's close with no network, 01:17:31; blocked; back on the network | The same: kept, then sent once and refused (403), nothing recorded, kept and named blocked. |
| Her clock | Moved to 06:05 | Her page reads `Sun Dec 13 2026 06:05:00 GMT+0200`; the server's clock 01:17:35. |
| Trades again | Her app opened in SECOND | Sent once: refused (422, `COUNT_IS_STALE`), nothing recorded, let go. Her page: «Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття.», not the same evening's «Перерахуйте касу ще раз і закрийте.» She is left on «Каса», with «Каса відкрита · останнє закриття 12.12, 01:17 · Зоряна» and «Закрити касу». |

The pages' consoles logged only their requests with no network, the
refusals (403) while SECOND was blocked, and Тетяна's 422.

## Findings

None. What the run shows:
- **A close kept through a block shorter than ten minutes goes through**
  once the store trades, recorded once, with no word of being late.
- **Past 06:00, the page says to close in the evening,** as `cash/errors.ts`
  has it, and as for a store that traded on 2026-12-09. The refusal leaves
  «Закрити касу» on the screen, as on any open drawer and as on 2026-12-09;
  the words above it say to close in the evening.

## Not rehearsed

- **The evening's close after the block past 06:00,** that the day of the
  lost count goes into it: the server's clock would have to pass 06:00. The
  server's side of a close kept across 06:00 went through the API on
  2026-12-10 ([report](drawer-kept-across-six-rehearsal-2026-12-10-report.md)).
  Rehearsed on 2026-12-19 across a real 06:00, with the evening's close
  after it ([report](past-six-old-launch-rehearsal-2026-12-19-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
