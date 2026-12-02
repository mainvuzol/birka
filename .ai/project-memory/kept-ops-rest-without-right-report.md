# The rest of the kept commands answered to whoever lost the right — 2026-12-01

Baseline: `c32d341c` (main with #257).
Branch: `feat/kept-ops-rest-without-right`. Decided in chat after #257: the
owner's rule of 2026-10-18 (business-rules.md, "«Повернення»: four readings
after #105") named a sale, a debt payment, a delivery, a stock correction
and an order's step; the user chose «Rest of kept commands», in one change,
all but a catalogue match's decision. **The extension is ours, for the
owner to confirm** (business-rules.md, 2026-12-01 (2)).
Status: built, reviewed, the review's fixes made; backend 3505 passed, the
touched journeys 584 passed, mutants caught but the equivalent. Not
committed.

## Why this was next

After #257 a kept sale, delivery, stock correction, count or order's step
is answered to whoever made it once they lost the right. Every other kept
command — a return to a supplier, an invoice's operation, «Каса»'s, an
empty shelf, a correction of the catalogue, a store's state — was still
refused before its lookup with nothing said of what was recorded, and held
that phone in that store until the right came back (risk register).

## What exists now

- **The server answers each of them resent by whoever may no longer make
  it** with what that very request recorded, or refuses for the right with
  `recorded: false`; looked up under its command's lock, or its row's,
  which a first sending still running holds; nothing written.
  - a return to a supplier — as recorded, with no cancellation or set-off
    made since;
  - an invoice's operation (an invoice, borrowed goods sold, a payment, a
    set-off, a write-off) — the invoice as it stands, with that person's
    own entry alone and no cancellation's reason;
  - «Каса»'s close, movement and change of a way — the row recorded;
  - an empty shelf — the shortage, with no right to read sales needed; a
    basket sold under its command refused as it came;
  - a correction of the catalogue — its snapshot, a merge's quantities per
    warehouse included;
  - a store's state — the store as it stands with that person's own change
    alone.
- **Anyone else's command, or another request under the same command,** is
  refused as it came, saying nothing.
- **Only a right taken away goes there.** A store not theirs or not
  trading, a warehouse not reached, still refuse before the lookup, and the
  phone keeps the command, as before.
- **The phone reads every journal whatever the right.** A kept command
  whose screen this person may no longer open — «Каса», «Моделі»,
  «Магазини» — has its banner over the screen they are on (`KeptAway`),
  checked by itself as the app opens: «… записано один раз» with
  «Зрозуміло», or why not, in the right's words. A return to a supplier and
  an invoice's operation keep their banner over any screen, as before.
- **The words** (to be confirmed): «Оплату ще не підтверджено: у вас
  більше немає права вести борги постачальникам. Зверніться до власника.»,
  «Повернення постачальнику не записано: …», «Нестачу не записано: …» and
  the rest by their stubs' names (business-rules.md).
- **An empty shelf recorded, its reading refused** to someone who may no
  longer read sales, is asked for again under its command, as an order's
  step.

## Decided here, not by the owner

- **The extension itself** — the owner named five commands; the rest
  follow the same rule here.
- **A catalogue match's decision is left out:** its identity names no
  person, so whoever resends it could not be told from someone else.
  Answering it needs that identity changed — a migration — and stays a
  reading for the owner.
- **What each answer shows:** a return as recorded, an invoice and a store
  with that person's own entry or change alone — never a colleague's, a
  cancellation's reason or the owner's reasons for other changes. A
  correction's snapshot, a merge's included, is answered whole: it is what
  its person was shown when it was recorded.
- **A close's answer** is said as «Каса» shows it to that person now.
- **Who gives a right back:** the owner for the suppliers', the
  catalogue's, cash out and in, another's way and the stores; a manager for
  closing «Каса», its expenses and selling.
- **The same narrow window** as a return's and a debt's (accepted there by
  the owner): a first sending stalled before it takes its lock while the
  right is taken away. Put to the owner in the owner pack on 2026-12-02
  (№ 91; the extension itself is № 88), unanswered (risk register).

## How it was built and proven

Server — each computes the refusal for the right before its lock, catching
only `PermissionDeniedError`, takes the lock, looks the command up, and
only then, when refused, answers or refuses:
- `backend/app/modules/cash/service.py` — `_own`; `close_day`,
  `record_movement`, `correct`.
- `backend/app/modules/sales/shelf.py` — `_own_shelf`;
  `report_empty_shelf`.
- `backend/app/modules/suppliers/service.py` — `return_goods`;
  `view(as_recorded=True)`.
- `backend/app/modules/suppliers/invoices.py` — `_right_refused`,
  `_own_view`, `_own_entry`; `record_invoice`, `pay`, `set_off`,
  `write_off`. `borrowed.py` — `mark_sold`.
- `backend/app/modules/stores/service.py` — `_own_view`; `change_state`.
- `backend/app/modules/catalog/corrections.py` — `own_correction`;
  `backend/app/api/v1/catalog_corrections.py` — `_command`.
- `backend/app/modules/authz/scope.py` — the docstring of `require`.

Phone:
- `frontend/src/shared/KeptAway.tsx` — new: a kept command's banner over
  any screen, for one whose own screen is shut to this person.
- `frontend/src/cash/errors.ts` — `RIGHTS` and the owner's rights grown;
  `lostText`, `keptChangeText`; `cashJournalText` and `saleErrorText` (an
  empty shelf) in the right's words.
- `frontend/src/suppliers/kept.ts` — `INVOICE_RIGHTS`; `keptSaid`.
- `frontend/src/catalog/Models.tsx`, `frontend/src/stores/Stores.tsx` —
  a kept change refused for the right, in its words.
- `frontend/src/sales/commands.ts` — an empty shelf's reading refused,
  asked for again under its command.
- `frontend/src/cash/Kept.tsx` — `keptCashName`.
- `frontend/src/App.tsx` — the journals read whatever the right, a screen
  turned to only for whoever may open it; three `KeptAway` banners; a
  return to a supplier's, an invoice's and an empty shelf's refusals.

Tests (`backend/tests/integration/`):
- `test_kept_commands_without_right.py` (new, 12): «Каса»'s close, movement
  and change of a way; a close's, a movement's and a store's state's
  resend waiting for its first sending; an empty shelf, and a basket sold
  under its command; a return to a supplier cancelled since; an invoice's
  own entry alone; a write-off; a store's own change alone.
- rewritten to the new rule, with someone else's and a never-recorded case:
  `test_supplier_invoices.py`, `test_supplier_returns.py`,
  `test_borrowed_goods.py`, `test_catalog_rename.py`,
  `test_catalog_retire.py`, `test_catalog_merge.py`.
- a write-off resent in a store that does not trade is refused before its
  lookup, saying nothing (`test_supplier_invoices.py`); borrowed goods sold
  and a write-off never recorded say `recorded: false`.

Journeys (`frontend/e2e/outage.spec.ts`): a return to a supplier, an
invoice's payment, «Каса»'s count and expense, a correction of the
catalogue, a store's state and an empty shelf, each answered as recorded,
proven unrecorded and refused saying nothing (21) — a refusal over a shut
screen put away by «Зрозуміло», a store's state confirmed reading the
stores again; an expense kept by
someone who still opens «Каса» but may no longer record its expenses, said
on «Каса» (2); an empty shelf's reading refused. 1368 journeys (24 new).

Ways of breaking it tried (scratchpad runners, not kept):
- server, 27: 22 caught. Five survive as equivalent, kept as guards:
  - the person's own check beside the command's print, in «Каса»'s, an
    invoice entry's and a correction's — the print names the person;
  - a store's change looked up for another store — the print names it;
  - borrowed goods sold answered without counting the lot — a sale already
    recorded never leaves it short.
  Caught only by cases added for them, after the first round:
  - a manager who may now only sell, resending a way they changed for a
    seller;
  - another basket under an empty shelf's command;
  - another return under a return's command;
  - a payment and its invoice cancelled since;
  - a colleague's payment on an invoice since it was recorded.
  An invoice's own command resent as a payment was asserted too loosely
  (the invoice's id, not its command) and is now asserted saying nothing.
- phone, 24: all caught — «Каса»'s own words for the right only once its
  two journeys were added; the review's three (a right held across the
  network unsaid, nothing changed once confirmed, «Зрозуміло» that puts
  nothing away) by the journeys extended for them.

## Review

A read-only review of the whole diff (a fresh agent, 2026-12-01) found no
high-severity bug. What it found, and what became of it:

- **Fixed — a write-off resent in a store that does not trade was taken
  for a right lost**, settled with `recorded: false` and said in the
  right's words. It is refused before its lookup again, as
  `credit.write_off`, and the phone keeps it (a test; its mutant caught).
  The phone's words for a refusal with no store now name only the rights
  held across the network (`store:manage`, `catalog:merge`), so no other
  screen's words changed.
- **Fixed — whoever lacks the right took the row's exclusive lock** (a
  store's for a close or its state, a lot's for borrowed goods sold). It
  is a shared lock now: it still waits for a first sending, and no
  longer stands in a sale's way (two tests that the resend waits).
- **Fixed — `KeptAway`'s loose ends:** a confirmed command now reads again
  what it changed («Каса»'s, the catalogue's, the stores — a store's state
  via `storesChanged`), and a refusal has «Зрозуміло».
- **Fixed — the tests asserted less than they claimed:** a resend waiting
  for its first sending, a store that does not trade, nothing recorded for
  borrowed goods sold and a write-off. The person's own check beside the
  command's print stays untested on its own: the print names the person
  (an equivalent mutant, kept as a guard).
- **Readings for the owner, left as built:**
  - someone who never had the right now gets 422 or 404 (a reason too
    long, a store that is not there) before 403 on a store's state, and
    422 or 409 before it on a return, an invoice and a correction — the
    lookup needs the request read first;
  - an unreadable journal for a screen this person may not open now holds
    every screen, as an unreadable return's did after #257; so does a
    kept «Каса» command in a store that does not trade, while it trades
    no more;
  - someone who lost only the right to read sales still has an empty
    shelf's reading refused, as a sale's after #257.
- **Found after the merge (owner pack's review, 2026-12-02), fixed:** a
  manager made a seller, whose kept empty shelf is refused for the right
  to mark a shortage during a sale — a manager's own — was told
  «Зверніться до менеджера», not «до власника»: `OWNERS_TO_GIVE`
  (`frontend/src/cash/errors.ts`) lacked it. Added; a journey in the
  table (`outage.spec.ts`, «empty shelf of a manager made a seller»,
  three answers) failed before it and passes now. 1371 journeys.

## Not covered here

- **On a real phone:** a right taken away while any of these waits.
- **A catalogue match's decision** still holds that phone until the right
  is back (above; risk register).
- **«Моделі»'s and «Магазини»'s own words for the right** — a merge
  refused for another store's right, a state while the screen is open —
  are built but walked by no journey: the journeys stand where the screen
  is shut.
