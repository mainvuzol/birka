# The phone across a new version and going back, rehearsed — 2026-12-04

Baseline: `68312e02` (the second-store rehearsal, merged as PR #266).
Status: rehearsed end to end on a laptop, in Docker, with real pages of the
app open in a browser beside the server. One server went from main as it
was just before `0041` to main, back by the code alone, and forward again.
Every command held, and so did every check of the fourth run (41 of 41).
Nothing in the runbook needed fixing; it now says these paragraphs were
rehearsed with the pages.

Evidence: [the fourth run](../../output/verification/2026-12-04-phone-going-back/rehearsal.md),
with the three runs before it, the script and the phones' driver beside it.
Branch: `docs/three-rehearsals-1204`.

**Changed after the runs** (2026-12-04, for the PR's CodeQL check): the
driver no longer takes a pattern from its caller. A name that starts with
given words is now `{"starts": "…"}`, escaped; the two loose matches are
Playwright's own text match; an error is answered with its message alone.
The runs used the driver before (`2db4c5c6`). Both drivers, side by side,
find the same elements for every match the scripts make
([check](../../output/verification/2026-12-04-phone-going-back/matchers.md),
`check_matchers.py`). The runs were not repeated.

## Why this was next

The user chose it on 2026-12-04, after PR #266, the first of three
rehearsals in a row. The update-and-going-back rehearsal of 2026-12-03
([report](update-goback-rehearsal-2026-12-03-report.md)) took the server
across `0039`-`0041` through the API alone. Its "Not rehearsed" listed:
- **a phone:** a page left open across the update, beyond the payload it
  sends; a kept first days' operation held on going back by the code alone,
  with the old page's «Не вдалося прочитати збережений продаж…»; the app
  reopened after each step;
- **going back to `0040`'s code,** where only «з паперу» is new;
- **a first days' return or payment;**
- **`0039`'s downgrade refusal** on its own.

## How

One script (`rehearse_phone_going_back.py`, beside the evidence) ran the
runbook's blocks, each in `/bin/sh -e` from the server's `infra/`. It takes
the log, the server's shell, the signed sign-in and the shop from the
install rehearsal's script of 2026-12-03.

**The phones** are pages of the app in a headless Chromium, driven by
`phones.mjs` beside the script: a Pixel 7's screen in Kyiv's time, each
phone its own browser context with its own storage. Each is opened as
Telegram opens it, the signed sign-in in the address's hash, signed afresh
each time. "Reopened" is a fresh load of the page, as from the bot, with the
phone's storage kept. A phone with no network is the browser's own offline
mode. A lost answer is the request let through to the server and its answer
dropped on the way back.

**The old release:** main on 2026-10-16, `7d6835db` (#93), just before
`0041`: schema `0040`, with the outage's paper and a stocktake, without the
first days' paper. Nothing under `infra/` has changed since. It was
installed with the first install's commands and used through the API:
- the owner, both stores, three sellers;
- an opening list of 7, approved; deliveries;
- Ірина buys in parts, 2 000 with 500 paid;
- four cash sales, the first returned, the return typed from paper during
  an outage.

**Stand-ins**, as in the rehearsal of 2026-12-03:
- a clone of this checkout for `/srv/birka`;
- builds from Docker's cache (seconds each: the install 12.5 s, the update
  9.5 s, the code alone 6.3 s, fixed forward 9.4 s);
- the image prune not run;
- Caddy alone on this Mac's loopback, `curl -k`; the tests' fake bot token.

**Four runs.** The first three failed on the script's own mistakes, each
fixed before the next:
1. the ledger's query used `0041`'s column on `0040`'s schema. `psql`
   printed its error and still exited 0, so the check of the resent sale
   failed. The run then stopped at the new till, which still showed the
   last sale's receipt;
2. the check of the first days' sale, return and payment looked for a
   heading that a recorded return does not have; the ledger itself was
   right. The run then stopped at Ніна's paper switch, which the old page
   shows only once its last receipt is closed;
3. the payment's words were matched with a plain space, where the money
   has a no-break one. That one check failed, and the run went to its end.
The fourth held every check.

After the runs, the logs' descriptions of some checks were reworded, and
the script's with them, to name the people instead of "she" or "her". No
command, check or result changed.

Removed afterwards: the containers, the volumes, the run's files and
secrets. The kept images were built at main again.

## What held

| Part | What was done | What held |
|---|---|---|
| The old release, used | Installed at `7d6835db`; the shop used; a return typed from paper during an outage; the downgrade to `0038` asked | Refused by `0039` itself: «0038 cannot hold the mark «під час збою» on returns and payments…». It changed nothing: `0040`'s own step had run first, and the whole downgrade is one transaction. |
| The old pages | Оксана's page open at the old release; a sale with no network | Kept on the phone, «Незавершений продаж»; the phone holds it. |
| A new version, the old page left open | "A new version"'s block whole | The API runs main on `0041`. A phone that opens the app now gets the new page; Оксана's page is still the old one. Back on the network, its kept sale is sent once and recorded («Продаж підтверджено»); the phone keeps nothing. The old page's paper mode shows its old words, with no question of which paper. A paper sale and a paper return from it are taken as an outage's, not «з паперу». Reopened, it is the new page. |
| The first days' paper | On the new page: «Вношу продаж з паперу» | The sheet asks «Що вносите з паперу?»: «Перші дні, до затвердження залишків» or «Сервер не відповідав». A first days' sale, return and payment, each «з паперу»; the sale's and the return's results name the paper's day and time. |
| Kept on pages of the new version | Дарина's first days' sale and Оксана's return with no network; the owner's payment recorded, its answer lost | Each kept on its phone. The server has the payment; Ірина owes 1 000. |
| Going back, 1: the code alone | The block, to `7d6835db` | The old code runs on the schema left at `0041`. It reads the first days' sale as an outage's. Each page left open resends its kept operation: refused before the lookup (422), still kept, with «… ще не підтверджено: сервер не прийняв запит…». Nothing recorded. Reopened on the old build: «Не вдалося прочитати збережений продаж / збережене повернення / збережений внесок. Не очищайте дані застосунку; зверніться до менеджера.», selling stopped, the kept operation still on the phone. Ніна, who keeps nothing, sells on the old code; its paper mode knows only the outage's mark. |
| Fixed forward | The update's block whole | Nothing to migrate. Each phone reopened: «Продаж записано один раз», «Повернення записано один раз», «Внесок записано один раз»; the phones keep nothing. The sale and the return are recorded «з паперу»; the payment is not recorded again, and Ірина owes 1 000. |

## Findings

None in the runbook or the app. What the runbook says of a page left open
across `0041`, of `0041` on going back by the code alone and of fixing
forward held on the pages as written. Pages left open across the earlier
migrations were not tried.

**Noticed, for the owner's reading, not changed:** a kept operation
refused on going back says two things. The alert says «… ще не
підтверджено: сервер не прийняв запит…», and the kept stub's own line
beside it still says «— сервер не відповів» (`App.tsx`,
`returns/Result.tsx`; the alert, `cash/errors.ts`).
Both are true of different moments; together they read as two reasons.
This was seen while the flows were tried by hand before the runs; the log
keeps only the alert.

## Not rehearsed

- **Going back by the downgrade or whole, with a page left open:** only the
  code alone, which the runbook says the old page meets.
  Rehearsed later that day
  ([report](going-back-pages-rehearsal-2026-12-04-report.md)).
- **A phone in Telegram:** the pages ran in Chromium, opened by their
  address. Telegram's own WebView, its cache of the page, and the bot's
  button were not used.
- **A page left open for hours:** each step took seconds, and the session
  stayed valid throughout.
  A session's end rehearsed later that day, the session cut to 180 s
  ([report](going-back-pages-rehearsal-2026-12-04-report.md)); hours not.
- **The build from Docker Hub:** every build came from Docker's cache. That
  is the third rehearsal of this branch.
- **The image prune** after an update.
  Rehearsed on 2026-12-04, on a Docker engine of its own: it deleted nothing
  ([report](amd64-build-rehearsal-2026-12-04-report.md)).

## CI

Only documents changed, and the script and the phones' driver beside their
evidence: no code, script or test of the app.
