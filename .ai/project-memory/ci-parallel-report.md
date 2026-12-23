# CI in parts run at once — 2026-12-13

Branch: `ci/parallel-1213` (from `939d3d6`).
Status: built and checked locally; CI's own run is the proof (see "On GitHub").

## Why

Every pull request waited about an hour for CI. On the last runs before this
change (2026-12-13, `main` and two pull requests):

| Job | Took | Of which |
|---|---|---|
| end to end | 56–60 min | 1 377 journeys, one job, one worker |
| backend | 30–44 min | the database tests **twice**: `pytest -q` runs every test, then "Assert the database tests actually ran" ran `-m integration` again, 15 + 14.5 min |
| everything else | 1–3 min each | |

No business rule, screen or answer of the app changes here.

## What changed

**The database tests run once, in three parts at once.** The `backend` job
keeps lint, types, the import contracts, the migration checks, the catalog
gate and the unit tests (`pytest -m "not integration"`). A new job,
`backend-db`, runs `pytest -m integration --shard I/3` three times at once,
each on its own PostgreSQL 17, each with the PostgreSQL 17 client tools and
age the backup tests need, and each still asserting that its tests passed and
none was skipped.

**The journeys run in five parts at once.** The `e2e` job is a matrix of
five, each its own runner, PostgreSQL 17, seed and API, exactly as the one job
was; `BIRKA_E2E_SHARD=I/5` tells `playwright.config.ts` which spec files are
its own.

**How a part is made** — the same rule on both sides
(`backend/tests/sharding.py`, `frontend/e2e/sharding.ts`):

- a test file is never split: its fixtures, its module state and the order of
  its tests stay as they were;
- files are weighed by the seconds they took (`backend/tests/durations.json`,
  `frontend/e2e/durations.json`), handed out heaviest first, each to the part
  with the least so far, a tie to the lower part, names compared by code point
  — so every runner splits one commit alike, and the parts together run every
  test exactly once;
- a file with no weight yet (a new one) weighs what the others do per test
  (backend) or the median file (journeys) — it still runs, in some part;
- inside a part the journeys keep the alphabetical order of a whole run, so a
  part sees what the seed made and what its own earlier files did;
- files that lean on what another file's journeys leave in the database are
  named together (`TOGETHER` in `e2e/sharding.ts`) and go into one part as one;
  each e2e job first prints its part and refuses a `TOGETHER` that names a file
  that is gone (`node e2e/sharding.ts --check 5`).

Each part keeps its timings for 14 days (`backend-db-junit-I`,
`e2e-report-I`); `python -m tests.sharding junit-*.xml` and
`node e2e/sharding.ts e2e-report-*.json` turn them into the weights again.

## Checked locally

On this Mac, the database and the API set up as CI sets them up
(`~/.cache/birka-runtime/helpers/shard-run.sh`: CI's PostgreSQL 17 image by
digest, fresh for each run, migrated, the app role made, seeded once, the API
as `birka_app`, node and the API in UTC).

- **The journeys, whole, on a fresh database:** 1 377 passed in 40.5 min — the
  first weights (2 414 s of journeys; CI is about 1.4× slower here).
- **The database tests, whole:** 401 s on PostgreSQL 16.2 (CI is about 2.2×
  slower) — the first backend weights.
- **The database tests, in their three parts, each on a fresh database:**
  467 + 566 + 511 = 1 544 passed, 2:07–2:19 each (+ the two backup tests that
  need PostgreSQL 17's client tools, which this Mac has not: they run in CI).
- **The splitting:** the three backend parts select 1 546 database tests,
  each once (`--co`); `tests/unit/test_sharding.py` (14) pins the rule; the
  five journey parts list 1 377 journeys, each once.
- **The journeys, in their five parts, each on a fresh database:** 1 377
  passed, 8.1 min each, after three spec files were fixed (below); **each of
  the 72 spec files alone** on its own fresh database: all pass.

## The journeys, part by part

Five parts of the weights above, each on a fresh database
(`~/.cache/birka-runtime/shards/p5-I/`, then `p5b-I/` after the fixes):

| Part | Files | Journeys | First run | After the fixes |
|---|---|---|---|---|
| 1 | 14 | 369 | all passed, 8.1 min | — |
| 2 | 15 | 259 | 8 failed (`till-sections`) | all passed, 8.1 min |
| 3 | 14 | 281 | all passed, 8.1 min | — |
| 4 | 15 | 229 | 2 failed (`suppliers`) | all passed, 8.1 min |
| 5 | 14 | 239 | 1 failed (`session`) | all passed, 8.1 min |

Three spec files had passed only because of what files before them in a
whole run had left in the database:

- **`till-sections` and `session`** sell at «Центр» from «Склад мережі».
  On a fresh seed nothing has been recorded there yet, so the till says to
  sell on paper and shows no search (`awaiting_first_stock`, owner decisions
  2026-10-02 and 2026-10-16) — in a whole run, earlier files had long since
  received into it. Each now makes sure of it before its first journey:
  `stockedOnce` (`e2e/fixtures.ts`) asks the server whether that warehouse
  still awaits its first stock and, only then, has a person with the rights
  make a model of their own and receive one coat into it, through the API as
  `stores.spec.ts` and `borrowed.spec.ts` already did. Where it does not wait
  — every whole run so far — it does nothing, so a whole run is unchanged.
- **`suppliers`** looked for «Записати накладну» anywhere on «Накладні»; on a
  fresh seed «Центр» has no invoice yet, and the empty list offers the same
  words. The journey checks the title's own verb, so it now looks in the
  header (it was a note in the E2E memory: "two «Записати накладну» = fresh
  seed without supplier-invoices first").

Each of the three, alone on a fresh database: 29, 10 and 23 passed. Nothing
needed `TOGETHER`, which stays empty.

**Every spec file alone.** Once the weights are refreshed from CI's own
timings, files change parts: a file that leans on another could fall apart
from it later even if it does not today. So every other spec file was run
alone on its own fresh database as well (`shards/alone2-*`, `alone3-*`):
**all 72 pass alone**, 1 377 journeys in all, `TOGETHER` stays empty, and any
split of them holds.

One trap on the way, for whoever runs a file alone: Playwright reads a file
named on its command line as a regular expression over the path, so
`correct.spec.ts` also runs `cash-correct.spec.ts`, `returns.spec.ts` runs
`outage-mark-debts-returns.spec.ts` and `today.spec.ts` runs
`till-sold-today.spec.ts`. Name it as `e2e/correct\.spec\.ts`.
`e2e/sharding.ts` matches each file by its whole name, so the parts cannot
catch a neighbour this way.

## On GitHub

The pull request's first run (run 49174860668, 2026-12-13 22:49–23:03 UTC)
took **13 min 17 s** from start to the last job, against about an hour
before. Every job started within 4 s of the run; none waited for a runner.

| Job | Took |
|---|---|
| backend (lint, types, contracts, unit tests) | 2:16 |
| backend database tests 1/3 · 2/3 · 3/3 | 6:29 · 5:54 · 5:41 |
| end to end 1/5 · 2/5 · 3/5 · 4/5 · 5/5 | 13:14 · 12:00 · 12:16 · 12:37 · 12:14 |
| hot path budgets | 2:49 |
| backup and restore drill | 1:20 |
| edge | 1:08 |
| frontend (lint, types, build) | 1:06 |

The parts are within 1 min 14 s of one another, so the weights measured
here held on the runner; refreshing them from its own timings would gain
seconds, not minutes.

**One journey failed in part 3**: `supplier-invoices.spec.ts:488` («an
invoice is recorded on its own screen…»), with two «Записати накладну». This
was a race, not a leftover. «Накладні» opens on «Винні зараз»; a store
that owes nothing — «Центр» on a fresh seed — answers with the empty list,
which offers «Записати накладну» too. The journey looked for the button
anywhere on the screen: here the tap came before the list's answer, on the
runner the answer came first. Running the file alone could not show it,
since the tap usually wins on this Mac. All seven places the file looks
for it on the list now look only in the header (`addInvoice`), as
`suppliers` does. The journeys on «Нова накладна» use the form's own button
and are unchanged.

## The weights anew, one file for the parts, the night — 2026-12-23

- **The parts are even again.** The weights were of 13 December. From five
  runs' logs (91 stretches of journeys with their times, fitted a file at a
  time and checked on the run left out) the parts took 15.4, 12.1, 13.4, 11.8
  and 12.1 minutes on a middling runner; by the new weights each takes 13.0.
  One and the same part differs by 3–5 minutes from runner to runner, so a
  part longer than the rest on one run says nothing. The longest file,
  `outage`, is 7 minutes of it.
- Each part now ends its log with its own files' seconds, so the next time
  they are read there.
- **A part is a workflow of its own** (`.github/workflows/e2e.yml`), called by
  `ci.yml` and by the nightly run in Safari's engine
  ([report](phone-keyboards-safari-nightly-2026-12-23-report.md)).
