# A kept sale, delivery, stock correction, count and order's step answered to whoever lost the right — 2026-12-01

Baseline: `5ba3d560` (main with #256).
Branch: `feat/kept-ops-without-right`. Owner: business-rules.md,
"«Повернення»: four readings after #105" (2026-10-18): «the same rule for a kept sale, debt
payment, delivery, stock correction or order's step whose person lost the
right: yes, later».
Status: built, reviewed and proven locally: the backend suite passed, 3495
on PostgreSQL 17 (with its declared gaps: the catalogue's evaluation and
the installed packages' lock); the lost-right journeys 21 of 21 after the
last change, the six touched specs 314 of 314 before the review's fixes
(their rerun, with `stocktake.spec.ts`, ran as this was committed; CI runs
all); every way of breaking it tried caught but one equivalent, whose code
was removed. Not yet tried on a real phone; readings wait for the owner
(Decided here).

## Why this was next

A phone keeps an operation whose answer it never heard and holds that
store's screens until it learns the outcome (ADR-0013). A return (2026-10-18)
and a debt payment or write-off (2026-10-21) resent by whoever recorded
them, once they lost the right, are answered what they recorded, or that
nothing was. A kept sale, delivery, stock correction or order's step was
refused before its lookup, with nothing said of what was recorded, and held
that phone in that store until a manager gave the right back. The owner had
chosen the same answer for them, later; after #256 the user chose it next.

## What exists now

- **The server answers a sale, a delivery, a stock correction, a
  stocktake's count or an order's step resent by whoever may no longer
  make it** with what that very request recorded, or refuses for the right
  saying nothing was (`recorded: false`). The phone settles it either way,
  and the store's screens are free.
- **Anyone else's command, or another request under the same command,** is
  refused as it came; the same key from another person is
  `IDEMPOTENCY_CONFLICT`.
- **Only a right taken away goes there,** or a private warehouse's own
  permission (`reason: PRIVATE_WAREHOUSE`); a store not theirs or not
  trading, a warehouse no longer reached or closed, still wait (owner,
  2026-10-08).
- **The phone says it in the right's words:** «Продаж не записано: у вас
  більше немає права продавати. Зверніться до менеджера. Якщо товар уже
  віддали покупцю — передайте папір менеджеру, щоб внести продаж з
  паперу.»; «… ще не підтверджено: …» when the refusal says nothing;
  «Приймання», «Коригування», «Підрахунок», «Операцію «…»» the same; a
  manager's own right, «Зверніться до власника»; «Клієнт забрав» proven
  unrecorded, the paper at the order's prices.
- **An order's step answered to someone who may no longer see orders**
  says it over the screen they are on, never opening «Замовлення».
- **A new order is an order's step here** (the phone keeps it with the
  steps): answered so too.

## Decided here, not by the owner

Readings for the owner, each built as described (put to her in the owner
pack on 2026-12-02: № 88–91):
- **Which refusals are looked up.** Only a right gone, or a private
  warehouse's own permission. A store not theirs or not trading, a
  warehouse the store no longer reaches or closed, «Брак», an unknown
  stocktake or order still refuse before the lookup, and the phone waits
  (owner, 2026-10-08, as a debt payment's). A return's warehouse no longer
  reached or closed is looked up (owner, 2026-10-18): the same for these,
  or not?
- **The right first, then the warehouse,** as a return's: a person who lost
  both is looked up, and a command proven unrecorded settles even where
  its warehouse closed — the lookup, not the warehouse, says what was
  recorded.
- **Losing only the right to read sales** still refuses a sale's replay
  (as before, `test_sale_regressions.py`), and that phone waits; losing the
  right to sell as well is answered. The review noted the oddity: losing
  less holds the phone longer. The own path needs no right to read sales.
- **The words** (business-rules.md, 2026-12-01): «… не записано: у вас
  більше немає права …», «… ще не підтверджено: …», the right named in
  each screen's words; «Зверніться до власника» for a manager's own right
  (to correct, to count, to take goods borrowed or on consignment), as a
  write-off's; the paper lines after a sale and «Клієнт забрав» proven
  unrecorded.
- **A new order counts as an order's step** — the owner named «order's
  step»; the phone keeps a new order with them.

Carried out so, not for the owner:
- an order's answer names no other order of its waybill;
- a sale's command answered with an empty shelf is refused as it came,
  never said unrecorded (the shelf was recorded);
- a body the server refuses is refused first, 422 before the right's 403;
- a command recorded before its answer was kept (no snapshot) is refused
  as it came;
- an order's step whose order this person may no longer read keeps the
  step's own answer, or asks for it again under its command.

## How it was built and proven

Server — each computes the refusal for the right before the key is
claimed, claims it, answers a replay from the cache, and only then, when
refused, looks the command up under its own lock and writes nothing:
- `backend/app/api/v1/inventory.py` — `_locked_command`, `_right_refused`,
  `_own_answer`; a delivery's and a correction's handlers; the supplier
  debt's right for goods borrowed or on consignment.
- `backend/app/modules/stocktake/service.py` — `_locked_count`,
  `count_refusal` (was `may_count`), `own_count`;
  `backend/app/api/v1/stocktakes.py`.
- `backend/app/modules/sales/service.py` — `_Basket` / `_basket` (the
  basket's checks and print, lifted out of `create_sale`), `own_sale`;
  `backend/app/api/v1/sales.py` — `_right_to_sell_refused`.
- `backend/app/modules/orders/service.py` — `_right_refused`,
  `_locked_command`, `_own`; `create_order`, `transition_order`,
  `change_shipping`.
- `backend/app/modules/authz/locations.py` — a private warehouse's
  refusal names `reason: PRIVATE_WAREHOUSE`; `authz/scope.py` — the
  docstring of `require`.

Phone:
- `frontend/src/cash/errors.ts` — `RIGHTS`, `lostRightText`, a manager's
  own rights to the owner; `saleErrorText`, `receiptErrorText`,
  `adjustmentErrorText`, `orderErrorText` (`ORDER_RIGHTS`, «Клієнт
  забрав»'s paper line).
- `frontend/src/inventory/Stocktake.tsx` — `countErrorText`.
- `frontend/src/orders/commands.ts` — a read of the order refused for the
  right keeps the step's own answer, or asks for it again.
- `frontend/src/App.tsx` — `stepAway`: a step, a new order or «Клієнт
  забрав» answered to someone who may no longer see orders, over their
  screen, «Зрозуміло».

Tests (`backend/tests/integration/`):
- deliveries: answered to whoever received it, refused to anyone else, a
  delivery never received said so, a resend waiting for its first sending
  — on its key and, under another key, on its command's lock
  (`test_receipt_command_identity.py`); `test_refusals_record_nothing.py`;
- corrections: `test_adjustment_command_identity.py`;
- counts: `test_warehouse_stocktake.py`;
- sales: answered, never recorded, someone else's, an empty shelf, in
  parts (`test_sale_refusals_record_nothing.py`); `test_sale_regressions.py`;
  `test_snapshot_import.py` (a clarification);
- orders: a step, one never taken, someone else's, no other order named,
  where it goes, a new order, a resend waiting for its first sending
  (`test_customer_orders.py`); in parts (`test_customer_credit.py`);
  `test_order_shipping.py`;
- a private warehouse: `test_private_locations.py`.

Journeys (`frontend/e2e/outage.spec.ts`): a delivery, a stock correction,
a stocktake's count, a sale, a new order and an order's step, each
answered as recorded, proven unrecorded and refused saying nothing (18);
«Клієнт забрав» proven unrecorded, and confirmed to someone who may no
longer read orders; a sale at a private warehouse no longer theirs. 1344
journeys (21 new).

Ways of breaking it tried (scratchpad runners, not kept):
- server, 25: 24 caught. One survived as equivalent — the count's own
  check of the right repeated the one inside `_may_count`; removed. One
  survived at first — «Клієнт забрав» in parts without the right to sell
  in parts — and is caught by a new case in `test_customer_credit.py`.
- phone, 16: all caught.

## Review

An independent review of the diff, before the first commit, found no write
and no leak on the looked-up path, and no race: each is answered only to
whoever made it, under its print, and a first sending still running is
waited for. It found, addressed:
- **«Клієнт забрав» confirmed to someone who may no longer read orders
  said nothing:** its outcome is said on the card, which they cannot open.
  It is now over their screen, as a step's; a journey proves it.
- **The resend's wait was proven only on its key,** not on the command's
  lock the code relies on: the delivery's case now runs under another key
  too, and an order's step — which has no key — has its own case. A
  mutant taking the lock away is caught by both.
- **A new order** kept by someone who lost the right still held the phone:
  answered as a step now, with its own tests and journeys. Answered to
  someone away from orders, it says the kept command's sentence, not
  «Зарезервовано…».
- **Checked and left:** the right before the warehouse (a reading above);
  losing only the right to read sales (a reading above).

## Not covered here

- **On a real phone:** a person's right taken away while a sale, a
  delivery or an order's step waits.
- **Other kept commands** — an empty shelf's report, transfers, supplier
  invoices and returns, the catalogue's, «Каса»'s — still hold that phone
  until the right is back (risk register).
- **Pre-existing, found by the review:** a step's replay to someone who
  may sell but no longer read orders names the store's other orders of its
  waybill, as the step itself does; the phone asks for it again only when
  its read of the order is refused. Untouched.
