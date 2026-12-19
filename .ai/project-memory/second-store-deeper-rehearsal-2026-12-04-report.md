# The second store, deeper, rehearsed — 2026-12-04

Baseline: `68312e02` (the second-store rehearsal, merged as PR #266).
Status: rehearsed end to end on a laptop, in Docker, through the API and
with real pages of the app for the phones. One server from main, the seed
with `--with-child-warehouse` on its first run, six people across the two
stores, then:
- both warehouses' lists while their store is blocked;
- a day's work at the second store's own warehouse;
- three people taken out of `SECOND` while each phone keeps a sale there.

Every command held, and so did every check of the second run (56 of 56).
Nothing in the app needed fixing. The runbook gained four notes, and the
Ukrainian page parts of three.

Evidence: [the second run](../../output/verification/2026-12-04-second-store-deeper/rehearsal.md),
with the first run and the script beside it.
Branch: `docs/three-rehearsals-1204`.
The phones' driver and this script's one size match were changed after the
runs, for the PR's CodeQL check; both drivers find the same elements
([check](../../output/verification/2026-12-04-phone-going-back/matchers.md)).
The runs were not repeated.

## Why this was next

The user chose it on 2026-12-04, the second of three rehearsals in a row.
The second-store rehearsal of 2026-12-03
([report](second-store-rehearsal-2026-12-03-report.md)) took the install
past the main store. Its "Not rehearsed" listed:
- a role in `SECOND` taken away while a kept operation waits, on the real
  server;
- at the child's warehouse: a stocktake, returns, the money's close and the
  reports, transfers and orders;
- a store that stops trading while its list waits;
- the flag on the seed's first run;
- a seller of every store.

## How

One script (`rehearse_second_store_deeper.py`, beside the evidence). It
takes steps 1-4, the people's commands and the shop's helpers from the
second-store rehearsal's script. It takes the phones from the phone
rehearsal of the same day ([report](phone-going-back-rehearsal-2026-12-04-report.md)):
pages of the app in a headless Chromium, a Pixel 7's screen in Kyiv's time,
each phone with its own storage, opened as Telegram opens it. The laptop's
stand-ins are those of 2026-12-03: a clone for `/srv/birka`, builds from
Docker's cache, Caddy alone on this Mac's loopback, the tests' fake bot
token.

**The people**, each on the owner's word with `scripts.people grant`:

| Who | Roles | Reaches `SECOND`'s own warehouse |
|---|---|---|
| The owner | the network's owner; `OWNER` in `SECOND` | yes |
| Ліна | `MANAGER` in `SECOND` | yes |
| Тетяна | `SELLER` in `SECOND` | yes |
| Марко | `SELLER` in `SECOND` and in `MAIN` | yes |
| Галина | `MANAGER` in every store; `SELLER` in `SECOND` | yes, as a seller |
| Оксана | `SELLER` in every store | no |

**Two runs.** The first held every one of its 54 checks. The second added
two: the server's own refusal codes to Марко and Тетяна once they were taken
out. It also logged what each phone said, and held all 56.

After the runs, the logs' descriptions of some checks were reworded, and
the script's with them, to name the people instead of "she" or "her". No
command, check or result changed.

Removed afterwards: the containers and the volumes by the script; the
run's files and secrets by hand, which the script now does too. The kept
images were built at main and stay.

## What held

| Part | What was done | What held |
|---|---|---|
| Step 6, the flag on its first run | The seed with `--with-child-warehouse`, the first time | Four warehouses at once: the shared one, each store's «Брак», and `SECOND`'s own, controlled by `SECOND`. The owner, with the network's role alone, is not offered it. |
| Step 7 | The six people above | `SECOND` offers its own warehouse to everyone with a role in `SECOND` itself, with or without a role in every store; not to Оксана. |
| The shared list, its store blocked | Ліна starts the shared warehouse's list through `SECOND`; the owner blocks `SECOND` | Through `MAIN` the list reads its store as blocked. A line is not answered (Галина) and the list is not approved (the owner): `409`, reason `LIST_STORE_NOT_TRADING`. `SECOND` does nothing meanwhile: a sale and Ліна's read of the list are `403 STORE_NOT_TRADING`. Галина rejects it through `MAIN`, saying why. The warehouse is released at once: a new list through `MAIN` with the same file, its lines answered anew, approved by the owner while `SECOND` is still blocked. Seven coats, the same through both stores once `SECOND` trades again. |
| The child's list, its store blocked | Ліна starts the list of `SECOND`'s own warehouse; the owner blocks `SECOND` | Nobody reaches it, not even to reject it. Through `SECOND` it is `STORE_NOT_TRADING`, for Ліна and the owner. Through `MAIN` it is `LOCATION_ACCESS_DENIED`, for the owner and Галина. The list stays in review. Once `SECOND` trades again, Ліна answers it and the owner approves it through `SECOND`. |
| A stocktake | Ліна, through `SECOND` | Refused to Галина, whose right to count comes only from the role in every store (`PRIVATE_WAREHOUSE`), and to the owner through `MAIN`. Ліна counts 48 one short and finishes: one unit short, the stock lowered. |
| Sales | Тетяна, Марко and Галина, through `SECOND` | Each taken. Оксана may not sell there: through `SECOND`, `PRIVATE_WAREHOUSE` with `recorded: false`; through `MAIN`, `LOCATION_ACCESS_DENIED`. |
| Transfers | Ліна: a coat from the shared warehouse in, a suit out | Each where it was sent. Галина is refused (`PRIVATE_WAREHOUSE`), and so is the owner through `MAIN`. |
| An order | Ліна, from `SECOND`'s own warehouse | Taken, one unit reserved. Оксана may not reserve there. Ліна's and Тетяна's lists of `SECOND`'s orders show it; Оксана's does not. |
| Returns | Тетяна's sale returned through `SECOND`; Марко's brought to `MAIN`, Оксана taking it | Through `SECOND`, the coat goes back to `SECOND`'s own warehouse. Through `MAIN`, with no warehouse named, `CHOOSE_A_WAREHOUSE`; naming `SECOND`'s own, `NOT_A_WAREHOUSE_OF_THIS_STORE`; naming the shared one, taken, and the suit is there. |
| The money and the reports | `SECOND`'s drawer, as Тетяна reads it; Тетяна's count; the day as Ліна reads it | The next close is an opening count, which Тетяна may make: taken, nothing expected of it. A second close the same day is refused (`ALREADY_CLOSED_TODAY`). The three sales from `SECOND`'s own warehouse are `SECOND`'s drawer's money and in its sales report. The report shows them to Галина and to the owner too: sale history is read by its own right, not by the warehouse's (business rules, the private warehouse). |
| A role taken away while a kept sale waits | On the phones: Оксана's till in `SECOND`, then Тетяна, Марко and Галина each keep a sale from `SECOND`'s own warehouse with no network. The owner takes each out of `SECOND`. | Оксана's till offers the shared warehouse's sizes and none of the child's. Each kept sale: «Продаж ще не підтверджено». Галина's sale recorded before, resent after through the API with its key, is answered as recorded (the same sale). Back on the network, each phone resends: |
| | Галина, still a manager of every store | Refused for the warehouse with nothing recorded: «Продаж не записано: у вас більше немає доступу до цього складу. Зверніться до менеджера. Якщо товар уже віддали покупцю — передайте папір менеджеру…». The phone lets it go. |
| | Марко, who keeps `MAIN` | `403 FORBIDDEN_STORE`: a store no longer theirs. «Немає доступу до цієї операції або складу. Зверніться до менеджера.» The phone keeps the sale. Reopened, Марко works in `MAIN`: a sale there is recorded, the kept one still on the phone. |
| | Тетяна, out of the last store | `401`, and signing in again is `NO_ACCESS`. «Доступ до магазину закрито. Зверніться до власника.» The phone keeps the sale. |
| | The owner gives Тетяна and Марко `SECOND` back | Each reopens: «Продаж записано один раз»; the phones keep nothing. Two sales recorded, each once; Галина's not at all. |

## Findings

None in the app. What the runbook says of a store that stops trading, of
the second store's own warehouse and of the people held as written. Four
notes were added:
- **The child's list while its store is blocked** (runbook, step 9): nobody
  reaches it, not even to reject it, so the store trades again first. The
  runbook spoke only of the shared warehouse's list.
- **Taken out of a store while their phone keeps a sale there** (runbook
  and the Ukrainian page, step 7): what each of the three phones says; that
  a sale kept out of a store no longer theirs waits until the store is
  given back, and is then recorded once; and that a sale recorded before
  is answered as recorded to someone who still reaches the store (tried
  through the API).
- **The flag on the seed's first run** makes all four warehouses at once
  (both pages, step 6).
- **What was done at the child's warehouse** (runbook, step 9), and that
  the screens of someone given a store back were tried (both pages, step 7;
  it said they were not).

**Noticed, for the owner's reading, not changed:**
- **Марко is told «Зверніться до менеджера»** for a store taken away. A
  store is given back on the owner's word (`scripts.people`), and Тетяна,
  out of the last store, is told «Зверніться до власника». The words are
  the till's generic refusal: a store not theirs still waits (owner,
  2026-10-08), so no lost right's words are said.
- **A network manager reads the child's sales** in `SECOND`'s report
  while refused the warehouse's count and transfers (Галина also sold
  there, as a seller of `SECOND`). That is as the business rules say:
  "Financial sale-history permissions are separate."

## Not rehearsed

- **The phones in Telegram:** pages in Chromium, opened by their address.
- **The screens, but for the till:** the lists, the stocktake, the
  transfers, the order, the returns and the drawer went through the API,
  as the app's screens call it. Only the till's sales were tapped on the
  pages. The list page of a blocked store, with its «Відхилити список», was
  not opened. Opened on the pages the same day
  ([report](second-store-screens-rehearsal-2026-12-04-report.md)).
- **A paused warehouse** under a waiting list.
  Rehearsed later that day
  ([report](second-store-screens-rehearsal-2026-12-04-report.md)).
- **The drawer's expected sum** for a day with the child's sales: the
  first close is an opening count, and the next needs another business day.
  Rehearsed on 2026-12-07
  ([report](drawer-over-days-rehearsal-2026-12-07-report.md)).
- **A return, an order's step, a delivery or a count kept on a phone**
  while its person is taken out: only a sale. A return and an order's step
  were rehearsed on the pages the same day
  ([report](second-store-screens-rehearsal-2026-12-04-report.md)); the step
  again on 2026-12-12
  ([report](role-changed-mid-work-rehearsal-2026-12-12-report.md)).
- **An archived store:** only blocked and active again.
  Rehearsed later that day
  ([report](second-store-screens-rehearsal-2026-12-04-report.md)).
- **A role in `SECOND` changed** rather than taken away: for example, a
  manager made a seller while a count waits. Rehearsed on the pages the
  same day ([report](second-store-screens-rehearsal-2026-12-04-report.md))
  and again on 2026-12-12
  ([report](role-changed-mid-work-rehearsal-2026-12-12-report.md)).
- **The order's later steps** from the child's warehouse: dispatch,
  collection, return. Rehearsed on the pages the same day
  ([report](second-store-screens-rehearsal-2026-12-04-report.md)).

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
