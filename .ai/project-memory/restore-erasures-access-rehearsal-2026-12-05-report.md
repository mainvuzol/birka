# One restore for real with both customers erased and access changed since its night — rehearsed 2026-12-05

Baseline: `3a45e9a2` (the three rehearsals, merged as PR #268).
Status: rehearsed end to end on a laptop, in Docker. A server at main was
used, backed up by cron's command, and then changed on the owner's word:
two customers erased on request, a lost phone signed out, a seller taken
out, a seller given a second store, a manager made a seller, and the second
store blocked. Then it was lost with its volumes. A new server was restored
from the owner's computer by restoring for real's nine steps as written,
and restored again from the same copy in the order this rehearsal led to.
Every command and every check held.

One finding, fixed in the runbooks: **as written, the restored server
started before step 8's people were made again.** From step 6's start
until step 8's sign-out, the lost phone worked and read «Покупці», with the
names and phones of the two customers erased since. Restoring for real now
makes step 8's people before step 6 starts the server; `scripts.people`
needs only the database. Restored that way, the lost phone was refused
from the first answer.

Evidence: [the run](../../output/verification/2026-12-05-restore-erasures-access/rehearsal.md)
and the script beside it. Branch: `docs/kept-work-restore-drawer-1205`.

## Why this was next

The user chose it on 2026-12-05, after PR #268. Restoring for real's step 7
(customers erased since the night) was rehearsed on its own, and step 8
(access changed since) on its own on 2026-12-04
([report](amd64-build-rehearsal-2026-12-04-report.md)). Neither had run
with the other, in one restore, in the order the runbook gives.

## How

One script (`rehearse_restore_erasures_access.py`, beside the evidence)
runs the runbook's blocks whole, each in `/bin/sh -e` from the server's
`infra/`, in the compose project `birka-edge-check`, one server at a time.
It takes the install, the shop and the server's shell from the second
store's rehearsal of 2026-12-03.

The people, on `MAIN` (Магазин на Ринку):
- Оксана, Дарина and Ніна, sellers; Оксана's phone is the one lost;
- Лариса, its manager.

The shop: Лоран шоколад M and L delivered, and three sales in parts, of
1 500 with 500 paid. Марія and Ганна paid theirs off; Ірина owes 1 000.

## What held

| Part | What was done | What held |
|---|---|---|
| The old server | Installed at main; the owner, the stores, the four people; the shop through the API | Оксана's and Дарина's phones signed in; a seller's «Покупці» names the three customers. |
| The night, then the changes | Cron's command by hand (the drill held). Then, on the owner's word: Марія's and Ганна's data erased on request («Стерти дані покупця»); Оксана's phone signed out; Дарина taken out of `MAIN`, the last store Дарина had; Ніна given `SECOND`; Лариса made a seller of `MAIN`; `SECOND` blocked on «Магазини»; one more sale | On the old server, each change held: the two names gone, the lost phone refused (401), Дарина cannot sign in. The owner's computer collected the night. Step 7's first query, on the old database, listed both erasures; step 8's listed the sign-out, the removal, the two grants and the block, in order. Then the old server was lost, its volumes too. |
| Restoring for real, as written | Steps 1–2 (the newest night, opened with the owner's key, its SHA-256 checked), 3 (the database alone), 4 (`pg_restore`), 5 (the schema and the app's role), 6 (`up -d`); then 7 and 8 | The night's stock and sales are back, the later sale is not. **Right after step 6:** the lost phone answered 200, and its «Покупці» held Ірина, Ганна and Марія, all three with phones. Дарина signed in; Ніна had `MAIN` alone; `SECOND` traded. Step 7: both names read on the restored database for the owner, then erased again. Its «Покупці», read by the lost phone before step 8: «Ірина Винна», «—», «—». Step 8, the sign-out first: the lost phone refused, Дарина out, Ніна in `SECOND`, Лариса a seller, `SECOND` blocked again. Step 9: the new server's first night. |
| Restoring again, people first | The same copy, a new server: steps 3–5; then step 8's `scripts.people` lines with only the database up, the sign-out first (3.8 s); then step 6 | From step 6's first answer, the lost phone was refused (401), «Покупці» too, Дарина could not sign in, and Ніна had both stores. Then step 7 in the app (both erased again) and `SECOND` blocked on «Магазини». A sale on the restored server was recorded (201). |

## Findings

**As written, the restored server started before step 8's people were
made again.** Step 6 is `docker compose up -d`; steps 7 and 8 follow, by
hand, and step 8 already said «Make a sign-out first: until it is made
again, the lost phone works». With both kinds of change since the night,
that window holds more than the phone. The restore brings the erased
names back with their phones (risk register), and a lost phone signed in
again reads them in «Покупці». In this script the window was 4 s, because
the script typed steps 7 and 8. By hand they take minutes: reading the
listed names on the restored database, the owner finding each in
«Покупці», then the people one by one. Дарина, taken out since, could sign
in for that time too.

The people need only the database: `scripts.people` runs with
`docker compose run --rm --no-deps api`. Made after step 5 and before step
6's `up -d`, they closed the window: the first answer the restored server
gave the lost phone was 401. The erasures and a store's state still need
the app, so they stay after the start. By then the only people let in are
those the owner left.

Fixed in the documents:
- restoring for real's step 6 makes step 8's people first, the sign-out
  first, and says why; step 8 says the people are made before step 6, a
  store's state once the server runs;
- the server runbook's going back whole has the same line in its block,
  before `up -d`;
- the risk register's two restore bullets (access, and names erased) say
  so.

**Steps 7 and 8 together list and make again what they should.** Both
queries, run on the old database before it went, listed every change
since the night, in order. Both made again on the restored server left it
as the owner had left the old one. Step 9 then took the new server's
first night.

## Not rehearsed

- **The old database gone:** the owner repeats what they remember, as the
  runbook says. Only the listing from the old database was run.
  Rehearsed on 2026-12-06
  ([report](restore-deeper-rehearsal-2026-12-06-report.md)).
- **Going back whole on the same server** (the server runbook's way 3)
  with the people first: the same lines in the same order, but only the
  new server's restore was run. The block's line was moved by this
  rehearsal's reading, not run.
  Rehearsed on 2026-12-06
  ([report](restore-deeper-rehearsal-2026-12-06-report.md)).
- **A customer erased after the night whose debt was then paid or
  changed:** the two erased had paid in full.
  A debt paid rehearsed on 2026-12-06
  ([report](restore-deeper-rehearsal-2026-12-06-report.md)); a debt returned
  on 2026-12-07 ([report](restore-gaps-rehearsal-2026-12-07-report.md)).
- **The lost phone in Telegram:** its session was signed in through the
  API with the tests' bot token before the night, and kept across the
  restore, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
