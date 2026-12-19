# An archived store's money on phones: archived on the owner's, its invoice paid on the main store's manager's — rehearsed 2026-12-12

Baseline: `8f92bf3` (main, PR #279).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
night of 2026-12-12. All 4 checks of the second run held. The first run's
case K failed on the script's own read: it read the list of invoices while
it still said «Завантажуємо накладні…»; the card, the payment and the
server's record held in it too. The app's code is main's, unchanged.
One sentence of owner pack № 103 was corrected.

Evidence: [the run](../../output/verification/2026-12-12-archived-store-pages/rehearsal.md)
and [the first run](../../output/verification/2026-12-12-archived-store-pages/first-run.md),
with the script beside them. Branch: `docs/rehearsals-pairs-1212`.

## Why this was next

The runs of 2026-12-10 and 2026-12-11
([report](archive-mid-work-rehearsal-2026-12-10-report.md),
[report](archived-store-money-rehearsal-2026-12-11-report.md)) archived the
second store with money still in it and read it through the API. Both
listed the pages as not seen on phones: «Позичене», «Накладні» and
«Магазини». The user chose this pair on 2026-12-12 with three more.

## How

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The goods
through the API, as the phones send them; the pair on pages of the app in
a headless Chromium, a Pixel 7's screen in Kyiv's time, opened without a
Telegram version: the owner's phone and Лариса's, a manager of `MAIN`.

Before the cases, as on 2026-12-11: Ліна, a manager of `SECOND` (Магазин у
ТЦ), takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each,
and one Марсель 50 «Під реалізацію» from «Ательє на Подолі», 1 800, into
`SECOND`'s own warehouse. Тетяна sells all three. Ліна marks the two
borrowed sold, an invoice of 4 000; nobody marks the consigned one.

What the code says: a store that does not trade keeps on its screens only
the rights that read (`asShown`). «Позичене й під реалізацію» needs
`supplier:return` and «Накладні» `supplier:debt`, so neither is offered
there; the server refuses their writes anyway (`STORE_NOT_TRADING`).

## What held

| Part | What was done | What held |
|---|---|---|
| L, the archive | The owner, on her phone: «Ще» › «Магазини», `SECOND`'s card, «Закрити в архів», a reason, «Так, закрити в архів «Магазин у ТЦ»». Then the door, `SECOND`'s «Гроші» and «Ще». | The sheet asks for an empty store — its own warehouses and «Брак» empty, no open orders — and says its customers' debts are taken by any store that trades. Her card: «Магазин у ТЦ»: в архіві., its history «Працює → В архіві». The server: `ARCHIVED`. The door: «Закрито, в архіві з 12.12.2026». Inside, «Лише перегляд…»; «Гроші» reads «Ви винні постачальникам» · «Магазин у ТЦ» в архіві: 4 000,00 грн · 1 накладна, a line, not a way; «Ще» has «Покупці», «Брак», «Залишки», «Магазини», «Резервні копії», and neither «Позичене й під реалізацію» nor «Накладні». |
| K, paid through `MAIN` | Лариса, on her phone: «Гроші» › «Накладні магазину «Магазин на Ринку»» › «Накладні магазинів, що не працюють», the invoice's tag, «Сплатити», 1 500 on the keypad, «Сплатити» on the payment's dock. | The list names it: «Сусідня крамниця», 4 000,00 грн, магазин «Магазин у ТЦ». Its card: «Накладна магазину «Магазин у ТЦ» (закрито). Сплачуєте ви, борг — за «Магазин у ТЦ».» The result: «Оплату записано», «Залишок 2 500,00 грн.» The server: `OPEN`, 2 500 owed, one payment of 1 500 made at «Магазин на Ринку» by Лариса. |

Neither page logged a console error.

## Findings

One in the documents, none in the app:
- **Owner pack № 103 said «В архіві «Позичене» видно».** It is so for the
  server: the 2026-12-10 and 2026-12-11 runs read the archived store's
  «Позичене» through the API. On a phone it is not offered: an archived
  store's «Ще» has no «Позичене й під реалізацію». So after the archive,
  the jacket under consignment sold and not marked sold is seen on no
  phone, and the archive's sheet does not name it either. № 103 now says
  so; its question and its options are unchanged.

What else the run shows:
- **The archive's sheet names customers' debts but not suppliers':** an
  open invoice of 4 000 did not keep the store and was not mentioned. Once
  archived, the debt is read on the store's «Гроші», and paid from the
  main store's «Накладні магазинів, що не працюють», where the plate says
  whose debt it is. Recorded for the owner's reading with № 103; not asked
  as a question of its own.
- **Paid on a phone through the main store**, an archived store's
  invoice is recorded as the API run of 2026-12-11 recorded it: paid at
  the main store, by its manager, the rest still owed.

## Not rehearsed

- **The owner's write-off and a payment cancelled on a phone:** run
  through the API the same night
  ([report](archived-store-cancel-write-off-rehearsal-2026-12-12-report.md)).
  The write-off on the owner's phone on 2026-12-19
  ([report](archived-store-phones-rehearsal-2026-12-19-report.md)); the payment's «Скасувати» offered there, not pressed.
- **«Постачальники»** of the main store: not opened; the invoices were
  reached from «Гроші». Opened on 2026-12-19 ([report](archived-store-phones-rehearsal-2026-12-19-report.md)):
  returns to suppliers only, no invoice of the archived store.
- **A blocked store** (`BLOCKED`, not archived): its plate says
  «заблоковано»; not run. Rehearsed on 2026-12-12
  ([report](blocked-store-rehearsal-2026-12-12-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
