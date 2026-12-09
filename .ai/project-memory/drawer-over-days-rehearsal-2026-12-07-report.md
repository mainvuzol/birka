# The second store's drawer across a real 06:00 — rehearsed 2026-12-07

Baseline: `cc2a256d` (main after PR #271). Since then PR #272 changed an
order's colour and documents only; nothing in the drawer.
Status: rehearsed on a laptop, in Docker, on real pages of the app. The
server was installed at main by the runbook's steps, the shop made with
the child's warehouse, and the two stores traded on both sides of the
night's 06:00 Kyiv, the drawer's day boundary. Nothing was faked: no clock
moved, no row dated back. All 20 checks held; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-05-drawer-over-days/rehearsal.md),
the script beside it, and the first attempt of 2026-12-05
([first-attempt.md](../../output/verification/2026-12-05-drawer-over-days/first-attempt.md)).
Branch: `docs/drawer-over-days-1207`.

## Why this was next

The user chose it on 2026-12-05, after PR #268, with the kept work and the
restore of that day (PR #269). The second store's screens of 2026-12-04
([report](second-store-screens-rehearsal-2026-12-04-report.md)) listed as
not rehearsed «the expected cash of the child's sales in the drawer»: the
drawer is closed once a day, its day starting at 06:00 Kyiv, and only the
first count was made.

## How

One script (`rehearse_drawer_over_days.py`, beside the evidence) installs
the server as the second store's rehearsal of 2026-12-03 did, in the
compose project `birka-edge-check`, Caddy on this Mac's loopback and
nothing else published. The phones are headless Chromium pages, a Pixel
7's screen in Kyiv's time, opened without a Telegram version.

The people:
- Тетяна, a seller of `SECOND` (Магазин у ТЦ), and Ліна, its manager;
- Оксана, a seller of `MAIN` (Магазин на Ринку).

The goods: Марсель чорний 48, 50 and 52, four of each in the child's
warehouse; 48 and 52, two each in the shared one.

The server was built and the shop made at 01:53. The run then waited, by
the wall clock, until 05:30. The build needs the network, and this Mac
was to lose its power and network from 04:00 that night.

## What held

| Part | What was done | What held |
|---|---|---|
| Before 06:00, the business day of 06.12 (05:30) | Тетяна sells Марсель 48 from the child's warehouse, 2 100 cash; Оксана sells 52 from the shared one at `MAIN`, 2 300 cash. Each store's first count: 500 at `SECOND`, 300 at `MAIN`. Then Тетяна sells 50 from the child's warehouse, 2 200 cash | Each «Продаж записано» and «Перший підрахунок записано». The closes list: one first count per store, dated 06.12. Part 1 was done 29 minutes before 06:00. |
| After 06:00, the business day of 07.12 (from 06:00:24) | Тетяна's phone reads the drawer. Тетяна sells 48 from the shared warehouse, 2 400 cash, and 52 from the child's by card, 2 500; takes back the 50 sold before 06:00 (2 200 cash given back); gives 150 out for packets. Оксана sells 52 at `MAIN`, 2 600 cash. Each store closes, the count typed as its own money says | The drawer's last close is the first count of 06.12; not closed today; Тетяна may close; no unclosed days. Тетяна recorded the expense without the manager (201). `SECOND`: «Касу закрито · Магазин у ТЦ · Тетяна · закриття 07.12», «Мало бути 2 750,00 грн», «Порахували 2 750,00 грн», «Збіглося до копійки», card 2 500,00 to check against the terminal. `MAIN`: 2 900,00, «Збіглося до копійки», card 0,00. |
| The closes read back | The owner reads each store's closes for both days; Тетяна sends a second close of the same day through the API | Each store: the first count dated 06.12, the close dated 07.12. `SECOND`'s period: 500 at its start, 4 600 taken in cash (the sale after its first count, before 06:00, and the one after), 2 200 given back, 150 out, 2 750 expected and counted. The sale before its first count is in no period's sum; `MAIN`'s sales are in none of `SECOND`'s. The second close: 422 `ALREADY_CLOSED_TODAY`, `recorded: false`, with when and by whom. Тетяна's «Каса» after it: «Касу закрито». No console errors on either page. |

## Findings

None in the app or the documents. What the run shows:
- **A day that had only a first count is not an unclosed day.** After
  06:00 the drawer offered «Закрити касу» for the new day, and the close
  covered everything since the first count: both business days' cash.
- **A return across 06:00 comes out of the drawer that gives the money.**
  The coat sold at 05:30 and taken back at 06:00 left the new day's drawer
  2 200 lighter. The close expected exactly that.
- **The closes list is today's business day unless asked**
  (`date_from`/`date_to`). The first attempt's own script read it without
  them after 06:00 and stopped on an empty list; that was the script, not
  the app.

## Three nights to cross one 06:00

- **2026-12-05:** crossed 06:00, then stopped on the script's slip above
  (kept as `first-attempt.md`). Part 1 and the first three steps after
  06:00 had held as they did here.
- **2026-12-06:** the run waited with one long sleep. The Mac slept with
  its lid closed on battery, and a sleep does not count the time the Mac
  sleeps. It woke at 07:36, past 06:00, so both counts fell on one business
  day and «Закрити касу» was never offered. That output was dropped.
- **2026-12-07:** the wait is by the wall clock, a minute at a time. Woken
  too late for part 1, the run waits for the next 06:00 instead. The
  install runs first, before the wait.

To repeat it on a laptop: keep the lid open. `caffeinate -i` holds the Mac
awake on battery only while the lid is open; `-s` holds it only on power.

## Not rehearsed

- **A difference at the close and the bot's word to the owner:** both
  counts matched; the bot token is the tests' fake.
- **A close kept on a phone across 06:00:** counted before 06:00 and sent
  after it.
- **A whole day with no close at all** (`unclosed_days`).
- **A manager closing the child store's drawer**, and the owner's view of
  both stores' days.
- **Telegram's MainButton:** the pages were opened without a Telegram
  version.

The first four were rehearsed on 2026-12-09, the kept close and the day
with no close as the phones showed them
([report](drawer-gaps-rehearsal-2026-12-09-report.md)).

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
