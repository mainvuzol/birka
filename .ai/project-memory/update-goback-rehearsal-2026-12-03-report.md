# A new version, and going back, rehearsed again — 2026-12-03

Baseline: `2a03bbe6` (the install and restore rehearsal, merged as PR #264).
Status: rehearsed end to end on a laptop, in Docker. One update crossed
`0039`, `0040` and `0041`; then the server went back by each of the
runbook's three ways. Every command held, and the server's side of what the
runbook says of those three migrations held, as far as it was tried (below).
Four things in the runbook were fixed:
- going back by the downgrade now says where the previous release's head
  revision is written;
- the downgrade's block now says to stop if it refuses;
- going back whole on the same server lists the customers erased since the
  backup before the database goes, no longer after;
- the downgrade and the code alone end with the readiness check, as an
  update does.

Evidence: [the second run](../../output/verification/2026-12-03-update-goback-rehearsal/rehearsal.md),
with the first run and the script beside it.
Branch: `docs/update-goback-rehearsal-1203`.

## Why this was next

The user chose it on 2026-12-03, after PR #264. The update and the three
ways back were rehearsed once, on 2026-10-09, across `0038`
([report](update-rehearsal-report.md)). An update and going back by the
code alone ran twice more that evening, with the app's own role
([report](app-db-role-report.md)) and with every container held
([report](container-limits-report.md)). Since then the runbook has said what
three migrations mean for an update and for going back:
- `0039`, the outage mark on returns and payments;
- `0040`, a whole warehouse's stocktake;
- `0041`, the first days' paper, «з паперу».

It said so from the migrations and the code, not from a rehearsal (release
checklist, row 14).

## How

One script (`rehearse_update_goback.py`, beside the evidence) ran the
runbook's blocks, each in `/bin/sh -e` from the server's `infra/`, in a
shell that has not read `.env`. It takes the log, the server's shell, the
signed sign-in and the shop from the install rehearsal's script of the same
day.

**The old release:** main at #84, `50dbac4d` (2026-10-10, before #85
brought `0039`), schema `0038`. Nothing under `infra/` has changed since, so
the update needs no new setting. It was installed with the first install's
commands. Then:
- the owner and both stores, and a seller;
- an opening list of 7, approved, and a delivery of 4;
- four sales: one typed from paper during an outage (yesterday, 18:00), two
  in parts;
- Марія paid off; Ірина owes 1 000.

**Stand-ins, where a laptop is not a server:**
- **The code:** a clone of this checkout stands for `/srv/birka`. Its
  `git fetch` reads the clone's origin, this checkout.
- **The build:** every block's `docker compose build`, as written. Docker's
  cache held both releases' layers, and each build took seconds. The log
  keeps only each block's last lines, so it does not show whether anything
  was fetched.
- **The image prune** at the end of an update was not run: on this Mac it
  would reach other projects' images and the build cache.
- **The database's volume** is `birka-edge-check_db_data`, the rehearsal's
  Compose project's. On a server it is `birka_db_data`.
- **Compose:** an override file in `COMPOSE_FILE` keeps the containers on an
  internal network, with Caddy alone on this Mac's loopback; `curl -k` for
  Caddy's own certificate. The bot's token was the tests' fake one.
- **The owner's computer:** a directory; `age` run from the ops image;
  `infra/pull-backups.sh` read the server's directory as a local path.
- **The app was used through its API, through Caddy,** as its screens call
  it, with a signed sign-in. A page left open was stood for by the payload
  the old release's page sends.
- **Step 7's first query** ran just before going back whole's block. The
  runbook now puts it inside the block, after the API and the watcher stop.

**Two runs:**
1. The first had eight failed checks, all one mistake of the script's
   (below). Every block and every other check held.
2. The second ran the runbook's blocks as first fixed (the head revision,
   step 7, the readiness check), and held every one of its 42 checks. The
   fourth fix, the downgrade's «stop here», came from the review after it;
   the script runs each block with `sh -e`, which stops there anyway.

Each block took 3 to 16 seconds. Removed afterwards: the containers, the
volumes, the run's files and secrets. Docker was stopped, as it was found.

The script's last step was to build the kept images at main again, but it
named them `50dbac4d`: its release was exported before the checkout, and
the release is baked into the images. They were built again by hand at
main, as `2a03bbe6`, and the script now exports after the checkout. The
runbook's blocks export after theirs, and the API named the right release
at every step.

## What held

| Part | What was done | What held |
|---|---|---|
| A new version | "A new version"'s block whole: a backup, `fetch` and `checkout`, the release, the build, `alembic upgrade head` (`0038 → 0041`), `scripts.app_role`, `up -d`, the readiness check | The backup's manifest names `0038`. The first `curl` met Caddy's 502 and retried, as the block says. Then: schema `0041`; the API runs main, as `birka_app`, every container held; stock, sales and debts as they were. The old release's paper sale reads as an outage's, not «з паперу». A page left open sends an outage's mark as it always did, with no `first_days`, and it is taken. |
| Going back, 2, while lossless | The head revision read with `grep` from that backup's manifest; the block: a backup, the downgrade by the new code, the old code, the build, `up -d`, the readiness check | Schema `0038`: no first days' column, no stocktake tables. The API runs `50dbac4d`, with stock, sales and debts as before. Updated again by the block: `0041`, nothing changed. The stocktake's tables, made again, are the app's to read: the update's `scripts.app_role` gives their rights. |
| What only the new version records | A stocktake, one coat counted short; Ірина pays 100, typed from paper during an outage; the downgrade asked | Refused by `0040`: «0039 cannot hold a stocktake of a whole warehouse: 1 exist. Keep this revision.» It changed nothing: `0041` and its column stand. `0041`'s own step runs before `0040`'s, and the whole downgrade is one transaction (`migrations/env.py`); the log keeps only the refusal. The new code still runs. |
| | A first days' paper sale, three days back; Марія erased on request | Taken, «з паперу»; Марія's name gone. |
| Going back, 1: the code alone | The previous commit, the release, the build, `up -d`, the readiness check | The old code runs on the schema left at `0041`, and nothing recorded is lost: the stocktake's count is in the stock, Ірина owes 900, Марія stays erased. The first days' sale reads as an outage's, «продано під час збою». A page of the new version's first days' sale (422), payment typed from paper (422) and stocktake (404) are refused, and nothing is recorded. An ordinary sale is taken. |
| Fixed forward | The update's block whole | Nothing to migrate. The old code's sale reads with no mark; the first days' sale is «з паперу» again. |
| Going back, 2, again | The block | Refused by `0041`: «0040 cannot hold the mark «з паперу»: 1 rows carry it. Keep this revision.» Nothing changed; the new code runs. |
| Going back, 3: everything, on the same server | The owner's computer collects the nights and opens the one the update took first; step 7's first query; the block: the state being left backed up, the old code, the build, the API and the watcher stopped, the database and its volume removed, `pg_restore`, `scripts.app_role`, `up -d`, the readiness check | Its SHA-256 equals the manifest's. Before the database goes, the query lists Марія. After the block: schema `0038`, the old code, and the state before the update back exactly (stock 7, four sales, Ірина owes 1 000, Марія named). Марія's name is read on the restored database, and the owner erases her again on the old code. |

**The old code here is `0038`'s.** It predates all three migrations, so
each refusal above is the earliest one's:
- the first days' sale is refused because the outage mark has no
  `first_days` there (as `0040`'s code would refuse it, but `0040`'s code
  was not run);
- the payment typed from paper is refused because a payment takes no mark
  before `0039`.

## Findings

**Going back by the downgrade did not say where the previous release's head
revision is.** The block's `alembic downgrade <the previous release's head
revision>` names it, and nothing else did. It is written down already:
every night's manifest names the schema it was taken at, the backup the
update takes first among them (`"alembic_revision":
"0038_customer_erasure"` here). **Fixed:** the runbook says so, with
`grep -H alembic_revision backups/birka-*Z.json`. The newest night from
before the update names it. It also says that the server keeps a week of
nights and the owner's computer three months.

**The downgrade's block did not say to stop when it refuses.** The
update's block says «if this fails, stop here». The downgrade's did not, and
a refusal there is by design. Typed or pasted into an ordinary shell, the
block would carry on after a refusal: it would check out the old code and
start it, going back by the code alone without meaning to. The rehearsal
runs each block with `sh -e`, which stops at the refusal, so it did not show
this; the review after it did. **Fixed:** the downgrade's line says
«if this refuses, stop here: the new code still runs».

**Going back whole on the same server read the customers erased since the
backup too late.** It sent the administrator to restoring for real's step 7
after the block. Step 7's first query lists the customers erased on request
since that backup, from the database being left, and the block removes that
database with its volume. Before the block, the query listed Марія. After
it, the same query found nothing: the restored audit log is the backup's.
To find her, the administrator would have had to restore the kept backup of
the state being left somewhere else, or the owner to remember her.
**Fixed:** the runbook lists them before the database goes, inside the
block, after the API and the watcher stop, so no erasure lands in between.
Step 7's second query and the owner's erasing stay for after.

**The downgrade's block and the code alone ended at `up -d`.** The update
and going back whole end with the readiness check, which retries while
Caddy answers 502. The rehearsal checked readiness itself after both.
**Fixed:** both now end with the same check.

**The server's side of what the runbook says of `0039`, `0040` and `0041`
held, as far as it was tried:**
- an update needs nothing more;
- going back by the code alone loses nothing;
- the old code reads the first days' paper as an outage's, and refuses what
  only the new version records;
- `0040`'s and `0041`'s downgrades refuse once their data exists.

What was not tried is under "Not rehearsed".

**Eight checks of the script's were wrong,** all in the first run, all one
mistake. The check of what the API runs compared the newest migration's
file name, `0041_first_days_mark.py`, with the bare revision. The values
were right each time (`2a03bbe6` and `0041`, or `50dbac4d` and `0038`). The
check was corrected.

## Not rehearsed

- **A phone:**
  - a page left open across the update, beyond the payload it sends;
  - a kept first days' operation held on going back by the code alone, and
    the old page's «Не вдалося прочитати збережений продаж…»;
  - the app reopened after each step.

  Rehearsed on 2026-12-04
  ([report](phone-going-back-rehearsal-2026-12-04-report.md)).
- **Going back to `0040`'s code,** where only «з паперу» is new: the old
  code here was `0038`'s.
  Rehearsed on 2026-12-04, back by the code alone to `7d6835db`
  ([report](phone-going-back-rehearsal-2026-12-04-report.md)).
- **A first days' return or payment**, and **a return typed from paper**:
  only a first days' sale and an outage's payment.
  Rehearsed on 2026-12-04: a first days' return and payment, and a return
  typed from paper during an outage
  ([report](phone-going-back-rehearsal-2026-12-04-report.md)).
- **`0039`'s downgrade refusal** on its own: `0040`'s and `0041`'s come
  first.
  Rehearsed on 2026-12-04
  ([report](phone-going-back-rehearsal-2026-12-04-report.md)).
- **A finished stocktake's message** waiting while the old code runs: nothing
  reaches Telegram here.
  Rehearsed on 2026-12-19, with a stand-in Telegram: written on main while
  Telegram did not answer, sent once by `7d6835db`'s watcher after going
  back by the code alone
  ([report](bot-during-update-rehearsal-2026-12-19-report.md)). Again
  that day across `0040`, back to `50dbac4d`, which has no stocktake code:
  the message waited and main's watcher sent it once after the upgrade; a
  count kept on a page was refused by the old server and recorded once
  from the app opened again
  ([report](back-across-0040-rehearsal-2026-12-19-report.md)).
- **The build from Docker Hub:** both releases built from Docker's cache. A
  server going back to an older commit needs Docker Hub to still serve its
  base images' digests ([known risks](known-risks.md)).
  Rehearsed on 2026-12-04: main built from nothing, then the release of
  2026-10-16 on the same engine with its own locks
  ([report](build-from-nothing-rehearsal-2026-12-04-report.md)).
- **The image prune** after an update.
  Rehearsed on 2026-12-04, on a Docker engine of its own: it deleted nothing
  ([report](amd64-build-rehearsal-2026-12-04-report.md)).
- **The bot's message during an update:** each block took seconds, and the
  watcher waits 5 minutes.
  Rehearsed on 2026-12-19: the block pasted whole, its migration failing,
  the owner and the administrator told after 5.0 minutes, and again
  within a minute of the migration
  ([report](bot-during-update-rehearsal-2026-12-19-report.md)).
- **The server's own:** `sudo`, a domain, cron, and the volume's own name.
- **A migration on years of data.** *(Rehearsed on 2026-12-19 for `0041`,
  in restoring for real: 1.9 s on five years of two stores
  ([report](older-night-big-dump-rehearsal-2026-12-19-report.md)).)*

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
