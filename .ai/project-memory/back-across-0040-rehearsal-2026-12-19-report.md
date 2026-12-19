# Going back by the code alone across `0040` with a stocktake under way — rehearsed 2026-12-19

Baseline: `d9877b7` (main, PR #314).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 13:59 Kyiv.
All 9 checks held on the second run. The first run's one miss was the
rehearsal's own check: the Telegram stand-in keeps a message's fields as
sent, so "silent" reads `"true"`, not `True`. That run's evidence showed the
same message as the second's. The app's code is main's, unchanged.

Evidence: [the second run](../../output/verification/2026-12-19-back-across-0040/rehearsal.md),
[the first](../../output/verification/2026-12-19-back-across-0040/rehearsal-first-run.md),
and the script beside them.

## Why this was next

The server runbook («Going back», 1) says going back by the code alone
across `0040` is safe. It makes two claims no rehearsal had seen:

- a finished stocktake's message not yet sent waits until the server is
  upgraded again;
- a count recorded whose answer was lost, resent to the old server, is
  refused and stays kept until the server is upgraded again.

On 2026-12-03 the refusals across `0040` were tried through the API alone
([report](update-goback-rehearsal-2026-12-03-report.md)). On 2026-12-19 the
message waited across going back to `7d6835db`, a release that has
stocktakes and sent it
([report](bot-during-update-rehearsal-2026-12-19-report.md)). Going back to
a release from before 2026-10-11, which has no stocktake code, was left
there as not rehearsed.

The user picked it on 2026-12-19 as «Back across 0040».

## How

One server, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), every other network internal. Telegram was the
stand-in of 2026-12-07 on the compose network. Лариса's phone was a
headless Chromium page (`phones.mjs`), as before.

1. **The shop at main** (`d9877b7`, `0041`): installed, the places, the
   goods and the people of the earlier runs.
2. **A stocktake finished while Telegram does not answer** (the stand-in
   not started). Олена counts one position of «Спільний склад», 7 against
   8, and finishes it. Лариса begins the next on her page and counts the
   same position; the answer to her count is lost, and her page goes off
   the network.
3. **Going back by the code alone to `50dbac4d`** (main on 2026-10-10,
   `0038`): checked out, built, `up -d`. That release has no stocktake
   code at all, so this crosses `0041`, `0040` and `0039`. Telegram answers
   again. Лариса's page, left open, comes back on the network.
4. **Forward again to main:** the update block, with the line that moves
   the database first (the runbook's paragraph «From a release before
   2026-12-14»). Then Лариса's page, first left open, then opened again.

## What held

| Part | What was done | What held |
|---|---|---|
| The shop | main installed | main runs on `0041`. |
| The stocktake | Finished, Telegram not answering | The owner's message waited: `PENDING`, 2 tries. |
| Лариса's count | Recorded, its answer lost, the page off the network | The page keeps `stocktake-count-pending`. The server holds 2 stocktakes, 1 open, 2 counts, 1 message. |
| Going back | `50dbac4d` built and started | The API and the watcher run `50dbac4`, on the schema left at `0041`. The three stocktake tables are as they were. |
| Her page left open | Back on the network | The page resent her count: refused, `404`. It reads the stocktake and its positions: `404` each. It keeps the count and says «Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться.» Nothing is recorded. |
| The message | 4 minutes with Telegram answering | Not sent; its row unchanged (`PENDING`, 2 tries). The old release has no code for it (`git grep` finds no `stocktake_message` there). |
| Forward again | The block with the database moved first | Every line held, 13.7 s from the build on. The readiness line answered `502` once, then `ready`. main runs on `0041`. |
| The message | main's watcher | Sent 0.2 minutes later, once, to the owner alone, silent: «Інвентаризація: склад «Спільний склад», магазин «Магазин на Ринку». … Нестача: 1 од. (позицій: 1). …». `SENT` after 3 tries. |
| Her page | Left open, then opened again from the bot | Left open, it sent nothing within half a minute and still said the count was not confirmed. Opened again, it sent the count once (`201`) and said «Підрахунок записано один раз». Her phone keeps nothing. The server holds the same 2 counts. |

## What it shows

- **Both claims hold as printed.** The message written by main waited
  through the old release and was sent once after the upgrade. The kept
  count was refused by the old server and stayed kept. Nothing was
  recorded twice or lost.
- **The kept count needs the app opened again after the upgrade.** Left
  open, the page did not send the count again by itself. The runbook said
  "until the server is upgraded again" and now adds "and the app
  reopened", as its `0039` bullet does.
  - **Fixed in the server runbook:** the `0040` bullet now says the
    message is sent once after the upgrade, that the count waits until the
    app is reopened, and points here.
- **The database move before the migration** held a third time. This was
  the first time from a release older than 2026-10-16.

## Not rehearsed

- **Real Telegram and a phone in Telegram:** a stand-in and Chromium
  pages, as before.
- **Pressing «Перевірити результат» on the old server:** the page resent
  the count by itself when it came back on the network, which is the same
  request. The words it showed afterwards are logged.
- **Going back whole, or by a downgrade, with a stocktake's message
  waiting:** `0040`'s downgrade refuses once any stocktake exists (rehearsed
  on 2026-12-03).

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
