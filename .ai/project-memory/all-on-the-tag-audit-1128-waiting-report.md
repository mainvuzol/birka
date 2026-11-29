# Audit 2026-11-28, batch «Видно, що чекаємо» — 2026-11-29

Baseline: `064901d6` (main after #255).

Points: frame P2-1, frame P2-2, orders-cash P2-1 and sale P2-1 of audit
2026-11-28, and two leftovers: «Внесок»'s refusal brought over the dock
after the debt is read again (the twin «Над доком» left), and the same
waybill's other order holding its card's line (the twin #255 left). The
user's pick: «Start, with leftovers».

Only the phone: no right, no journal, no server change, no migration. What
is read and sent, and when, are as before.

Status: built, reviewed; 37 of 40 mutants caught — one equivalent, two
run again once reachable and caught then — and both leftovers' mutants.
Not committed.
- Journeys: 1323 (22 new, 11 tests changed).
- Branch: `feat/audit-1128-waiting`.
- Decision: business-rules.md, "Chosen in chat — 2026-11-29 (audit
  2026-11-28, batch «Видно, що чекаємо» …)".

## What exists now

- **Where motion is reduced, a press asking the server says «Чекаємо на
  сервер» by its still ring (frame P2-1).** In the words' place, seen; the
  button keeps its own words as its name, unseen; as wide and as tall as
  before, on one line. Every press that reads: a plate's «Спробувати ще
  раз», «Показати ще», the door's two «Спробувати ще раз», the orders' and
  «Брак»'s tag verbs, «Взяти на перевірку» / «Перевірити ще раз», and the
  cash tag's hint while the drawer is read again. Without reduced motion
  nothing changes, and the waiting words are not drawn at all.
- **Six plates over what was read keep their «Спробувати ще раз» pressed
  while it is read again (orders-cash P2-1):** the order's card, the drawer
  and «Операції дня», «Ваші операції» and an operation's card, «Нове
  замовлення»'s warehouses. A second press reads nothing.
- **«Стерти дані покупця» waits where it was pressed (sale P2-1).** Inside
  Telegram: «Дії з боргом» turns its ring in ink (the customer card's ⋯
  held), «Ще надсилаємо…» in the page where the answer will stand — from
  3 s, at once where motion is reduced. Outside: «Так, стерти дані
  покупця» pressed, its ring, «Ще надсилаємо…» from 3 s over the buttons,
  as «Списати борг».
- **A press refused for what was typed is an error in the hand everywhere
  (frame P2-2):** the till's terms of paying in parts, the shortage sheet's
  count, «Клієнт забрав»'s terms, «Нова накладна»'s supplier, sum and what
  was paid at once, «Зарахувати повернення»'s return and sum — once a
  press; typing nothing. «Внесок» on S21 has no such press: more than is
  owed darkens its ways as it is typed, so nothing is felt (the TZ's row
  assumed a press off the till; there is none — S21 is the till's).
- **«Внесок»'s refusal is brought over the dock once more after the debt is
  read again** — what is owed may take more lines over it (leftover).
- **The same waybill's other order holds its card's line** with its row's
  day and number while it is read, never «00.00 · № 00000000» (leftover).

## How it was built and proven

Source:
- `frontend/src/shared/Eyelet.tsx` — `useStill()` (matchMedia through
  `useSyncExternalStore`), `AskingWords`, `Asking` (ring + words).
- `frontend/src/styles.css` — `.asking-words` visually hidden under reduced
  motion; `.sending-line-inline`; `.debt-more.pressed:disabled` in ink.
- `frontend/src/shared/Sending.tsx` — `inline`: its status from the press,
  empty and taking no room (`:empty`, no margin); its words late, or at
  once where motion is reduced.
- `frontend/src/shared/Unread.tsx`, `ListMore.tsx`, `App.tsx`,
  `orders/Orders.tsx`, `damaged/Damaged.tsx`, `cash/Cash.tsx` — `Asking` /
  `AskingWords`.
- `App.tsx`, `cash/Cash.tsx`, `cash/Fix.tsx`, `orders/NewOrder.tsx` —
  `held={….isFetching}`.
- `credits/Debt.tsx`, `credits/Customer.tsx` — the erasure's wait, ended
  with its answer (a 409's read of the debt after it is the page's); the
  refusal's second `told` after the debt's read.
- `sales/Sale.tsx`, `orders/Collect.tsx`, `suppliers/Invoices.tsx`
  (`refuse`), `suppliers/InvoiceActions.tsx` — `buzz("error")`;
  `shared/telegram.ts` — the doc's examples.
- `orders/Order.tsx`, `App.tsx` — `openOther(row)`, `openedOther`,
  `CardLinePlace` takes a `SameWaybill`.

Journeys (`frontend/e2e/fixtures.ts`: `expectAsking` — without reduced
motion, the name is the words and «Чекаємо на сервер» is not shown; with
it, the waiting words seen, the name kept, the words' box ≤ 1 px, one line,
height and (where asked) the strip's width within 1 px, the ring dashed and
still; `heldReread` — a read held while the app comes back):
- frame P2-1: `session.spec.ts:255`, `first-sign-in.spec.ts:167`,
  `outage.spec.ts:748` (the door), `orders-list.spec.ts:901` (a verb),
  `:1358`, `:1712` («Показати ще»), `design-system.spec.ts:1663`,
  `cash-close.spec.ts:520` (the tag's hint), `damaged.spec.ts:520`, `:567`
  (the sheet's own «Взяти на перевірку», a unit sent back to «Чекають»
  while its sheet stood) — new.
- orders-cash P2-1: `cash-close.spec.ts:636` (new, both themes),
  `cash-correct.spec.ts:804`, `cash-move-fix.spec.ts:1308`,
  `orders-new.spec.ts:1409` (new), `orders-card.spec.ts:2776`, `:2840`.
- sale P2-1: `credits-debt.spec.ts:1979` (both themes; the empty status
  from the press, 0 high, no margin), `:2042`, `:2068`, `:2111` (both
  themes), `:2178`, `:2198` (a 409, the debt's read held: no waiting words,
  no ring) — new.
- frame P2-2: `credits.spec.ts:600`, `till-shortage.spec.ts:348`,
  `orders-card.spec.ts:2451`, `supplier-invoices.spec.ts:2480` — new;
  `supplier-invoices.spec.ts:1506` (the set-off's sum), changed;
  `credits-debt.spec.ts:1860` (S21: typed, nothing; the ways dark), new.
- Leftovers: `credits-debt.spec.ts:3485` (360 × 640: the debt read again
  400 ms late with a return and a write-off — «Сплачено …» grows, the
  refusal over the dock), `orders-card.spec.ts:3767` (an order of
  «ffffffff…» opened from the same waybill's row, its read held: the line
  says its day and «№ ffffffff», the same words as the card's).

Touched specs on a fresh seed (18 files, with stocktake, borrowed and
suppliers first for the shared stand): 600 of 601. The one: «inside a
Telegram that has its own popup, «Стерти дані покупця» asks there …» found
two statuses — the paper's banner and the wait's own, empty from the press
since the review — for its bare `getByRole("status")`; narrowed to the
result's words, it passes.

Mutants (each alone, its journeys run, the file restored; a scratchpad
runner):
- Caught (32 of the first sweep): the waiting words never drawn; the
  words' hiding gone; each `Asking` turned off — the door's two, «Показати
  ще», the orders' verb, «Брак»'s verb and «Перевірити ще раз», the cash
  tag's hint; each of the six `held` removed, the drawer's always on, the
  warehouses' by `isPending`; the erasure's ⋯ class, its ink, the sheet's
  `pressed`, each of the three `SendingLine`s, the inline line late only or
  at once; each `buzz("error")` removed (the till's terms, the shortage,
  «Клієнт забрав», `refuse`, the set-off's sum), one twice, one on typing.
- After the review (5 of 5 caught): the ⋯'s ring; the wait outlasting a
  409; the inline status mounted late; its empty margin; the sheet's
  «Взяти на перевірку» (survived the first sweep — no journey reached it;
  `damaged.spec.ts:567` added).
- Equivalent: the waiting words drawn without reduced motion — hidden by
  the styles and from readers alike; only `textContent` differs.
- Not applied in the first sweep (its pattern missed the line): the ⋯'s
  ring — run again after the review, caught.
- Leftovers, run by hand: the second `told` removed (the refusal 30.9 px
  under the dock); `setOpenedOther` removed («00.00 · № 00000000»).

Review (an independent agent, the diff alone): no significant bug.
- Fixed: a 409 kept the erasure waiting through the debt's read —
  «Ще надсилаємо…» could come over the refusal, and the sheet's path turned
  the ⋯; the inline status mounted with its words (a reader may skip it);
  `useStill` subscribed anew each render; the `buzz` doc named «a sum more
  than owed».
- Left: `openedOther` is never cleared (read only for its own id, as
  `opening`); `feels(…, [])` holds at its first poll (`buzz` is
  synchronous); `heldReread` counts every matching read (one live today).

## Readings left

- The till's way that waits for a price (`toTheLine`) is not pressed into a
  refusal and buzzes nothing — not touched, no journey of its own.
- «Оберіть повернення.» on the set-off is reached only when the return
  chosen was cancelled meanwhile; its `buzz` is the same line as the sum's
  and has no journey of its own.
- The notes' words «Ці рядки вже додано…» (7 lines at 360; a two-sentence
  version is 4) still wait for the user's choice.
