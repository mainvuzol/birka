# Buttons that stay put — 2026-12-23

Two points the user picked: a tap that does nothing, or the wrong thing,
because the page moves as it loads; and the leftovers of #330 — how the
owner's sums are heard, and outdated numbers on two pages. No server code,
migration, right or rule of the shops changes.

## How often a button moves

Every answer of the server was made late by 0.15 to 0.6 s and 755 journeys were
run in Chrome's engine, a script watching each button, link and field on the
screen: where it stood before an answer came, and where after. In 338 journeys an
answer moved one by more than half its height, enough for a tap to miss it; the
most often ([tables](../../output/verification/2026-12-23-steady-buttons/README.md))
«Прибув на пошту» in «Замовлення», «Як надійшов» in «Прийшов товар»,
«Вношу продаж з паперу» on the till, «Куди» in a new order, the links in
«Накладні».

What such a tap does was tried in both engines. With Chrome's own touch, as on
Android, the tap goes **to the button that came under the finger**: another size
goes into the basket, another warehouse is chosen. Under a mouse it is lost, in
Chrome's engine and in Safari's, which takes no touch from a script.

## A tap presses what the finger came down on

One rule for the whole app (`frontend/src/shared/press.ts`). The button under
the finger is remembered as it comes down. If the page has moved it away by
the time the finger is up, that button is pressed, once, and no other. If it
is gone or shut by then, nothing is pressed. A finger that slid off or was
held down long presses nothing on a page that moved; on a page that stands
nothing changes, and scrolling and keys are the phone's as before.

## Places that no longer move

The rule is the net; where it could be done simply, the page stands still.

| Screen | Before | Now |
|---|---|---|
| The till, while the warehouses are read | «Вношу продаж з паперу» went down by 6 px, and by more when a warehouse waits for its first count: its words came over the search | It stands. Those words are under the switch |
| «Новий список», while the warehouses are read, and while it is read whether a list waits there | The switch, the field and «Ще про список» went down by 22 to 52 px, then down by 31 and back | They stand |
| «Прийшов товар», the selling price | Every size and its «+» went up by 34 px | They stand |
| «Прийшов товар», the sizes | «Як надійшов» was pushed down by them | It comes with them |
| «Нове замовлення», the goods | «Куди» was pushed down, by 286 px for five models | It comes with them |
| «Інвентаризація», before and during a count | «Знайшли товар, якого немає в списку» moved both ways | It comes once what is over it is read |
| «Повернути постачальнику» | «Примітка» was pushed down | It comes with the goods |
| Choosing a supplier | «Новий постачальник» was pushed off the screen | It comes with the suppliers |

Found on the way: in «Новий список» warehouses that could not be read left
the form with none, and nothing said why. The usual words and «Спробувати ще
раз» stand there now.

**Left to the rule**, because their place depends on what is found or on what
the shop has: what stands under a search's results or a warning; a shop's
warehouses where they take more than one row; «Позичене й під
реалізацію» and «Список постачальників» under the returns, which are ways out
and are not held back for a list; «Гроші», whose places shrink where nobody owes
or no till was ever counted; the sizes of «Нова модель»; «Історія доставки» on
an order; a warning that a list already waits at the warehouse.

## The owner's sums, heard

On «Сьогодні» and «Гроші» the kopecks and «грн» of a big sum were drawn in
boxes of their own, and by the rule that browsers follow for names such a sum
is «2 000 ,00 грн», a space inside it. They are drawn as #330 drew the other
four now: never broken, no box. Chrome gives a reader the sum in three pieces
either way, so whether TalkBack or VoiceOver ever said that space is not known;
nobody has listened.

## Numbers

The milestone page (`3742586`, #330; 1 433 journeys, and in Safari's engine
every night; the owner's pack to № 116), row 3 of the release checklist and the
README.

## Checks

- **Fifteen new journeys** (`steady.spec.ts`), 1 433 in all: four press with a
  finger while the page is moved, eleven hold an answer back and compare where
  each control stands. On main's app 14 of them fail; the fifteenth is a page
  that stands, where nothing is to change. They also run in CI's iPhone part.
- **The same survey again,** on the eight files of the changed screens: controls
  moved 247 times where they had moved 339. «Примітка» in a return to a supplier
  and «Новий постачальник» went from 15 and 7 journeys to none, «Куди» from 14
  to 2. The rest is what the list above leaves to the rule, and the test shop's
  twenty warehouses.
- **Every journey of the changed screens,** 765 in each engine, before the last
  three edits: Safari's engine 764, Chrome's 761. The five that failed are four
  journeys. Two are old races, which main's own app fails too (3 and 9 times of
  30): one lost the server while an answer was still on its way, the other gave
  the answer back before the app was closed. Both wait properly now, 90 of 90.
  The other two are not the app's: a sale that counts on stock a journey beside
  it can sell passes when run one at a time, and a journey of deliveries did
  not fail again in 20 runs.
- **The final code,** in each engine: `steady`, `stocktake`, `goods-places`,
  `returns-sale-screen`, `till-sections`, `sale`, `receive`, `today` and `money`
  194 of 194; `suppliers`, `supplier-invoices`, `borrowed` and
  `suppliers-pages` 82 of 82.
- The journeys of the owner's sums now hear them: three fail on the old styles.
- Backend unit tests 2 197 passed; ESLint, TypeScript and the build clean.

## Not done

- Nobody has tapped this on a real phone, an iPhone's touch least of all.
- The whole set was not run here; CI does that.
