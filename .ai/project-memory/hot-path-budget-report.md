# The hot path, finally measured (M1-028 input) — 2026-09-29

Baseline: `ba71c87` (the till, on `feat/m1-025-sale-till`).
Status: measured, repeatable, both server budgets met. One budget is not.
Evidence: [`output/verification/2026-09-29-hot-path/`](../../output/verification/2026-09-29-hot-path/).
Harness: `backend/scripts/measure_hot_path.py`, re-runnable for the release gate.

## Why now

The plan set these budgets at revision 3 and said in the same sentence that
they were "to be measured, not assumed". They never were — it is the oldest
open item in the project, carried in six reports. Two changes since then put
work on that path and neither was measured either:

- **M1-029** added a warehouse-access join to every stock command;
- **M1-023** added a shared advisory lock per warehouse to all of them, on the
  `POST /sales` hot path, explicitly flagged as unmeasured.

The till (M1-025) is the first client that can generate this load, and the
receiving and correction screens will sit on the same foundation. If the hot
path had a problem, this was the moment it was cheapest to find.

## Result

Three runs plus a fourth after cleanup, all consistent. Worst p95 seen across
every run:

| Case | p50 | **p95 (worst of 4 runs)** | p99 | Budget | |
|---|---|---|---|---|---|
| `GET /catalog/stock-options` | 5.4–6.1 | **7.6** | 26.0 | 300 ms | pass, ~40× |
| `GET /catalog/stock-options`, 6 sellers | 19.3–20.5 | **40.4** | 46.5 | 300 ms | pass, ~7× |
| `POST /sales`, 1 line | 8.6–10.0 | **15.0** | 34.7 | 500 ms | pass, ~33× |
| `POST /sales`, 1 line, 6 sellers | 31.9–38.1 | **95.2** | 113.2 | 500 ms | pass, ~5× |
| `POST /sales`, 4 lines, 6 sellers | 46.3–50.9 | **69.1** | 128.0 | 500 ms | pass, ~7× |
| `POST /sales`, **same coat, 6 sellers** | 33.3–35.5 | **60.8** | 62.5 | 500 ms | pass, ~8× |

Dataset: 400 variants × 6 sizes = 2 400 stock keys in one warehouse, 200 units
each — comfortably more than two outerwear shops carry.

**The contended case is not the slow one.** Six sellers fighting over the same
coat came out *faster* at p95 than six sellers selling different ones, because
serialising on one row reduces the concurrent work the database is doing.
Whatever the warehouse advisory lock and the ordered row locks cost, it is not
visible at this scale — which is the specific thing M1-023 asked to be checked.

## What this does and does not prove

It measures the server's own work: request in, receipt out, real PostgreSQL
over loopback. It is a laptop, it is **PostgreSQL 16.2 rather than the pinned
17**, and there is no phone, no mobile network and no Telegram webview in it.

Read it as: *nothing on this path is an order of magnitude wrong, and the two
unmeasured additions cost nothing measurable.* It is not a production load
profile and does not become one by being repeated.

## The budget that fails: taps-to-sale

The plan also sets **taps-to-sale ≤ 5**. Counting discrete touches to sell one
coat on the screen as built, excluding keystrokes:

| | before | after |
|---|---|---|
| open «Продаж» | 1 | 1 |
| choose the warehouse | 2 | **0** |
| choose product and size | 2 | 2 |
| quantity (already `1`) | 0 | 0 |
| focus the price field | 1 | 1 |
| «Додати в кошик» | 1 | 1 |
| «Продати» | 1 | 1 |
| **total** | **8** | **6** |

plus typing the price in every case.

**Two taps removed here.** The sale API states that "the client may prefill it
when the store reaches only one warehouse, but the server never chooses"
(owner decision, 2026-09-17). The till now does exactly that: when a store
reaches exactly one active warehouse it may sell from, that warehouse is
selected and no empty option is offered — there is no choice to make. When it
reaches two, nothing is prefilled and the seller still chooses explicitly.
Pinned by two browser tests; the guard was mutated and caught.

**Six is still over budget, and the rest is the price.** Every sale requires
typing a number. `variant_price` exists in the schema for precisely this —
project.md lists it under confirmed domain rules, "so the seller does not
retype it" — and nothing writes it, nothing reads it and no endpoint exposes
it. The *rule* is confirmed; **who may set a suggested price is not**, so it is
not being guessed. This is owner question Q-F, and it is now a measured budget
failure rather than a preference.

## Changed files

- `backend/scripts/measure_hot_path.py` — new. Refuses any database not named
  `birka_perf`, the same fence `evaluate_catalog` uses and for the same reason.
- `frontend/src/sales/Sale.tsx` — prefill the single sellable warehouse.
- `frontend/e2e/sale.spec.ts` — two tests for the prefill and its boundary.
- `output/verification/2026-09-29-hot-path/` — four runs, raw.

No migration, no schema change, no change to any business rule.

## Verification

- **E2E: 36 passed** (34 + 2), mobile Chromium, real API and PostgreSQL.
- Ruff, ruff-format (155 files), `mypy app scripts` (85 files) clean.
- Frontend lint, TypeScript and build clean.
- The prefill guard was mutated to prefill unconditionally; the
  two-warehouse test caught it.

## Still open after this

- **Q-F (who sets a suggested price)** now blocks a measured budget.
  *Answered and built on 2026-10-01; see the update below.*
- PostgreSQL 17 numbers: this ran on 16.2. Worth one isolated Docker run
  before release, since the release gate will quote these figures.
- A real device profile — phone, mobile network, Telegram webview — is a
  different measurement and belongs with the release gate, not here.
- `time-to-sale ≤ 15 s` is unmeasured: it needs a person, not a script.

## Update — 2026-10-01: the suggested price

The owner answered Q-F the same day; see the
[suggested price report](suggested-price-report.md). The till now prefills a
model's suggested price when the seller picks it. On the built screen, for a
model with a price:

| | taps |
|---|---|
| open «Продаж» | 1 |
| choose the warehouse (one sellable) | 0 |
| choose product and size | 2 |
| quantity (already `1`) | 0 |
| the price (prefilled) | 0 |
| «Додати в кошик» | 1 |
| «Продати» | 1 |
| **total** | **5** |

No typing at all. **The budget is met for a priced model.** A model nobody
has priced is still 6 taps plus typing, so the budget holds only as far as
the shop prices its models. A browser test sells with nothing typed and
checks that the sent price is the suggested one.

## Update — 2026-10-01: the release gate

Measured again because three changes since put work on this path, and none
was measured:
- **PR #47:** the stock options read each model's suggested price;
- **PR #48:** `POST /sales` takes an advisory lock on the basket's command
  id, which it shares with the empty shelf;
- **PR #49:** an account with no access is refused with its own error. It is
  not on this path.

Three runs, on the same laptop and PostgreSQL 16.2, with the same harness
and settings. Evidence:
[`output/verification/2026-10-01-hot-path/`](../../output/verification/2026-10-01-hot-path/).

| Case | p95, 2026-09-29 (worst of 4) | **p95, 2026-10-01 (worst of 3)** | Budget |
|---|---|---|---|
| `GET /catalog/stock-options` | 7.6 | **6.8** | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 40.4 | **58.6** | 300 ms |
| `POST /sales`, 1 line | 15.0 | **10.6** | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 95.2 | **39.8** | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 69.1 | **55.6** | 500 ms |
| `POST /sales`, same coat, 6 sellers | 60.8 | **74.0** | 500 ms |

- **Every case passes with 5× headroom or more.**
- **The one real change:** the catalogue read under six sellers rose from
  ~39 to ~57 ms at p95. Its p50 is unchanged, at about 20 ms. The cause is
  most likely the suggested-price lookup PR #47 added. Each run agrees, so
  it is not noise.
- **The sale's new command lock** costs nothing visible.

**PostgreSQL 17 now has its own CI job**, `hot-path`. It runs on every pull
request and every push to main:
- the same harness;
- through one uvicorn process, as the server runs it;
- on PostgreSQL 17 with the production locale.

It keeps the figures as an artifact. That closes "PostgreSQL 17 numbers:
this ran on 16.2", the open item above. What it fails on changed after its
first runs; see the next update.

**Still open:**
- `time-to-sale ≤ 15 s`, which needs a person;
- a real device profile.

Both are rows of the [release checklist](release-checklist.md).

## Update — 2026-10-01: the first PostgreSQL 17 figures, and what CI fails on

The `hot-path` job's first two runs on PR #50 both passed. Under
concurrency, though, they came much closer to the budgets than the laptop
predicted.

Evidence: `ci-pg17-push.txt` and `ci-pg17-pull-request.txt` in
[`output/verification/2026-10-01-hot-path/`](../../output/verification/2026-10-01-hot-path/).

| Case | laptop, PG 16.2 (worst of 3) | **CI, PG 17 (worst of 2)** | Budget |
|---|---|---|---|
| `GET /catalog/stock-options` | 6.8 | **29.3** | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 58.6 | **290.8** | 300 ms |
| `POST /sales`, 1 line | 10.6 | **49.2** | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 39.8 | **284.7** | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 55.6 | **447.4** | 500 ms |
| `POST /sales`, same coat, 6 sellers | 74.0 | **273.8** | 500 ms |

**Why.** The runner is a private repository's standard Linux machine:
- it has two CPUs by GitHub's documentation. Its log does not say, and the
  harness now prints the count;
- it is about 4–5× slower than the laptop for this work;
- the harness, the API and the database share its CPUs.

**What dominates is Python, not PostgreSQL.** A profile of the catalogue
read, by statement log and `cProfile`:
- 33 statements per request take about 0.75 ms of database time together;
- the request takes about 5.4 ms on the laptop;
- the rest is spread across SQLAlchemy's ORM, FastAPI and serialization,
  with no single hot spot.

Fewer statements would gain a fraction; nothing here would gain a multiple.

**How to read it.** Six sellers asking back to back is roughly fifty
requests a second, about a hundred times what two shops' tills ask.
- One seller has ten times headroom, even on this runner.
- The concurrent cases measure the runner as much as the code.
- A gate on them would fail pull requests at random. Two of six cases came
  within 3 % and 11 % of their budgets.

**So CI now fails on what one seller sees.**
- `BIRKA_PERF_GATE=one-seller` gates only the concurrency-1 cases.
- It still prints every case's verdict; a breach under concurrency is
  marked `(not gated)`.
- `all`, the default, still gates everything, and is the release reading.
- The harness now prints the machine's CPU count beside its figures.
- Checked both ways, with a budget lowered to force a breach:
  - a breach for one seller fails the run;
  - a breach under concurrency fails it only with `all`.

**For the server:** this is the evidence behind the runbook's "2 vCPU"
estimate. A two-CPU machine also running the load generator served six
sellers asking back to back within budget. The shops will ask about a
hundredth as often.


## Update — 2026-10-03: the release reading, every case gated

Release checklist row 22 asked for the reading that gates every case, after
the last change to `POST /sales`. It was last taken before PR #54. The owner
decided on 2026-10-03 that **every case gates the release, six sellers at once
included**, and that the reading is taken on the laptop, as before.

Six changes since then put work on this path, and none was measured with
every case gated:
- **PR #54:** a sale may be paid in parts;
- **PR #57:** store states, the store locked `FOR KEY SHARE`;
- **PR #63:** one more read per stock command, for a list that waits;
- **PR #64:** models held `FOR KEY SHARE` first;
- **PR #65:** sizes;
- **PR #66:** the session epoch, read from the person's row already fetched.

**The harness gained two cases:**
- **The sale paid in parts**, by one seller and by six. Each is a new
  customer paying 400.00 of a 1200.00 coat, so no sale paid in parts went
  unmeasured.
- **Each run now names what it ran on:** Python, PostgreSQL with `fsync` and
  `synchronous_commit`, and the API's environment.

The six earlier cases are unchanged, in name, count, body and order.

Three runs, each on a fresh database, on the laptop and PostgreSQL 16.2.
The API ran as CI runs it: one process, no access log, `WARNING`. Evidence:
[`output/verification/2026-10-03-hot-path/`](../../output/verification/2026-10-03-hot-path/).

| Case | p95, 2026-10-01 (worst of 3) | **p95, 2026-10-03 (worst of 3)** | p50 now | Budget |
|---|---|---|---|---|
| `GET /catalog/stock-options` | 6.8 | **6.3** | 5.5–5.8 | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 58.6 | **72.0** | 21.0–21.4 | 300 ms |
| `POST /sales`, 1 line | 10.6 | **12.1** | 9.4–10.3 | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 39.8 | **192.0** | 39.6–42.9 | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 55.6 | **107.0** | 63.5–64.7 | 500 ms |
| `POST /sales`, same coat, 6 sellers | 74.0 | **65.3** | 40.2–40.9 | 500 ms |
| `POST /sales`, paid in parts | — | **13.6** | 9.7–11.0 | 500 ms |
| `POST /sales`, paid in parts, 6 sellers | — | **90.2** | 49.1–50.1 | 500 ms |

- **Every case passes in every run, gated.** The worst p95 is 192 ms against
  500, which is 2.6× headroom.
- **One seller is unchanged:** about 10 ms for a sale and 6 ms for the
  catalogue read.
- **Six sellers at once are slower than on 2026-10-01.** At p50, a one-line
  sale takes about 40 ms against 33, and a four-line sale about 64 ms
  against 49.
  - The changes above add a read and two row locks to every stock command.
    That fits, but no profile separated them.
- **The 192 ms is one run's tail.** That run's p99 was 236 ms; the other two
  runs gave 47 and 45 ms for the same case.
- **A sale paid in parts costs about what a sale paid in full does.**

This closes row 22 for the laptop. A reading on the real server was an
optional step in the [server runbook](server-runbook.md#the-hot-path-on-this-server-optional);
tried in Docker on 2026-10-09, it cannot run with the server's images, which
do not hold the harness's HTTP client.

## Update — 2026-10-04: the way button, and the drawer's stamp

Cash and card ([ADR-0012](../decisions/ADR-0012-cash-and-card.md)) changed
the till twice: the seller now gives the way of paying with the button that
sells, and every sale's insert runs a trigger that stamps it into its
drawer's period.

**Taps: still 5.** «Продати» became three buttons, «Готівка», «Картка» and
«Переказ», so the last tap gives the way and nothing is guessed. For a model
with a price:

| | taps |
|---|---|
| open «Продаж» | 1 |
| choose the warehouse (one sellable) | 0 |
| choose product and size | 2 |
| quantity (already `1`) | 0 |
| the price (prefilled) | 0 |
| «Додати в кошик» | 1 |
| a way: «Готівка», «Картка» or «Переказ» | 1 |
| **total** | **5** |

A return is +0 taps when the way back is preselected from the sale, +1
otherwise. A debt payment is unchanged: a way button replaces «Прийняти
внесок».

**The release reading,** checklist row 22, was taken again, since the body
gained a field and the insert a trigger.
- **The stamp** takes the store's row `FOR KEY SHARE` inside the insert, and
  reads the newest close's number. It adds no round trip.
- **The harness** sends `"payment_method": "CASH"` in every sale body. Its
  cases are otherwise unchanged.
- **The store's hold is now `FOR KEY SHARE`, as written** (`be806ab`). Until
  then `with_for_update(key_share=True)` had rendered `FOR NO KEY UPDATE`,
  so every command of a store queued behind the one before it.

Before that fix, four readings alternated the two locks on the same working
tree, two of each, in ms:

| Six sellers | p50, old lock | p50, new lock | p95, old lock | p95, new lock |
|---|---|---|---|---|
| `POST /sales`, 1 line | 40.5, 41.7 | 36.8, 35.5 | 44.1, 46.0 | 57.7, 57.0 |
| `POST /sales`, 4 lines | 65.9, 66.4 | 53.6, 52.7 | 78.4, 82.2 | 81.5, 88.8 |
| `POST /sales`, same coat | 41.1, 41.9 | 40.2, 39.7 | 55.2, 52.5 | 90.0, 48.6 |
| `POST /sales`, paid in parts | 50.3, 50.9 | 42.0, 41.8 | 55.5, 54.1 | 69.8, 68.6 |

Medians fell, the tails grew, and every case stayed far inside the budget.
Those readings ran beside a review on the same machine, so they are noisy.
Evidence:
[`output/verification/2026-10-04-store-hold/`](../../output/verification/2026-10-04-store-hold/).

Then the release reading: three runs, each on a fresh database migrated to
`0035`, on the laptop and PostgreSQL 16.2, the API in its `ci` environment.
Evidence:
[`output/verification/2026-10-04-hot-path/`](../../output/verification/2026-10-04-hot-path/).

| Case | p95, 2026-10-03 (worst of 3) | **p95, 2026-10-04 (worst of 3)** | p50 now | Budget |
|---|---|---|---|---|
| `GET /catalog/stock-options` | 6.3 | **6.2** | 5.6–5.7 | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 72.0 | **87.2** | 20.2–22.5 | 300 ms |
| `POST /sales`, 1 line | 12.1 | **11.7** | 9.4–10.1 | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 192.0 | **71.7** | 33.3–41.3 | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 107.0 | **167.6** | 47.8–65.3 | 500 ms |
| `POST /sales`, same coat, 6 sellers | 65.3 | **50.4** | 35.8–40.2 | 500 ms |
| `POST /sales`, paid in parts | 13.6 | **12.1** | 8.9–10.1 | 500 ms |
| `POST /sales`, paid in parts, 6 sellers | 90.2 | **71.0** | 36.8–43.0 | 500 ms |

- **Every case passes in every run, gated.** The worst p95 is 167.6 ms
  against 500, about 3× headroom.
- **One seller is unchanged:** about 10 ms for a sale and 6 ms for the
  catalogue read. The trigger costs nothing one can see.
- **Six sellers at once are faster at the median than on 2026-10-03:** a
  four-line sale about 48–65 ms against 64, a sale paid in parts about 37–43
  ms against 49–50. That fits commands of one store no longer queuing on its
  row.
- **The 167.6 ms is one run's tail.** That run's p99 was 198 ms; the other
  two runs gave 87.0 and 77.8 ms for the same case. The same run also gave
  the catalogue read with six sellers 87.2 ms, against 28.2 and 26.8 in the
  others.

This closes row 22 again, for the laptop.

## Update — 2026-10-08: the mark of a sale typed from paper

The outage work ([ADR-0013](../decisions/ADR-0013-the-server-is-unreachable.md))
gave `POST /sales` an optional mark, «продано під час збою». For an ordinary
sale the field is read as nothing, and the sale sends the same 37
statements as before: its INSERT writes NULL for the mark's two details and
the database defaults the third. No new plpgsql trigger runs (the guard
fires only on an update of its own columns); the new foreign key adds one
internal check per insert, a no-op for NULL.

**Taps: still 5.** «Вношу продаж з паперу» sits above «Склад», off by
default, and asks nothing until ticked; the sellers' list is read only once
it is. A sale typed from paper is 6 for the first of a series (the switch),
then 5, since the switch and «Хто продав» stay on.

**The release reading,** checklist row 22: three runs, each on a fresh
database migrated to `0036`, on the laptop and PostgreSQL 16.2, the API in
its `ci` environment. Evidence:
[`output/verification/2026-10-08-hot-path/`](../../output/verification/2026-10-08-hot-path/).

| Case | p95, 2026-10-04 (worst of 3) | **p95, 2026-10-08 (worst of 3)** | p50 now | Budget |
|---|---|---|---|---|
| `GET /catalog/stock-options` | 6.2 | **11.9** | 9.6–10.3 | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 87.2 | **63.4** | 19.3–19.7 | 300 ms |
| `POST /sales`, 1 line | 11.7 | **17.6** | 11.3–11.8 | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 71.7 | **52.2** | 32.1–33.8 | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 167.6 | **79.1** | 47.4–48.3 | 500 ms |
| `POST /sales`, same coat, 6 sellers | 50.4 | **85.9** | 36.2–38.1 | 500 ms |
| `POST /sales`, paid in parts | 12.1 | **25.0** | 11.2–14.5 | 500 ms |
| `POST /sales`, paid in parts, 6 sellers | 71.0 | **93.9** | 37.6–46.9 | 500 ms |

- **Every case passes in every run, gated.** The worst p95 is 93.9 ms
  against 500, about 5× headroom.
- **One seller is a little slower than on 2026-10-04,** about 11 ms for a
  sale against 10, and 10 ms for the catalogue read against 6, which the
  change does not touch. So the same laptop then read main's own code
  against the branch, alternately, three times each, on fresh databases:
  the two are indistinguishable in every case (catalogue read p50 8.1–10.6
  against 8.2–10.2; a one-line sale 10.0–10.7 against 9.7–10.9; the tails
  of six sellers scatter on both sides). The difference from 2026-10-04 is
  the machine on the day: agents were editing and checking code beside the
  readings. Evidence:
  [`ab/`](../../output/verification/2026-10-08-hot-path/ab/).

This closes row 22 again, for the laptop.

## Update — 2026-10-15: the till's search and one tap of a size

The till's second redesign part ([report](till-redesign-2-report.md)):
a model is found by a few letters, and a tap on its size puts it in the
basket, its quantity and price in the line. `GET /catalog/stock-options`
gained an optional `query` and reads by the model's name; `POST /sales` is
unchanged.

**Taps: 3,** for a model with a price, in a store with one warehouse to sell
from:

| | taps |
|---|---|
| open «Продаж» (the app opens on it, redesign P0-1) | 0 |
| choose the warehouse (one sellable: named) | 0 |
| the search, and three letters typed | 1 |
| the size's chip («M · 2») | 1 |
| quantity (`1`) and price (the model's) | 0 |
| a way: «Готівка», «Картка» or «Переказ» | 1 |
| **total** | **3** |

A model already on the list's first screen needs no search: 2. The next
sale: «Новий продаж» puts the cursor in the search, so 3 again, or 2 for a
model in view after it. A model with no price adds its price, typed; a
store with two warehouses adds the choice of one, once. The journey
`till-search.spec.ts` sells one priced coat by the search, its chip and a
way on a 360 × 640 screen, and the next by «Новий продаж», a chip and a
way; its store sells from several warehouses, so it chooses one first. The
one warehouse named rather than asked is `sale.spec.ts`'s.

**The search's cost.** Every word is a literal `LIKE` on the model's, the
source's and the colour's normalised names, no index, as receiving's search
is; the order adds receiving's order of sizes as a `CASE` over every size
the organisation has. The list without a search reads by name too, through
the same joins, for every screen that reads it («Продаж», «Залишки»,
«Постачальникам», «Нове замовлення»); the first two cases measure it. The
harness has two new cases, last, so the earlier eight compare as before:
`GET /catalog/stock-options · search`, alone and by six sellers,
alternating three letters every one of the 400 models shares (a hundred
rows to order) and «модель N», whose number also matches every model and
colour that contains it, about 160 of the 400: both broad, as a seller's
few letters are.

**The release reading,** checklist row 22: three runs, each on a fresh
database migrated to head, on the laptop and PostgreSQL 16.2, the API in
its `ci` environment, every case gated (`BIRKA_PERF_GATE=all`). Evidence:
[`output/verification/2026-10-15-till-search-hot-path/`](../../output/verification/2026-10-15-till-search-hot-path/).

| Case | p95, 2026-10-08 (worst of 3) | **p95, 2026-10-15 (worst of 3)** | p50 now | Budget |
|---|---|---|---|---|
| `GET /catalog/stock-options` | 11.9 | **12.2** | 7.6–9.8 | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 63.4 | **74.5** | 23.7–25.1 | 300 ms |
| `POST /sales`, 1 line | 17.6 | **12.1** | 9.3–9.7 | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 52.2 | **53.3** | 33.8–34.3 | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 79.1 | **84.8** | 49.8–50.8 | 500 ms |
| `POST /sales`, same coat, 6 sellers | 85.9 | **87.7** | 37.7–38.3 | 500 ms |
| `POST /sales`, paid in parts | 25.0 | **10.9** | 9.4–9.5 | 500 ms |
| `POST /sales`, paid in parts, 6 sellers | 93.9 | **65.8** | 39.8–41.3 | 500 ms |
| `GET /catalog/stock-options · search` | — | **19.3** | 8.4–16.9 | 300 ms |
| `GET /catalog/stock-options · search`, 6 sellers | — | **95.5** | 28.6–31.1 | 300 ms |

- **Every case passes in every run, gated.** The worst p95 is 95.5 ms, the
  search by six sellers, against 300: about 3× headroom.
- **The list without a search reads by name now,** through the joins the
  search needs: by six sellers its p95 is 74.5 ms against 63.4 on
  2026-10-08, one seller's unchanged.
- **`POST /sales` is unchanged,** and its figures are within the earlier
  readings' spread.

## Update — 2026-10-26: the bottom menu's taps

The bottom menu's task list
([redesign/2026-10-26-redesign-tz-navigation.md](redesign/2026-10-26-redesign-tz-navigation.md))
asks for its taps to be recorded here; navigation had not been counted. The
taps from the till, the first screen once the store is open, typing not
counted:

| to | before | after | step | how counted |
|---|---|---|---|---|
| the returns' list | 1 («Повернення») | 1 («Повернути») | P0-1 | the switch under the till's heading, pressed in `till-sections.spec.ts` |
| the debts' list | 1 («Борги») | **1** («Клієнти») | P0-2 | `till-sections.spec.ts`, its counter of presses |
| the orders' list | 2 («Ще», «Замовлення») | **2** («Клієнти», «Замовлення») | P0-2 | the same |
| a new order's form | 2 («Ще», «+ Нове замовлення») | **3** («Клієнти», «Замовлення», «+») | P0-2 | the same |
| the stock | 2 («Ще», «Залишки») | **1** («Товар») | P0-3 | `till-sections.spec.ts`, its counter of presses |
| receiving | 2 («Ще», «Приймання») | **2** («Товар», «Прийшов товар») | P0-3 | the same |
| «Брак» | 2 («Ще», «Брак») | **2** («Товар», «Брак») | P0-3 | the same |
| a section of «Ще» | 2 («Ще», its button) | **2** («Ще», its row) | P0-4 | `till-sections.spec.ts`, the presses |
| another store | 1 («Змінити магазин» in the header) | **2** («Ще», «Змінити магазин») | P0-4 | `till-redesign.spec.ts`, the presses |
| the basket again, after another section | every chip again | **0** | P0-5 | `till-basket.spec.ts`: the same lines, prices and «Разом» back |

The counter is the page's own: every `pointerdown` from the first press,
in a store where this person has both debts and orders. A whole new order,
its search typed, is six taps where it was five (`orders-new.spec.ts`), the
task list's own count. A sale is unchanged — three taps, the till the first
screen — and no server request changed, so the hot path's cases stand as
last measured.

## Update — 2026-10-30: a sale's taps, counted at the till

The frame's task list
([redesign/2026-10-27-redesign-tz-all-on-the-tag.md](redesign/2026-10-27-redesign-tz-all-on-the-tag.md),
P0-5) takes the taps as its acceptance: three for a coat with a price, in a
store with one warehouse and in one with two; five paid in parts. Part 1
drew each size as a cell of its warehouse, and part 2 put the basket in a
sheet over the till ([tray](all-on-the-tag-tray-report.md),
[shortage](all-on-the-tag-shortage-report.md)). The counter is the page's
own, every `pointerdown` from the till, typing not counted
(`till-taps.spec.ts`; the goods and the sale's answer stubbed):

| | one warehouse | two warehouses | paid in parts |
|---|---|---|---|
| the search, and three letters typed | 1 | 1 | 1 |
| the size's cell — in two warehouses, the cell of the one it leaves from | 1 | 1 | 1 |
| the tray's row: the basket's sheet | — | — | 1 |
| «Оплата частинами»: the cursor in the name | — | — | 1 |
| the name, the phone and the sum paid now, each closed by the keyboard's key | — | — | 0 |
| a way: «Готівка», «Картка» or «Переказ» | 1 | 1 | 1 |
| **total** | **3** | **3** | **5** |

- **Two warehouses add nothing now:** the cell says where the coat leaves
  from, and the sale sends that warehouse with the line. Before part 1 a
  store with two chose one first: 4.
- **The app opened on the till** has the cursor in the search already
  (part 2): two taps, or four paid in parts.
- **Paid in parts:** the keyboard's key moves from the name to the phone
  and to the sum, and after the sum closes the sheet; the way is the fifth
  tap.
- **The shelf's question** (a basket with more than the books hold) adds
  one tap: its answer, which names the way and sells with it («Товар на
  місці — продати 3 · Готівка»).

No server request changed, so the hot path's cases stand as last measured.

## Update — 2026-10-30: «Сьогодні» first for whoever reads the report

Since «Сьогодні» ([part 1](all-on-the-tag-today-1-report.md); the frame's
P0-6, owner decision 2026-10-26, В3), whoever holds `report:view_financial`
in the store opens there, not on the till. From the app's opening their sale
with a price takes «Продаж», then the search, which a tab does not put the
cursor in (review, 2026-10-17), then the size's cell and a way: four taps,
where it was two. A seller still opens on the till with the cursor in the
search: two. The frame's three are counted from the till, and stand.
Whether the owner wants the two taps back is a reading for the owner.

## Update — 2026-10-31: a return's taps, counted at the till

The frame's P1-3 takes a return's taps as its acceptance: four, as before
(«возврат 4 → 4», the frame's §13). Its list is the till's place now
([returns](all-on-the-tag-returns-report.md)); the counter is the page's
own, every `pointerdown` from the till, its switch on «Продати»
(`returns-sale-screen.spec.ts`; the sale, its way and the return's answer
stubbed):

| | taps |
|---|---|
| «Повернути» under the till's heading: today's sales | 1 |
| the sale's row | 1 |
| «Цілі: більше» — a unit counted, the dock over the menu | 1 |
| the way back (the sale's own, offered) | 0 |
| «Повернути покупцю … готівкою» | 1 |
| **total** | **4** |

- **A sale not among today's first rows** takes the search, and its
  letters, before the row: five.
- **A way the sale does not offer** — read and refused, or a sale with
  none — is a tap more: five (the update of 2026-10-04, above).

No server request changed, so the hot path's cases stand as last measured.

## Update — 2026-10-31: the door, and other stores' units under the till's search

The frame's P1-4 and P2-3 ([entry, door, «Ще»](all-on-the-tag-entry-more-report.md)):
- **The door** is a tap, as «Оберіть магазин» was: a store's tag. Whoever
  has one store goes straight in, as before. No tap counted here changes.
- **The till's search** asks each of the person's other trading stores
  where they read the stock once a search — `GET /catalog/stock-options`
  with that store, the case measured at the 300 ms budget — beside the
  till's own read, never before it: the tags come with the till's own
  answer, and a store's line under them with that store's. Nothing is
  asked while nothing is typed, and a search's answer stands a minute. A
  seller of one store asks nothing more; the seed's network owner, at
  «Центр», four more reads a search.

No server request changed, so the hot path's cases stand as last measured.

## Update — 2026-11-01: «Замовлення»'s taps, counted from the menu

The sections task list's P0-1, P0-2 and P0-3
([the thread, the card, «Відправити»](all-on-the-tag-orders-thread-report.md))
ask for the scorecard's orders paths to be counted (sections task list §6).
The taps from the menu, typing not counted:

| path | before | after | how counted |
|---|---|---|---|
| a parcel sent with its waybill | 5 (the orders, the order, the field, «Відправлено») | **3** («Замовлення», the row's «Відправити» — the field in focus — the MainButton «Відправлено») | `orders-list.spec.ts:717` |
| «Прибув на пошту» | 4 | **3** («Замовлення», the knot «Відправлено», the row's «Прибув на пошту») | `orders-list.spec.ts:629` |
| «Клієнт забрав», a way | 3 («Замовлення», the order, its way) | **4** («Замовлення», the knot «Прибув на пошту», the row's «Клієнт забрав», its way) | `orders-card.spec.ts:1309`, its counter of presses |
| a waybill written later | 4 | **5** («Відправлено» among them) | `orders-card.spec.ts:1951`, the same |
| goods come back | 6 | **7** («Відправлено» among them) | `orders-card.spec.ts:2076`, the same |

The last three are one knot further than before: an order sent or at the
post office stands under its own knot, not in the list that opened first
(business-rules.md, "Chosen in chat — 2026-11-01"). The scorecard's «Клієнт
забрав» counted four as its target; a sale is unchanged at the till. No
server request changed, so the hot path's cases stand as last measured.

## Update — 2026-11-01: «Покупці»'s taps, counted from the menu

The sections task list's P0-4 and P0-5
([«Покупці», the card, the payments' words](all-on-the-tag-customers-report.md))
ask for the scorecard's debt paths to be counted (sections task list §6).
The taps from the menu, typing and the keypad's keys not counted:

| path | before | after | how counted |
|---|---|---|---|
| who owes, two stores (the owner) | 5 («Ще», «Змінити магазин», the store, «Ще», «Борги») | **2** («Ще», «Покупці»: a block a store) | `till-sections.spec.ts:338`, its counter of presses; `credits-list.spec.ts:401` |
| a payment from the customer, one debt (a seller) | 5 («Ще», «Борги», the row, the sum's field, a way) | **5** («Ще», «Покупці», the row — the card — «Внесок», a way on S21) | `till-sections.spec.ts:338` for the first two; `credits-list.spec.ts:1032` for the rest |
| the same, two debts in this store | 6 (the chooser's debt among them) | **6** («На який борг вносить?»'s debt among them) | `credits-list.spec.ts:930` |
| a payment at the till | 3 («Внесок», the row, a way) | **3**, unchanged | `credits-debt.spec.ts:1296` |

The scorecard counted 7 through «Покупці» as its target; the field is gone
(S21's keypad), so it stays 5. «Гроші» › «Вам винні клієнти», the target's
one tap for who owes, waits for the task list's P0-7. No server request
changed: the card asks `GET /credits/customers` once a store, five at most,
as the list's blocks ask theirs, and the hot path's cases stand as last
measured.

## Update — 2026-11-01: «Гроші»'s taps, counted from the menu

The sections task list's P0-7
([«Гроші»: where the money is now, what came in](all-on-the-tag-money-report.md))
asks for the scorecard's money paths to be counted (sections task list §6).
The taps from the menu for whoever reads the store's reports (the owner, a
manager), typing not counted:

| path | before | after | how counted |
|---|---|---|---|
| where the money is now, two stores (the owner) | ≥ 12 and a change of store (the scorecard's count: the report, «Каса», the debts and «Накладні» apart, a store at a time) | **1** («Гроші»: the drawers, card, transfers, who owes, what is owed, a line a store) | `money.spec.ts:468` |
| who owes, two stores (the owner) | 2 («Ще», «Покупці») | **1** («Гроші»: the sum and the count a store); 2 to the list («Вам винні клієнти») | `money.spec.ts:468`, `:616` |
| what came in this month | 3 («Ще», «Звіт про продажі», «Цей місяць») | **2** («Гроші», «Місяць»: ways down, stores across) | `money.spec.ts:811` |
| «Каса» | 2 («Ще», «Каса») | **2** («Гроші», «Каса · Центр») | `money.spec.ts:616` |
| «Накладні» | 2 («Ще», «Накладні») | **2** («Гроші», «Ви винні постачальникам») | `money.spec.ts:616` |
| «Закриття» | 3 («Ще», «Каса», «Закриття») | **2** («Гроші», «Закриття») | `money.spec.ts:616` |
| the till's sale, a seller | unchanged | unchanged: a cashier has no «Гроші», «Каса» stays a tab of their own | `money.spec.ts:1113` |

The scorecard's «Де гроші зараз» counted one tap as its target; it is one.
The journeys named walk each path tap by tap; none keeps a counter of
presses, as nothing on the way can be typed or chosen twice.
No server request changed. «Гроші» reads, a store at a time and each by its
own right: the drawer and its last close, today's movements, the debts'
summary and the suppliers' summary, under the keys «Каса», «Покупці» and
«Накладні» read them by; and the network's report once for the day and
once for the period chosen. With five stores that is at most 27 reads on
opening, as often as «Сьогодні» reads, none of them the till's; the hot
path's cases stand as last measured.

## Update — 2026-11-01: «Товар»'s taps, counted from the menu

The sections task list's P0-6 and P1-5
([«Товар»: the model's detail, «Інвентаризація»](all-on-the-tag-goods-report.md))
asks for the scorecard's stock paths to be counted (sections task list §6).
The taps from the menu for whoever holds the till and reads the stock (a
manager where a right is named), typing not counted:

| path | before | after | how counted |
|---|---|---|---|
| a size of a model on every warehouse | ≥ 6 («Ще», «Залишки», a warehouse chosen, then each other warehouse in turn, a page or more each) | **2** («Продаж», the model's name on its search: the grid, a row a warehouse) | `model.spec.ts:496` |
| what is free to sell of a model | ≥ 6, then added up by the person | **2** («Продаж», the name: «Можна продати» under the grid) | `model.spec.ts:189` |
| correct a size's balance (`inventory:adjust`) | 6 and the pages to the size («Ще», «Залишки», the warehouse, «Виправити залишок», a reason, «Записати коригування» — the count typed) | **6** («Продаж», the name, «Виправити залишок», the cell, a reason, «Записати коригування») | `correct.spec.ts:119` |
| change a model's price (`catalog:set_price`) | 5 and the pages to it («Ще», «Залишки», the warehouse, «Змінити ціну продажу», «Зберегти ціну») | **4** («Продаж», the name, «Змінити ціну», «Зберегти ціну») | `price.spec.ts:150` |
| start a warehouse's stocktake (`inventory:adjust`) | 5 («Ще», «Залишки», the warehouse, «Почати інвентаризацію складу», «Почати інвентаризацію») | **5** («Ще», «Інвентаризація», the warehouse's chip, the same two) | `stocktake.spec.ts:112` |
| the till's sale | unchanged | unchanged: the name is a way of its own beside the cells | `model.spec.ts:496` |

The journeys named walk each path tap by tap; none keeps a counter of
presses, as nothing on the way can be typed or chosen twice.
No server request changed. The model's detail reads as the till does, by
the text the model was found by: the warehouses the store sells from a
hundred rows a page, until the model's rows end — one page for a search
that names a model — and each other warehouse it reads by its own
address, the same text; the organization's sizes where receiving's right
reads them. None is the till's own read, which stands as it was: the hot
path's cases stand as last measured.

## Update — 2026-11-16: an idle connection let go after 1 s

CI's hot path job failed once in 30 runs (PR #218, run 43945816140)
with every case printed «pass»: the measuring script stopped on
`httpx.ReadError` in the warm-up of «stock-options · search (6 sellers)».

The cause is the harness, not the API. The measuring client kept an idle
connection 5.0 s (httpx's default `keepalive_expiry`), the same 5 s after
which uvicorn closes one (`--timeout-keep-alive`, not set in CI). A
six-seller case leaves five spare connections; they sat idle through the
one-seller search (220 requests × ~21 ms ≈ 4.7–5 s), and the next warm-up
could write into one the server was closing.

The client now lets an idle connection go after 1 s
(`httpx.Limits(keepalive_expiry=1.0)`), so it never reuses one near the
server's 5 s. The server is run as before.

Proof, a minimal uvicorn app on the locked uvicorn 0.54.0 and httpx 0.28.1:
ten pooled connections each time, reused after 4.990–5.010 s idle.
- httpx's default: 1 `ReadError` in 880 requests, then 1 in 3,300.
- 1 s: none in 3,300.

What is measured is unchanged. Within a case, requests follow each other
far sooner than 1 s, so the samples still ride warm connections. Only a
connection idle between cases is replaced, in the warm-up, which is not
measured. No budget or case changed. The job itself is left to CI.

## Update — 2026-12-03: a kept sale answered to whoever lost the right

#257 changed `POST /sales`: the basket's checks and its print were lifted
out of `create_sale` into `_Basket`, and a sale resent by whoever may no
longer sell is looked up and answered (`own_sale`) instead of refused
([report](kept-ops-without-right-report.md)). #258 did not touch it. An
ordinary sale's path was meant to stay the same; this reading checks it,
as row 22 asks after every change to `POST /sales`.

**The same statements.** A one-line sale in `test_outage_mark.py`'s world
(two shops, a shared warehouse), counted with SQLAlchemy's
`before_cursor_execute`, a first sale and the next: 38 statements each, the
same text in the same order, on main before #257 (`5ba3d560`) and now
(`1c2cd133`). A scratch test, not kept.

**The release reading,** checklist row 22: three runs, each on a fresh
database migrated to head, on the laptop and PostgreSQL 16.2, the API in
its `ci` environment, every case gated (`BIRKA_PERF_GATE=all`). Evidence:
[`output/verification/2026-12-03-kept-ops-hot-path/`](../../output/verification/2026-12-03-kept-ops-hot-path/).
The two «every warehouse» cases, added with the till's two warehouses on
2026-10-17 (#98) and run by CI on every pull request, are in a release
reading for the first time.

| Case | p95, 2026-10-15 (worst of 3) | **p95, 2026-12-03 (worst of 3)** | p50 now | Budget |
|---|---|---|---|---|
| `GET /catalog/stock-options` | 12.2 | **14.1** | 11.7–11.9 | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 74.5 | **78.1** | 27.0–27.7 | 300 ms |
| `POST /sales`, 1 line | 12.1 | **13.3** | 10.7–11.3 | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 53.3 | **58.1** | 39.0–40.0 | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 84.8 | **95.1** | 56.9–59.0 | 500 ms |
| `POST /sales`, same coat, 6 sellers | 87.7 | **53.1** | 42.0–42.1 | 500 ms |
| `POST /sales`, paid in parts | 10.9 | **14.2** | 10.6–10.9 | 500 ms |
| `POST /sales`, paid in parts, 6 sellers | 65.8 | **69.7** | 46.9–47.2 | 500 ms |
| `GET /catalog/stock-options · search` | 19.3 | **21.4** | 10.2–14.0 | 300 ms |
| `GET /catalog/stock-options · search`, 6 sellers | 95.5 | **91.2** | 30.3–30.6 | 300 ms |
| `GET /catalog/stock-options · every warehouse` | — | **11.3** | 9.5–9.6 | 300 ms |
| `GET /catalog/stock-options · every warehouse`, 6 sellers | — | **85.9** | 26.5–27.2 | 300 ms |

- **Every case passes in every run, gated.** The worst p95 is 95.1 ms, a
  four-line sale by six sellers, against 500: about 5× headroom; the
  search by six sellers, 91.2 against 300.
- **Typical times are about a tenth to a sixth above 2026-10-15:** a
  one-line sale by six sellers p50 39.0–40.0 ms against 33.8–34.3, and the
  catalogue read by six sellers, which #257 does not touch, 27.0–27.7
  against 23.7–25.1. So the same laptop then read main before #257 and
  now, alternately, three times each on fresh databases: the two are
  indistinguishable in every case (a one-line sale by six sellers p50
  38.8–40.2 against 39.5–40.3; four lines 57.4–59.4 against 58.0–58.5; the
  catalogue read 25.4–27.3 against 26.8–27.6; the tails scatter on both
  sides — the same coat by six sellers 54.0–91.5 before, 51.7–56.5 now).
  The difference from 2026-10-15 is the machine on the day, not the change.
  Evidence: [`ab/`](../../output/verification/2026-12-03-kept-ops-hot-path/ab/).

This closes row 22 again, for the laptop.

## Update — 2026-12-03: CI's six sellers, over 195 runs

The release sweep read CI's `hot-path` job (`BIRKA_PERF_GATE=one-seller`,
row 9) in each of the last 200 CI runs that finished it: 195 runs, 114 of
pull requests and 81 of main, from 2026-11-07 to 2026-12-02 (UTC), each on
GitHub's four-CPU runner with the harness, the API and PostgreSQL 17 on one
machine. Evidence: [`ci-hot-path-p95-runs.jsonl`](../../output/verification/2026-12-03-release-sweep/ci-hot-path-p95-runs.jsonl),
one line a run, read by [`ci-hot-path-p95.sh`](../../output/verification/2026-12-03-release-sweep/ci-hot-path-p95.sh).

| Case, p95 in ms | Budget | Median | Best | Worst | Runs over |
|---|---|---|---|---|---|
| `GET /catalog/stock-options` (gated) | 300 | 27.8 | 19.7 | 44.6 | 0 |
| `… · search` (gated) | 300 | 30.1 | 22.9 | 80.0 | 0 |
| `… · every warehouse` (gated) | 300 | 25.8 | 18.3 | 42.4 | 0 |
| `POST /sales`, 1 line (gated) | 500 | 35.0 | 23.4 | 108.4 | 0 |
| `POST /sales`, paid in parts (gated) | 500 | 41.0 | 27.3 | 117.0 | 0 |
| `GET /catalog/stock-options`, 6 sellers | 300 | 292.1 | 114.0 | 368.2 | 84 |
| `… · search`, 6 sellers | 300 | 338.4 | 208.7 | 429.5 | 128 |
| `… · every warehouse`, 6 sellers | 300 | 322.4 | 196.5 | 392.5 | 121 |
| `POST /sales`, 1 line, 6 sellers | 500 | 182.3 | 131.8 | 414.0 | 0 |
| `POST /sales`, 4 lines, 6 sellers | 500 | 271.2 | 192.2 | 463.0 | 0 |
| `POST /sales`, same coat, 6 sellers | 500 | 220.1 | 110.5 | 523.2 | 1 |
| `POST /sales`, paid in parts, 6 sellers | 500 | 217.7 | 156.7 | 376.2 | 0 |

- **One seller never failed.** The five cases CI gates are ten times or
  more inside their budgets at the median, and at the worst run 3.8 times (the
  search, 80.0 ms) and 4.3 times (a sale paid in parts, 117.0 ms).
- **Six sellers' reads no longer stay within 300 ms on CI's runner:** the
  search by six sellers went over in 128 runs of the 195, every warehouse
  in 121, the plain read in 84. Their sales stayed within 500 ms but once:
  the same coat by six sellers, 523.2 ms. On 2026-10-01, on a two-CPU
  runner, they came within 3 %. They are printed `(not gated)`, as since
  then, so no run failed on them.
- **The harness changed inside the window:** from 2026-11-17 it lets an
  idle connection go after 1 s (`1d10fdbc`; the section of 2026-11-16).
  Before it, 103 runs, the search by six sellers had a median of 351.0 ms
  and went over in 83; from it, 92 runs, 290.5 ms and 45, about half. The
  plain read by six sellers went over in 50 runs before and 34 since.
- **Mostly the runner's noise.** The same code reads far apart: the plain
  read by six sellers from 114.0 to 368.2 ms. #260, which changed docs and
  evidence only, read 395.9 ms for the search by six sellers, the ninth
  worst of the 195, and the lock bump on #258's branch before it
  (`3cd82e44`) 273.5. The laptop's release reading at head (the section
  above) has the search by six sellers at 91.2 ms, as on 2026-10-15
  (95.5). But the reads did grow since 2026-10-01's 3 %: the search came
  on 2026-10-15 and every warehouse on 2026-10-17, and on the laptop the
  plain read by six sellers went from p50 21.0–21.4 ms (2026-10-03) to
  27.0–27.7 (2026-12-03). Not all of it is the runner.
- **For the server:** the 2026-10-01 section rested the runbook's "2 vCPU"
  estimate on a two-CPU runner that served six sellers within budget.
  CI's runner no longer shows that. What stands is the laptop's reading
  and the shops asking about a hundredth as often. No reading has been
  taken on a machine of the server's size (row 22). Nothing is decided
  here. *(A reading on two of the laptop's CPUs followed the same day: the
  next section.)*

## Update — 2026-12-03: the server's own stack on two CPUs

The runbook sizes the server at 2 vCPU, and rested that on CI's runner of
2026-10-01, two CPUs then, which no longer shows it (four CPUs now; the
section above). So the release reading was taken against the server's own
stack: `infra/docker-compose.yml` — Caddy, the API's production image
(`production`, connecting as `birka_app`, one uvicorn process, JSON logs)
and PostgreSQL 17 — in Docker on the laptop, all three pinned to the same
two of Docker's CPUs (`cpuset`), each under its compose memory limit. The
harness ran on the host, off those two CPUs, as the shops' phones are off
the server, and reached the API through Caddy. Three things differ from a
server:
- the sign-in and per-person limits are raised to 100 000, as in every
  reading: the harness's sellers ask hundreds of times in seconds; the
  limits are still taken on every request;
- PostgreSQL is published on this Mac's loopback, for the harness to seed
  its world as the database's owner; a server never publishes it;
- what runs outside the three containers — Docker writing their logs, the
  port forwarding, the VM's networking — had Docker's other eight CPUs; a
  2-vCPU server carries it on its two.

Each run began on a fresh database, migrated and given the app's role from
`ops` as the runbook does, every case gated (`BIRKA_PERF_GATE=all`), the
containers' CPU and memory sampled every 2 s or so. Then the same on one
CPU, half the size. Main at `923ae6a3`. Evidence:
[`output/verification/2026-12-03-server-sized-reading/`](../../output/verification/2026-12-03-server-sized-reading/),
the stand in its `stand/`; each file's first line, "10 CPUs; harness, API
and database on one machine", is the harness's own, the host's count.

| Case, p95 (worst of 3) | Laptop's host, PG 16.2, API as `ci`, no Caddy (section of 2026-12-03 above) | **Server's stack, 2 CPUs** | Server's stack, 1 CPU | Budget |
|---|---|---|---|---|
| `GET /catalog/stock-options` | 14.1 | **31.2** | 14.7 | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 78.1 | **91.1** | 146.8 | 300 ms |
| `POST /sales`, 1 line | 13.3 | **18.0** | 15.4 | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 58.1 | **67.8** | 80.0 | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 95.1 | **98.1** | 151.6 | 500 ms |
| `POST /sales`, same coat, 6 sellers | 53.1 | **93.9** | 90.4 | 500 ms |
| `POST /sales`, paid in parts | 14.2 | **17.7** | 15.9 | 500 ms |
| `POST /sales`, paid in parts, 6 sellers | 69.7 | **82.5** | 129.8 | 500 ms |
| `GET /catalog/stock-options · search` | 21.4 | **24.0** | 24.9 | 300 ms |
| `GET /catalog/stock-options · search`, 6 sellers | 91.2 | **135.9** | 210.0 | 300 ms |
| `GET /catalog/stock-options · every warehouse` | 11.3 | **28.2** | 29.1 | 300 ms |
| `GET /catalog/stock-options · every warehouse`, 6 sellers | 85.9 | **132.4** | 218.4 | 300 ms |

- **Every case passes in every run, on two CPUs and on one.** On two, one
  seller is about ten times inside the budgets or more; the worst p95 is
  135.9 ms against 300 (the search by six sellers), 2.2 times inside, and
  98.1 against 500 (four lines by six sellers). On one, 218.4 against 300
  (every warehouse by six sellers) and 151.6 against 500.
- **Where the two CPUs go,** in samples taken every 2 s or so, each about a
  second's average, so a peak may fall between them: during the sales the
  API, one uvicorn process, reached 98–99 % with PostgreSQL about 25 %; in
  the last reads, the worst — the search and every warehouse by six
  sellers — PostgreSQL reached 113–114 %, more than one CPU, with the API
  about 65 %, together 179–182 % of 200. The worst reads nearly fill both
  CPUs. On one CPU the three share it, 100 % at peak.
- **Memory stays far inside compose's limits:** the API at most 249 MiB of
  768, PostgreSQL 107 of 1 024, Caddy 22 of 256; nothing killed or
  restarted. The night's backup and drill are not run here; their peaks
  were measured on 2026-10-09 ([report](container-limits-report.md)).
- **Against CI's runner:** the six-seller reads that go over 300 ms there
  in up to two runs of three stay under 136 ms here, on this laptop's
  faster cores, the harness off the stack's CPUs, and two CPUs where CI
  has four: which of these matters is not separated.
- **What it does not show.** This laptop's CPUs (an Apple M5; macOS runs
  Docker's CPUs on its performance and efficiency cores alike) are likely
  faster than a hosting's vCPU: how they compare is not measured. Caddy
  speaks plain HTTP, not TLS; `backup-watch` was not running. The one-CPU
  reading halves the compute, not each CPU's speed.
- **For the server:** the runbook's "2 vCPU" estimate rests on this reading
  now, not on CI's runner. On two of this laptop's CPUs every budget
  holds, and on one still within; the shops ask about a hundredth of six
  sellers' load (2026-10-01). How much slower a hosting's vCPU may be is
  not measured. On 2026-10-01 CI's runner did this work 4–5 times slower
  than the laptop: by these figures, six sellers' reads on cores that slow
  would go over 300 ms, and one seller's would not. A reading on the
  server itself remains the proof.

## Update — 2026-12-15: after the review's fixes

The security review's fixes (#291, `062dc0d`) changed the till's stock read,
`GET /catalog/stock-options`. Receiving's order of sizes used to be a
`CASE` of one branch per size, two parameters each, and an organization
with some sixteen thousand sizes was refused every search. It is now one
array parameter, read per row by `array_position`. #291 and hardening pass
2 (#293) also made the sale's and the read's request bodies refuse unknown
fields (`extra="forbid"`). `POST /sales` does nothing else differently.
The release reading had last been taken on 2026-12-03, before both. Main at
`5e425f2`. Evidence:
[`output/verification/2026-12-15-hot-path-after-291/`](../../output/verification/2026-12-15-hot-path-after-291/README.md).

Taken three ways, each three times on fresh databases, every case gated:
on the laptop's host as on 2026-12-03; on the server's own stack on two
CPUs, as on 2026-12-03 (its stand copied, with a session secret made at
random, since #293 refuses the repository's); and main before #291
(`957ae10`) against main now, alternately, on the host.

| Case, p95 (worst of 3) | Host, 2026-12-03 | **Host, now** | Stack, 2 CPUs, 2026-12-03 | **Stack, 2 CPUs, now** | Budget |
|---|---|---|---|---|---|
| `GET /catalog/stock-options` | 14.1 | **14.7** | 31.2 | **14.5** | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 78.1 | **80.3** | 91.1 | **96.0** | 300 ms |
| `POST /sales`, 1 line | 13.3 | **13.6** | 18.0 | **13.8** | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 58.1 | **52.9** | 67.8 | **64.6** | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 95.1 | **83.2** | 98.1 | **97.3** | 500 ms |
| `POST /sales`, same coat, 6 sellers | 53.1 | **76.9** | 93.9 | **77.5** | 500 ms |
| `POST /sales`, paid in parts | 14.2 | **17.7** | 17.7 | **17.2** | 500 ms |
| `POST /sales`, paid in parts, 6 sellers | 69.7 | **63.7** | 82.5 | **80.2** | 500 ms |
| `GET /catalog/stock-options · search` | 21.4 | **20.7** | 24.0 | **23.2** | 300 ms |
| `GET /catalog/stock-options · search`, 6 sellers | 91.2 | **99.6** | 135.9 | **125.6** | 300 ms |
| `GET /catalog/stock-options · every warehouse` | 11.3 | **26.1** | 28.2 | **26.4** | 300 ms |
| `GET /catalog/stock-options · every warehouse`, 6 sellers | 85.9 | **92.7** | 132.4 | **122.0** | 300 ms |

Main before #291 against main now, alternately on the host, each run's p95:

| Case | Before #291, p95 | Now, p95 | p50, before / now (median of 3) |
|---|---|---|---|
| `GET /catalog/stock-options` | 14.5, 15.2, 14.5 | 15.8, 14.8, 15.6 | 13.3 / 13.2 |
| `GET /catalog/stock-options`, 6 sellers | 73.6, 72.4, 74.2 | 70.6, 71.7, 73.0 | 24.9 / 24.8 |
| `POST /sales`, 1 line | 11.9, 13.0, 12.5 | 15.7, 12.0, 12.2 | 10.9 / 10.8 |
| `POST /sales`, 1 line, 6 sellers | 51.7, 52.0, 51.9 | 50.9, 53.0, 54.1 | 33.6 / 33.5 |
| `POST /sales`, 4 lines, 6 sellers | 75.9, 79.7, 79.8 | 76.4, 80.8, 73.5 | 51.0 / 52.6 |
| `POST /sales`, same coat, 6 sellers | 87.1, 88.9, 90.8 | 56.6, 53.5, 52.7 | 40.6 / 40.8 |
| `POST /sales`, paid in parts | 12.8, 14.0, 14.0 | 13.4, 18.6, 14.5 | 11.7 / 11.7 |
| `POST /sales`, paid in parts, 6 sellers | 64.0, 62.8, 64.4 | 64.7, 85.6, 65.4 | 38.7 / 39.2 |
| `GET /catalog/stock-options · search` | 20.2, 19.7, 20.1 | 19.6, 18.4, 20.1 | 16.9 / 15.7 |
| `GET /catalog/stock-options · search`, 6 sellers | 94.4, 88.1, 93.9 | 90.0, 91.3, 91.9 | 29.1 / 27.3 |
| `GET /catalog/stock-options · every warehouse` | 24.2, 17.4, 24.7 | 17.9, 17.3, 23.7 | 11.3 / 13.6 |
| `GET /catalog/stock-options · every warehouse`, 6 sellers | 93.2, 86.6, 87.9 | 86.7, 85.6, 88.6 | 24.7 / 24.1 |

- **Every case passes in every run, all 12 runs.** On the server's
  stack the worst p95 is 125.6 ms against 300 (the search by six sellers),
  2.4 times inside, and 97.3 against 500 (four lines by six sellers); on
  the host 99.6 and 83.2. The stack's figures are at or under 2026-12-03's
  but one, the stock by six sellers, 96.0 against 91.1.
  On the host, one seller's every-warehouse read is 26.1 against 11.3 then,
  and the same coat 76.9 against 53.1; main before #291 read 24.2 and 24.7
  and up to 90.8 for them the same hour, so it is today's laptop, not the
  change.
- **Before and after #291 the reads cannot be told apart.** The six reads
  of the stock, by one seller and by six, overlap run for run; their
  medians are within 2.3 ms. One p95 moved: the same coat by six sellers,
  87–91 ms before and 53–57 after. Its median is the same on both sides
  (40.6, 40.8), nothing in a sale changed, and this case's p95 has moved
  between about 50 and 90 ms before (53.1 on 2026-12-03, 85.9 and 87.7
  before that; 52.5–76.9 on today's host runs): six sellers waiting on one
  coat's lock.
- **Where the two CPUs go:** the API reached 98–99 % in each run, one
  uvicorn process; PostgreSQL 115–117 %; together they nearly fill both,
  as on 2026-12-03. Memory peaked at 246 MiB of 768 for the API, 108 of
  1 024 for PostgreSQL, 24 of 256 for Caddy; nothing killed or restarted.
- **What it does not show.** The harness's world has six sizes. The new
  order reads an array of every size the organization keeps, once a row;
  with hundreds of sizes (the new limit is 1 000) it is not measured here,
  and neither was the old `CASE` at that count. *Read later the same day*
  ([evidence](../../output/verification/2026-12-15-stock-read-1000-sizes/README.md)):
  with 1 000 sizes kept, the stocked six read first or last, every case
  passed in twelve runs; main's worst p95 is 107.1 ms against 300, and
  1 000 sizes add 1–7 ms to one seller's median, 7–13 ms to six sellers'.
  The old `CASE` was slower at that count in every case, six sellers' median
  by 69–77 ms. The rest is as on
  2026-12-03: this laptop's CPUs against a hosting's vCPU are not compared,
  Caddy speaks plain HTTP, and a reading on the server itself remains the
  proof.

## Update — 2026-12-22: after the libraries and images moved

PR #324 (`3d4f0ee`) moved 25 of the server's 43 libraries, among them all
that carry a request (FastAPI, Starlette, pydantic, uvicorn, uvloop,
httptools, asyncpg), and Python, PostgreSQL (17.11 → 17.12) and Caddy under
them. Neither `POST /sales` nor the stock read changed. Its own checks left
the speed reading out, and the last was of 2026-12-15. Evidence:
[`output/verification/2026-12-22-hot-path-after-refresh/`](../../output/verification/2026-12-22-hot-path-after-refresh/README.md).

Taken on the server's own stack on two CPUs, as on 2026-12-15, three times
on fresh databases, every case gated; and main before the refresh
(`ae19a2e`), with its own images and lock, three times between them. Each
run's p95:

| Case | Before the refresh, p95 | **Now, p95** | p50, before / now (median of 3) | Budget |
|---|---|---|---|---|
| `GET /catalog/stock-options` | 18.3, 13.3, 14.0 | **17.3, 14.4, 13.9** | 11.9 / 12.3 | 300 ms |
| `GET /catalog/stock-options`, 6 sellers | 92.2, 91.4, 83.4 | **86.2, 86.9, 85.2** | 39.0 / 39.9 | 300 ms |
| `POST /sales`, 1 line | 13.9, 13.9, 14.0 | **13.9, 14.5, 14.3** | 12.1 / 11.7 | 500 ms |
| `POST /sales`, 1 line, 6 sellers | 66.7, 66.2, 70.8 | **64.6, 67.4, 64.6** | 41.6 / 41.5 | 500 ms |
| `POST /sales`, 4 lines, 6 sellers | 100.1, 96.3, 106.7 | **108.0, 101.2, 98.5** | 63.6 / 62.4 | 500 ms |
| `POST /sales`, same coat, 6 sellers | 83.6, 76.1, 73.7 | **97.9, 66.7, 93.8** | 46.6 / 47.5 | 500 ms |
| `POST /sales`, paid in parts | 15.8, 16.5, 16.5 | **15.8, 15.0, 17.8** | 13.9 / 13.7 | 500 ms |
| `POST /sales`, paid in parts, 6 sellers | 80.0, 74.8, 78.2 | **82.4, 79.7, 75.9** | 48.4 / 49.1 | 500 ms |
| `GET /catalog/stock-options · search` | 23.2, 22.4, 22.8 | **22.6, 21.8, 22.5** | 19.2 / 19.1 | 300 ms |
| `GET /catalog/stock-options · search`, 6 sellers | 120.0, 132.5, 121.2 | **127.4, 117.1, 125.1** | 50.3 / 51.6 | 300 ms |
| `GET /catalog/stock-options · every warehouse` | 26.6, 25.9, 26.2 | **26.7, 27.0, 26.2** | 14.0 / 13.9 | 300 ms |
| `GET /catalog/stock-options · every warehouse`, 6 sellers | 124.7, 117.1, 128.7 | **121.3, 111.9, 114.9** | 50.5 / 48.9 | 300 ms |

- **Every case passes in every run, all six.** The worst p95 now is 127.4 ms
  against 300 (the search by six sellers) and 108.0 against 500 (four lines
  by six sellers); on 2026-12-15 they were 125.6 and 97.3.
- **Before and after the refresh cannot be told apart.** The runs overlap in
  every case, and no median moved by more than 1.6 ms. The widest is again
  the same coat by six sellers, waiting on one coat's lock: 66.7 to 97.9 now,
  its median 46.6 before and 47.5 after. This stack read 93.9 for it on
  2026-12-03 and 77.5 on 2026-12-15.
- **What it used is as before:** the API at 98–99 % of one CPU, PostgreSQL at
  116 %; at most 262 MiB of 768 for the API, 157 of 1 024 for PostgreSQL, 70
  of 256 for Caddy; nothing killed or restarted.
- **What it does not show** is as on 2026-12-15: a laptop's CPUs, not a
  hosting's; Caddy on plain HTTP; six sizes. The laptop's host, on
  PostgreSQL 16, was not read again. A reading on the server itself remains
  the proof.

## Update — 2026-12-22: what CI warns of

CI gates what one seller sees and, since 2026-10-03, raised a warning for
every six-seller case over its budget. It did so on 33 of the 48 green runs
from 2026-12-15 to 2026-12-22, whatever they changed, so it told nobody
anything. Evidence and all figures:
[`output/verification/2026-12-22-hot-path-pool/`](../../output/verification/2026-12-22-hot-path-pool/README.md).

- **GitHub's machine moves the milliseconds, not the ratio.** From run to run
  a six-seller p95 differs 1.8 to 5.9 times. How many times longer six
  sellers wait than one, by the medians of the same run, went at most 8 %
  over its usual in any case: 3.4 times for the plain read, 4.0 for a one-line
  sale.
- **So the warning is now for the unusual** (`backend/scripts/hot_path_notes.py`):
  a ratio over 1.25 times its usual, or a p95 over twice its budget (the
  worst of the 48 was 1.5 times). On those 48 runs it says nothing. What is
  merely over budget is a line in the run's summary. What fails the run is
  unchanged.
- **It hears what the old one did not.** With every request made to wait for
  the one before it, on the server's stack, it warns in five cases of
  seven, while every p95 is inside its budget. It missed the same coat (5.1
  times, usually 4.6) and the search (4.5, usually 4.1). The stand has two
  CPUs and the usual ratios are GitHub's, with four: some are lower on the
  stand to begin with (the search 2.6), so the same queue weighs less.
- **What it cannot hear:** code slower for one seller and for six alike. That
  is the one-seller gate's, which has ten times headroom, and the release
  reading's (row 22).

**Where the slow end comes from.** Slow requests come six at a time, at even
distances, about 70 ms each time: the whole API stands still. Two causes were
tried on the server's stack:

- *The connections to the database* (5 kept, 5 more opened when needed):
  with all 10 kept, the plain read by six sellers falls from 79–95 to 59–73
  ms and nothing else moves. Left as it is.
- *Python's garbage collector*: with what the API loaded at its start set
  aside (`gc.freeze()`), the reads by six sellers fell from 87, 118 and 118
  to 56, 77 and 91 ms, and one seller's slowest search from 74 to 29. One
  reading, on a scratch copy. Changed the same day, once it was read three
  times over: the next section.

## Update — 2026-12-22: the short freezes, gone

Python's garbage collector walked everything the API had loaded, its code and
models, each time it looked for what to throw away: about 70 ms in which
every request waited. That part never becomes garbage. `backend/app/main.py`
now sets it aside once, at the start (`gc.collect()`, `gc.freeze()`), and
gives it back at the stop. What requests leave behind is collected as before.

Three runs before and three after, in turns, on the server's stack with two
CPUs ([figures](../../output/verification/2026-12-22-hot-path-collector/README.md)):

| Six sellers at once, p95, ms | Before | Now |
|---|---|---|
| Stock | 92, 87, 94 | 54, 63, 54 |
| Search | 121, 123, 122 | 77, 87, 81 |
| Every warehouse | 123, 131, 111 | 84, 84, 87 |
| Same coat | 115, 108, 101 | 77, 78, 91 |

- **The slow end is what moved.** All seven six-seller cases have a lower p99
  in every run; for one seller, the slowest search fell from 82 to 29–44 ms.
  The usual request (p50) is the same, and so is a one-line sale's p95.
- **Nothing was near its budget before,** so the shops may not notice. It
  leaves room on a smaller or busier server.
- **Memory** at its most: 260, 238, 238 MB before, 234, 235, 234 now, of 768.
- ~~**Not read:** the API running for days.~~ Read for an hour on 2026-12-23,
  223 170 requests: it does not grow (below).

## Update — 2026-12-23: six sellers fail CI too

Until now CI failed only on what one seller sees. Six asking back to back
went over 300 ms on GitHub's runner in two runs of three, whatever had
changed, so a breach there told nobody anything. With the short freezes gone
(above) the same code was read 10 times on that runner: PR #327's run, the
merge's, and eight more of the same commit started by hand
([figures](../../output/verification/2026-12-23-six-sellers-in-ci/README.md)).

| Six sellers at once, p95, ms | Budget | Median | Worst | Worst, of its budget |
|---|---|---|---|---|
| Stock | 300 | 99 | 121 | 40% |
| Search | 300 | 126 | 144 | 48% |
| Every warehouse | 300 | 114 | 137 | 46% |
| Sale, one line | 500 | 168 | 253 | 51% |
| Sale, four lines | 500 | 252 | 346 | 69% |
| The same coat | 500 | 150 | 304 | 61% |
| Sale paid in parts | 500 | 200 | 261 | 52% |

- **Every case passed in every run**, and none was unusual against one
  seller. The least room is left by a sale of four lines.
- **CI now fails on every case** (`BIRKA_PERF_GATE: all`), as the owner set
  it for the release reading on 2026-10-03. A change that slows six sellers
  and not one no longer passes.
- **The warning for a queue stays:** on a fast runner sellers can wait for
  each other and still be inside the budget.
- **What it costs:** a runner 1.4 times as slow as the slowest of these would
  fail a run with nothing wrong. In the slowest of the ten one seller waited
  almost half as long again too, which is how to tell the machine from the code: the
  figures are in the run's `hot-path` artifact. If it comes often,
  `one-seller` is one word away.

## Update — 2026-12-23: an hour under steady traffic

What the API loads at its start is set aside from Python's garbage collector
since 2026-12-22 (above), and it had then run for a minute at a time. A
server runs it for weeks. So: the server's own stack on two CPUs, six
sellers, 223 170 requests and 33 657 sales in an hour, the night's backup twice
beside them ([figures](../../output/verification/2026-12-23-long-run/README.md)).

- **Memory does not grow.** 226 to 234 MB from the first minute to the last,
  239 at its most, of 768 allowed; at most 25 files open. Nothing was refused
  or lost, and the API's log has no error.
- **Age costs nothing.** The API started again after the hour answered as
  before it: p50 38 and 39 ms, p95 201 and 171.
- **What slowed is one request, and the shop's day did it, not the hour.**
  «Сьогодні ви продали N шт.» is counted from the seller's own sales of the
  day each time it is asked: 19 ms with 500 of them, 65 with 16 000, 135 with
  33 000 (p50). One person sold all of them here, in one day. The five-year
  rehearsal took 300 a day for both shops together. Everything else took as
  long at the end as at the start, or less.
- **The night's backup beside the traffic** took 5 and 6 s. That minute's
  usual request took no longer than its neighbours'; its slowest took 0.75
  and 0.66 s.
- **Not read:** days on end, and a real server. An hour of this is about
  a hundred of the shops' days in sales, so what grows with each request
  would have shown; what grows with the calendar would not.
