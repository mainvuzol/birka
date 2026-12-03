# The managers' stock guide brought up to the screens — 2026-12-03

Baseline: `740a96c8` (#262); `frontend/` and `backend/` read there.
Status: rewritten, reviewed and checked: every quote is on a screen, every
link resolves, and the Ukrainian page's 57 command lines still match the
English runbooks. No screen was opened; the words and ways are read from
the code and its journeys.
Branch: `docs/managers-guide-screens-1203`. Owner of the guide's rules:
business-rules.md, "instructions in Ukrainian for the launch" (2026-10-11).

## Why

The install and restore rehearsal of 2026-12-03
(`docs/install-restore-rehearsal-1203`; its report,
`install-restore-rehearsal-2026-12-03-report.md`, is not on `main` yet) ran
`check_guides.py` again: 21 of the [managers' guide](managers-stock-uk.md)'s
94 quotes of the screens, 20 different words, were on no screen any more.
The screens were redesigned after 2026-10-11 («Усе на бірці», stages 1 and
2, and the audits since); the guide was not.

## What changed in the guide

Each step read again from its screen and its journeys. No rule changed:
every owner decision the guide carried, with its date, is kept. Added:
the owner's 2026-10-07 rule for a paper sale an order's reserve holds up,
which the guide had not carried, and the reason for goods found with no
known origin, chosen in chat (below).

**Where things are** — a new short part at the top. «Прийшов товар»,
«Брак» and «Інвентаризація» are under «Ще», group «Товар»; «Початкові
залишки» in «Товар і каталог»; a model's stock and price on its card,
opened by its name on «Продаж»'s search, «Модель або колір» (`App.tsx`
sections and «Ще»'s groups; `inventory/Model.tsx`; `model.spec.ts`).
«Залишки» is listed only for whoever reads stock without the till
(`stockListed`), so not, by default, for managers or the owner, who hold
`sale:create`; the guide leaves it out. The search lists only what the
store's warehouses hold (`stock_for_sale`, `quantity > 0`): a size at 0,
and a model with none, are not found there, which the guide now says.

**The 20 words no screen showed:**

| 2026-10-11 | Now | Where |
|---|---|---|
| «Закупівельна ціна за од., грн» | «Закупівельна ціна за шт., грн (необов’язково)», in the sheet «Як надійшов» | `Receive.tsx` |
| «Домовлена ціна за од., грн» | «Домовлена ціна за шт., грн» | `Receive.tsx` |
| «Додати до поставки» | «Додати ще модель», the counted sizes into «У поставці» | `Receive.tsx` |
| «Прийняти на склад» | «Записати прихід · N шт.» | `Receive.tsx` |
| «Товар прийнято» | «Прийшло N шт. · склад «…» · …» | `Receive.tsx` |
| «Ціна продажу: …» | «Ціна продажу …», on the model's card and in receiving | `Model.tsx`, `SuggestedPrice.tsx` |
| «Спільну — для всіх магазинів» | «Для всіх магазинів» · «Лише «…»» | `SuggestedPrice.tsx` |
| «Зберегти ціну» | «Зберегти · …» | `SuggestedPrice.tsx` |
| «Прибрати ціну магазину» | «Прибрати ціну «…»», the store named; and «Прибрати спільну ціну» | `SuggestedPrice.tsx` |
| «Фактично на складі, од.» (twice) | «Фактично, шт.» | `Correction.tsx`, `Stocktake.tsx` |
| «Додати до обліку» · «Списати з обліку» | «Додати» · «Списати», then «Скільки, шт.» | `Correction.tsx` |
| «Записати коригування» | «Записати · −2 шт.» | `Correction.tsx` |
| «Інвентаризація триває: …» | «Триває з …» on the open one's tag | `Stocktake.tsx` |
| «Продовжити інвентаризацію» | «Продовжити» | `Stocktake.tsx` |
| «Ще не пораховані» | «Не пораховані N» | `Stocktake.tsx` |
| «В обліку: …» | «в обліку N» under each size | `Stocktake.tsx` |
| «Записати кількість» | «Записати · N шт.» | `Stocktake.tsx` |
| «На перевірці:» | «Оглядає … з …»; «На перевірці» is now a segment | `Damaged.tsx` |
| «Повернути в продаж на склад вашого магазину» | «Його продали з власного складу іншого магазину. Оберіть склад вашого магазину.» and the store's warehouses as chips | `Damaged.tsx` |

**Words the check passed but the flow no longer has** — a quote passes if
any source file holds it, a comment or an `aria-label` included:
- «Приймання» → «Прийшов товар»;
- «Залишки» → the model's card, from «Продаж»'s search (see above);
- «Каталог» → a model added from the empty search, «Додати нову модель
  «…»» and the sheet «Нова модель» (`CatalogPicker.tsx`, `receive.spec.ts`);
- «Повернення», «Борги», «Каса» beside «Продаж» under «Ще» → dropped: the
  menu's tabs changed and they are not the guide's subject;
- «Знайти» → the catalogue is searched as it is typed, from two letters;
- «Змінити ціну продажу» → «Змінити ціну» (the old words are the price
  form's `aria-label` now);
- «Інвентаризація складу» → «Ще» → «Інвентаризація», or ⋯ on a model's
  card (the old words are an `aria-label`);
- «Почати інвентаризацію складу» → «Почати інвентаризацію», then «Почати»
  in the sheet «Почати інвентаризацію складу «…»?» — the order was the
  other way round;
- «Завершити інвентаризацію» → «Завершити», then «Так, завершити»;
- «Попередні інвентаризації» → «Попередні» (the old words an
  `aria-label`);
- «Брак» "listed but not selectable" at receiving → not listed at all;
  one warehouse alone is taken by itself, «Склад «…»».

**Added, as the screens do it:**
- the counted sizes' steppers; a price typed per model, empty again for
  the next, while the way, the supplier and the note stay
  (`chooseModel`); one supplier a delivery (the command carries one
  `supplier_id`), so borrowed or consigned goods of another are a delivery
  of their own;
- the search fields by what they show, their placeholders: «Модель або
  колір» on the till, «Назва моделі або колір» in the catalogue — their
  labels, «Знайти модель» and «Пошук у каталозі», are read aloud only
  (`SearchField.tsx`);
- a price set in receiving for a model with no stock, which no card
  shows; «Зараз: …» as the price of the scope chosen, not always the one
  in force; «Прибрати спільну ціну», after which a store without its own
  shows «не задана»;
- the correction's cells by size and warehouse, «Додати примітку», and
  the line «В обліку …»; a size at 0, not on the card, corrected through
  «Знайшли товар, якого немає в списку» on «Інвентаризація» — the only
  screen that writes a correction for it — also for the paper sale the
  app refuses for stock gone;
- a stocktake's sheet going on to the model's next size; «Вирішити» for
  a unit already under inspection or confirmed; «Брак»'s three segments;
- the paper sale refused for units an order holds («Частина цих одиниць у
  резерві замовлення…»): the order cancelled or changed, not the balance,
  then the sale typed — the owner's decision of 2026-10-07, which the
  guide had not carried.

## Chosen in chat

- **Goods found with no known origin: the reason «Перерахунок».** The
  owner's rule of 2026-10-11 calls them a surplus of a count. Found outside
  a stocktake they are a correction, and its sheet offers «Перерахунок»,
  «Помилка обліку» and «Інше» for a size held at 0; the 2026-10-11 guide
  named none. Asked in chat on 2026-12-03, the user chose «Перерахунок»;
  the guide names it, and business-rules.md records it ("Chosen in chat —
  2026-12-03").

Nothing is left open.

## Checks

In [`output/verification/2026-12-03-managers-guide-screens/`](../../output/verification/2026-12-03-managers-guide-screens/):
- `check.txt` — `check_guides.py` of 2026-10-11, unchanged: 57 command
  lines, 128 quoted words, OK.
- `quotes.py` and `quotes.txt` — stricter: each quote, a quote holding
  another read up to its inner one, found on a line of a screen's code,
  not a comment; each with its file and line; 0 on no line. A quote held
  only as a component's label is marked and was looked at by hand: three,
  all drawn (two segments' names and the keypad's «Нова ціна, грн»). The
  marker would have caught «Знайти модель», a search field's label, which
  is read aloud only; the 2026-10-11 check cannot.
- `mutants.py` and `mutants.txt` — seven of the old words put back one at
  a time, and the link broken: 8 of 8 caught.

The 2026-10-11 `mutants.py` is left as it was: two of its mutants change
words the guide no longer has and now report «NOT APPLIED».

## Review

An independent review read the draft against the code, the journeys and
the default roles. Every other quote, step order and right held; none of
the owner's rules the guide kept is contradicted by the code. It found,
all addressed above:
- **Wrong:** the two search fields named by their labels, which are read
  aloud and never drawn.
- **Missing:** a size at 0 is on no card, so «Виправити залишок» cannot
  fix it, nor the paper sale refused for it; one supplier a delivery, and
  what stays for the next model; what a manager does when a paper sale is
  refused for an order's reserve (it called this an owner's decision to
  make; business-rules.md has it, 2026-10-07).
- **Misleading:** «Зараз: …» as the price in force; the sheet's price
  field before the supplier; «Залишки», which these readers do not have.
- **Style:** «Прибрати спільну ціну» said nothing; «Нова модель» is a
  window; step 4 split.

Its citation for the size at 0 was the opening-list guard, not the
search; the search's own filter, checked here, is the same.

## Not checked

- **No screen was opened,** on a phone or in a browser; the words are read
  from the code, and the ways from the code and the Playwright journeys.
- **Inside Telegram** the record buttons are Telegram's MainButton with the
  same words; outside it, the screen's own button. The guide names the
  words only.
- **A role recomposed by the owner** may see other rows; the guide
  describes the default manager and owner.
- **CI was not run locally:** the change is pages and their checks only,
  no code; GitHub's checks run on the pull request.

## Elsewhere, not changed here

- known-risks.md, "a stocktake of a whole warehouse", still quotes «Ще не
  пораховані» and says the list is "in the order «Залишки» shows".
- release-checklist.md row 15 says «Приймання» for what is now «Прийшов
  товар».
