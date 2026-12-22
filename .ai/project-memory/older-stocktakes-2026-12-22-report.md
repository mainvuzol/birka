# Older stocktakes are read, and two sheets for the launch — 2026-12-22

Baseline: `ae19a2e` (main, PR #323).
Status: built and tested on a laptop. The two sheets are written, not sent
and not tried.

## Why this was next

«Інвентаризація» listed a warehouse's 20 newest stocktakes, and nothing in
the app opened an older one (found on 2026-12-19,
[report](longer-reads-five-years-rehearsal-2026-12-19-report.md)). The other
lists have «Показати ще». The launch itself waits for the owner's answers,
which stood among more than a hundred questions, and for three checks only a
real phone can give. The user picked all three on 2026-12-22.

## What changed

- **The server** (`GET /stocktakes`): a page at a time. `limit` 1 to 100, 20
  unless asked; `offset` to 100 000, as the other lists; `has_more`. The
  order is as it was, the open one first, then the latest, with the id last
  so that no two pages disagree. A phone that asks as before gets the same
  20.
- **The screen:** «Попередні» still shows three and «+ ще N». Unfolded, it
  now ends with «Показати ще» while there are older ones.
  - One begun by someone else between two pages shifts the rest down: each
    stocktake is still shown once.
  - A page that did not come leaves what was read, with «Спробувати ще раз»
    under it.
  - A right taken away meanwhile leaves nothing read before on the screen.
  - The cursor goes to the first row each page brings.
- **No rule changed,** no migration, no new words. Who sees the list is as
  before (`inventory:view`).

## The two sheets

- **[The launch letter](launch-letter-uk.md):** one page for the owner with
  only what stops the launch. № 95 and № 96 of the owner pack are its points
  1 and 3; the rest is what the checklist's rows 15–20 and 23–26 already
  wait for.
- **[The real-phone card](phone-test-card-uk.md):** rows 21, 24 and 26, step
  by step, with a place for each answer. It uses real sales and a real
  parser's file: everything on the working server is real (server guide,
  step 10).

Our readings in the card, for the owner to correct:
- the stopwatch starts at «Продаж» and stops at «Продаж записано», one
  thing, paid in cash;
- a warehouse has one list, so the second and third device add files to the
  first one's list. The file window is the same component
  (`FileChooser.tsx`), so the check is the same.

## Checked

- `test_warehouse_stocktake.py`: 19 passed, one of them new: 22 finished and
  one open read page by page, the bounds refused, another warehouse's left
  out.
- `e2e/stocktake.spec.ts`, `goods-places`, `today`: 72 passed, one of them
  new: 45 stocktakes, a page refused and asked again, one begun between two
  pages, the right taken away.
- 7 changes made on purpose in the server's code and 7 in the screen's: each
  failed the new tests, and the unchanged copies passed.
- The words both sheets quote were compared with the app's source by a
  script. Those it did not find are not the app's: «зараз так», «запускаємо»,
  the paper page's title, and the paper mark, whose name differs by person.

## Not done

- The sheets were not tried by anyone on a phone.
- Reading 100 000 stocktakes was not timed; a warehouse counted every day
  makes 1 825 in five years.
