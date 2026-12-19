# Going back by the downgrade and whole, and a session's end, with pages left open — rehearsed 2026-12-04

Baseline: `385188b4` (the three rehearsals, merged as PR #267).
Status: rehearsed end to end on a laptop, in Docker, with real pages of the
app open in a browser beside the server. One server went from main on
2026-10-16 (`7d6835db`, `0040`) to main (`0041`), back by the downgrade,
forward again, refused a second downgrade, back whole from the backup, and
forward once more; then the pages were left open past their session. Every
command held, and so did every check of the second run (42 of 42). Nothing
in the runbook was wrong; it now says what the pages did.

Evidence: [the second run](../../output/verification/2026-12-04-going-back-pages/rehearsal.md),
the [first run](../../output/verification/2026-12-04-going-back-pages/first-run.md)
and the script beside them. Branch: `docs/screens-goback-amd64-1204`.

## Why this was next

The user chose it on 2026-12-04, after PR #267, with the second store's
screens and the amd64 build. The phone rehearsal of 2026-12-04
([report](phone-going-back-rehearsal-2026-12-04-report.md)) went back only
by the code alone. Its "Not rehearsed" listed:
- going back by the downgrade or whole, with a page left open;
- a page left open for hours.

## How

One script (`rehearse_going_back_pages.py`, beside the evidence) ran the
runbook's blocks, each in `/bin/sh -e` from the server's `infra/`. It takes
the phones (`phones.mjs`), the old release's shop and the ledger from the
phone rehearsal's script, and the log, the server's shell and the backups'
collection from the install rehearsal's script of 2026-12-03.

**The phones** are pages of the app in a headless Chromium, as in the phone
rehearsal: a Pixel 7's screen in Kyiv's time, each its own storage, opened
as Telegram opens it. "Reopened" is a fresh load of the page, as from the
bot, with the phone's storage kept. Three sellers of `MAIN`: Оксана, Дарина
and Ніна.

**The old release:** `7d6835db` (#93), `0040`, installed with the first
install's commands; an opening list of 7 approved, deliveries, two cash
sales.

**Stand-ins**, as in the rehearsals before:
- a clone of this checkout for `/srv/birka`, builds from Docker's cache
  (about 10 s each);
- the image prune not run: other projects' images are on this Mac. It is
  rehearsed in the throwaway engine of the amd64 rehearsal;
- Caddy alone on this Mac's loopback, `curl -k`; the tests' fake bot token;
- **a session of 180 s, not 12 hours:** the rehearsal's own Compose file
  gives the API `BIRKA_SESSION_TTL_SECONDS: "180"` for part 7 only.

**Two runs.** The first stopped on the script's own mistakes:
1. it expected Ніна's page to send its refused first days' sale by itself
   once the network was back, after the update forward. The page does not:
   its alert asks to check («Перевірте результат ще раз…»), and it sends on
   «Перевірити результат продажу», or when reopened. The second run waits
   45 s, then taps the button, and logs which happened;
2. it looked for a «Повернення» tab the redesigned menu does not have, to
   make a page read again. The second run sends the page back to the
   screen (`visibilitychange`), as the e2e journeys' `comeBack` does.

The second run took under 7 minutes; the first stopped after 4. Removed
afterwards: the containers, the
volumes, the run's files and secrets. The kept images were built at main
again.

## What held

| Part | What was done | What held |
|---|---|---|
| A new version | `7d6835db` → main, the update's block; the three pages opened | The API runs main on `0041`; Ніна sells on the new page. |
| Going back by the downgrade, pages open | Оксана keeps a sale never sent (no network), Дарина's sale recorded, its answer lost; the downgrade's block whole to `0040`, then the old code | Nothing lost. Back on the network, both pages left open resend to the old code: Оксана's recorded, Дарина's answered as recorded and not again; «Продаж записано один раз»; neither phone keeps anything. Ніна's page left open sells on the old code. A phone opening the app gets the old page. |
| A first days' sale on the old code | Ніна types one with no network, on the new page left open | Back on the network the old code refuses it (422) and records nothing; the phone keeps it, «Продаж ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі він не запишеться.» |
| Forward again, pages open | The update's block; Ніна's page back on the network | The update took a backup first, at `0040`. Ніна's page sends nothing by itself within 45 s; on «Перевірити результат продажу» the sale is recorded once, «з паперу», «Продаж записано один раз». Оксана's old page sells on the new code. |
| The downgrade asked again | Once a «з паперу» sale exists | Refused by `0041`: «0040 cannot hold the mark «з паперу»: 1 rows carry it. Keep this revision.» Nothing changed; the pages sell on. |
| Going back whole, pages open | Оксана keeps a sale never sent, Дарина's recorded with its answer lost, Ніна's answered; the backup the last update took, opened on the owner's computer, restored on the same server as the runbook says | The archive's SHA-256 equals its manifest's. The ledger is the backup's: 5 sales lost since it, Ніна's first days' sale among them. The pages stay signed in across the restore. Both kept sales are sent to the restored server and recorded: Оксана's for the first time, Дарина's again, the restore having taken the first. Ніна's answered sale is gone, and Ніна's page kept nothing that could send it again. Reopened, the old page; Ніна sells on it. |
| A session's end | Fixed forward; the API's session 180 s; Оксана keeps a sale never sent, Дарина's recorded with its answer lost; the pages left 192 s | Each page's next request is refused (401) and it says «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.» Ніна's sale tried then is kept the same way. No page signs in again with its old launch data, and nothing is recorded. Reopened from the bot, each signs in and settles once: Оксана's and Ніна's recorded, Дарина's not again. |

## Findings

None in the runbook or the app: what "Going back" says held with the pages
left open. The runbook now says what they did (going back, ways 2 and 3,
and a page left open past its session in "Keeping it running").

**Noticed, for the owner's reading, not changed:**
- **After going back whole, a page left open still shows the receipt of a
  sale the restore took.** Ніна's page kept «Продаж записано» on screen
  while the server no longer had the sale; nothing on the phone says it is
  gone. The runbook says what is lost (whatever was recorded since the
  backup), not who should know or how it is typed again.
- **A kept operation refused once is not resent when the network comes
  back.** It waits for its check button or for the app to be reopened, as
  its alert asks; the runbook's "reopen the app on every phone" covers it.

**Read in the code while writing this, and tried in the amd64
rehearsal:** a sign-out (`scripts.people sign-out`) raises a number kept
with the person in the database (`app_user.session_epoch`), and removals
and role changes are rows there too. A whole restore therefore brings back
the access and the sign-ins in its backup. Nobody's changed between the
backup and the restore here, so the pages stayed signed in. The amd64
rehearsal the same day signed a phone out, took a seller out and blocked a
store after the backup: the restore undid all three. The restore now lists
such changes before the database goes, and they are made again
(restoring for real, step 8;
[report](amd64-build-rehearsal-2026-12-04-report.md)).

## Not rehearsed

- **A phone in Telegram:** the pages ran in Chromium. Telegram's WebView,
  its cache and the bot's button were not used.
- **Twelve hours:** the session was 180 s, set by the rehearsal's own
  Compose file; the code's default is 12 hours (owner, 2026-10-03).
- **A launch payload older than its hour:** each reopening signed afresh.
  Rehearsed on 2026-12-19: a session it gave in its hour went on past it; a
  reload past the hour was refused and asked for the bot's button
  ([report](past-six-old-launch-rehearsal-2026-12-19-report.md)).
- **Returns, debt payments and stocktake counts kept on a phone** across
  the downgrade or the restore: only sales were kept.
  Rehearsed on 2026-12-05
  ([report](kept-work-going-back-rehearsal-2026-12-05-report.md)).

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
