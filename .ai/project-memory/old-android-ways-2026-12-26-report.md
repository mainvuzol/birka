# An old Android web view, and «Постачальникам»'s ways — 2026-12-26

The user's pick after #333, of three offered: "Both in one batch — Walk an
old Android web view, fix findings, and move the ways". The download was
asked for by name and size and allowed ("Download it"). No migration, right
or rule of the shops changes.

## The engine

Google's Android 12L image for the emulator (`arm64-v8a-32_r02.zip`,
643 MB, its checksum as Google's list gives it), in a device of its own
under the runtime folder. Its web view is **95.0.4638.74**; the app is built
for 93 and later. It is the first engine older than 105 the app has been
run on: #333 went by the engines' documented behaviour.

Asked in the page, it knows neither `:has()`, `dvh`, `color-mix()`, an
unprefixed `mask`, `text-wrap`, `inert`, `structuredClone`,
`Array.findLast`, `AbortSignal.timeout` nor `Array.toSorted`. The app's own
code uses the last but one behind a check, and none of the others
([measured](../../output/verification/2026-12-26-old-android-ways/measured.txt)).

## The walk

| Who | Where | Screens |
|---|---|---|
| The owner, light | 412 px | 36 |
| The owner, dark | 412 px | 36 |
| The owner, light | 360 px | 36 |
| A seller with one store | 412 px | 6 |
| The screens whose rules #333 rewrote, the supplier's sheet | 412 px | 8 |
| The two supplier pages | 412 px light, 360 px dark | 6 |

128 screens. On every one: nothing past the screen's edge, nothing wider
than the screen, no text cut by a fault, the display face drawn, the theme
Telegram named — and **no script error, console error or warning**, each of
which the walk now writes down (the catch was tried first with an error made
on purpose). A cash sale, a sale in parts and a new order were recorded
through that engine in both themes.

What #333 fixed without seeing it holds there: the four layouts set by a
class, the supplier's sheet at its full height, and a first open on a slow
line — dark in a dark Telegram on a light phone, «Завантажуємо застосунок…»
said, about six seconds in.

The stand's own measuring script used `:has()` and was refused by that
engine at the first screen; it is rewritten.

## Found and fixed

| What | Before | Now |
|---|---|---|
| An engine without `inert` — an Android web view before 102, iOS 15.4, both served | A sheet set the attribute and the engine did nothing by it. With the basket open, one Tab from «Ціна, грн» put the cursor on the menu behind, and the next seven went through the page under the sheet. The «next field» key over a phone's keyboard goes the same way | The sheet on top takes such a cursor back, and the screen behind is hidden from a reader by `aria-hidden`. Eight Tabs on that web view: the cursor goes round inside the sheet. An engine that knows `inert` is left to it |

A finger was already kept off: the scrim covers the screen, and the tap rule
goes by the attribute, not by the engine.

## The ways of «Постачальникам»

The design check's P2-2
([ТЗ](redesign/2026-12-26-redesign-tz-audit-since-1128.md)), the place
picked by the user ("above the list").

| Page | Before | Now |
|---|---|---|
| «Постачальникам» | «Позичене й під реалізацію ›» and «Список постачальників ›» under the returns; since 2026-12-25 not drawn while the returns were read — gone at every change of the supplier, and for up to 20 s with a silent server | One block between the supplier's field and the returns: there at once, and never moved |
| «Накладні» | «Накладні магазинів, що не працюють ›» under the invoices, hidden the same way | **As before** |

**«Накладні» was built the same way first, and taken back.** Over the total,
the row took the third invoice off a 390×844 screen: its bottom came to 814
px where the menu starts at 779. «The total and three tags fit over the
menu on a 390×844 phone» is a decision of stage 2, and the filter's name was
hidden then to make it so. The journey that keeps it failed, as it should.
The pick named both pages without that cost known, so the row is back under
the invoices and the choice is the user's:

- as it is — hidden while the invoices are read, never jumping;
- over the total — always there, and two invoices on the first screen where
  three were decided;
- under the invoices but kept while another supplier's are read — there
  after the first read, and moving as the list comes (a finger is kept safe
  by the tap rule).

**What the place costs on «Постачальникам»,** seen on the phone and left for
the user to judge:

- The supplier's field and the block under it look alike: framed rows with
  a chevron at the right. One narrows the list, the others leave the page.
  The field's chevron is 20 and its words regular; the rows' are 16 and
  their words bold.
- The returns start two rows lower.

## Checks

- **On the web view of 95:** the 128 screens above; the cursor behind a
  sheet before and after the fix; the two supplier pages once more with the
  final build, 412 px light and 360 px dark.
- **Journeys of what was touched, on a fresh seed, mobile Chromium: 221
  passed, none failed** — `steady` alone 26, then `till-tray`, `suppliers`,
  `suppliers-pages`, `supplier-invoices`, `borrowed`, `money`,
  `outside-text`, `csp`, `start`, `till-shortage`, `order-shipping` and
  `design-system` together 195.
- **The run before it, all thirteen files in one go, had three failures.**
  Two were this work's: the journey that keeps «the total and three tags»
  (the reason «Накладні» was taken back), and the new journey's own way of
  finding the supplier's field, which took a supplier named «Постачальник
  …» for it. The third, «Шукати там» under a return's search
  (`steady.spec.ts`), fails once another file has sold «Лоран» that day in
  the same store: the database's state, not this change — alone on a fresh
  seed it passes.
- **New journeys: three.** The returns' ways over them (`steady.spec.ts`,
  in place of the one that waited for them); a sheet on an engine that knows
  `inert` and on one that does not (`till-tray.spec.ts`). The engine in the
  journeys knows it, so for the second the property is taken off the
  prototype and the cursor's arrival behind is sent by hand; the real thing
  was seen on the web view of 95.
- **Mutants: five, each caught.** The ways hidden while the returns are
  read; the ways under the returns again; the cursor not taken back; no
  `aria-hidden`; the fallback on for every engine.
- `tsc --noEmit`, `eslint --max-warnings 0`, `vite build`: clean. Prettier
  clean on the files it owned before (`Sheet.tsx`, `Suppliers.tsx`,
  `borrowed.spec.ts`); `steady.spec.ts`, `till-tray.spec.ts` and
  `styles.css` were not its own before and are left so.
- **Server tests that read the repository's files,** the new files in a
  temporary index: 248 passed, the secret scan's 47 among them.
- Not run locally: the whole set of journeys, Safari's engine, the rest of
  the server's tests (no server code changed).

## Not done

- **iOS 15.4 itself.** The fallback for `inert` is the same code there, but
  no iPhone of that age was run: its image goes into the system's Xcode
  folders, which the work Mac's rule forbids.
- **A web view of 93 or 94,** the build's floor itself. 95 is what
  Android 12L's image carries; the image of the Android before it was not
  tried.
- **The seller's own sale on that engine.** The seller's till had nothing in
  stock on this seed; the owner's sales went through the same till.
- **A real phone in Telegram,** and a shop's phone of that age: an
  emulator's image is neither.
- **The whole run of journeys.** Only those of what was touched ran locally;
  CI runs all.
