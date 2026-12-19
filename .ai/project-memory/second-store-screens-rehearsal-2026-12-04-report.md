# The second store's screens, rehearsed on real pages — 2026-12-04

Baseline: `385188b4` (the three rehearsals, merged as PR #267).
Status: rehearsed end to end on a laptop, in Docker, on real pages of the
app for every step a person takes, the server installed from main with the
runbook as written. At the second store's own warehouse: its list approved,
a stocktake, a sale and its return, the drawer's first count, an order
collected and one come back; then a return, an order's step and a count
kept on phones while their people were taken out or made a seller; the
shared warehouse's list under a blocked store and a paused warehouse; and
the second store archived under a waiting list. Every command held, and so
did every check of the seventh run (33 of 33). Nothing in the app needed
fixing. One sentence of the runbook was not precise and is fixed; the
runbook now says what was seen.

Evidence: [the last run](../../output/verification/2026-12-04-second-store-screens/rehearsal.md),
the runs before it and the script beside it. Branch:
`docs/screens-goback-amd64-1204`.

## Why this was next

The user chose it on 2026-12-04, after PR #267, with going back the other
ways and the amd64 build. The deeper second-store rehearsal of 2026-12-04
([report](second-store-deeper-rehearsal-2026-12-04-report.md)) did the
child's warehouse's work through the API and tapped only the till on the
pages. Its "Not rehearsed" listed:
- the lists, the stocktake, the orders, the returns and the drawer on the
  screens;
- the list page of a blocked store, with its «Відхилити список»;
- a paused warehouse under a waiting list;
- a return, an order's step or a count kept on a phone while its person is
  taken out;
- a role changed rather than taken away;
- an archived store.

Transfers have no screen: the app moves goods between warehouses through
the API only (`POST /api/v1/transfers`), which the deeper rehearsal did.

## How

One script (`rehearse_second_store_screens.py`, beside the evidence). It
takes steps 1-4, the people's commands and the shop's helpers from the
second-store rehearsals' scripts, and the phones from the phone rehearsal:
pages of the app in a headless Chromium, a Pixel 7's screen in Kyiv's time,
each with its own storage. **The pages are opened without a Telegram
version**, as a browser opens the app: each screen's one action is then on
the page, where inside Telegram it is Telegram's MainButton, which a page
here has none of. The phones' driver gained that for this run
(`version: null`); the earlier rehearsals opened every page with one.

The laptop's stand-ins are those of 2026-12-03: a clone for `/srv/birka`,
builds from Docker's cache, Caddy alone on this Mac's loopback, the tests'
fake bot token. Two more:
- **a paused warehouse** is a database change (`stock_location.is_active`):
  nothing in the app or the API pauses one (`transfers/service.py` calls it
  the operator's);
- **a store emptied for its archive** by selling what was left through the
  API, and an order sent from it come back through the API.

**The people**, each on the owner's word with `scripts.people grant`:

| Who | Roles |
|---|---|
| The owner | the network's owner; `OWNER` in `SECOND` |
| Ліна | `MANAGER` in `SECOND` |
| Тетяна | `SELLER` in `SECOND` |
| Марко | `SELLER` in `SECOND` and in `MAIN` |
| Галина | `MANAGER` in every store |

**Seven runs**, each about two minutes. The first six stopped or failed on
the script's own mistakes, each fixed before the next:
1. the lists were started without a name, and the page's «Список …» had
   none to find;
2. the stocktake's count sheet stays open after a count and goes on to the
   model's next size; the script tapped the next size's cell behind it;
3. the order's «Причина повернення» was matched exactly, where its label
   holds its hint too («Без імен і телефонів покупців.»);
4. the same, once a wait for the form had been added: the form was
   enabled, and the label was the cause;
5. three: the owner went to finish a stocktake someone else had started
   without its «Продовжити»; the paused warehouse's list was counted on the
   pages before they had read their lists, so the check failed; and «Відхилити
   список» was tapped within the sheet's 0.7 s guard, so the run stopped;
6. it went to the end; the one check that failed was the paused list,
   counted too early again on one page;
7. every check held. Each list is now waited for, up to 8 s.

Removed afterwards: the containers, the volumes, the run's files and
secrets. The kept images were built at main, as they were.

## What held

| Part | What was done, on the pages | What held |
|---|---|---|
| The child's list | The owner, through `SECOND`: «Ще» › «Товар і каталог» › «Початкові залишки», «Зошит ТЦ, костюми» (4 pieces, filled through the API), «Відкрити», «Затвердити · 4 шт.» | Its sheet: «4 шт. стануть початковим залишком складу «Власний склад другого магазину». Скасувати це потім не можна.» «Так, затвердити»: «Затверджено: 4 шт. стали початковим залишком складу «Власний склад другого магазину».» Then 4 of each size delivered through the API. |
| A stocktake | Ліна: «Ще» › «Інвентаризація», the warehouse, «Почати інвентаризацію», «Почати»; 48 counted 6, 50 counted 4, 52 counted 6; «Завершити» | One sheet counts the model's sizes in turn: «Записано: Марсель чорний чорний · 48 — збігається з обліком (6) Далі: 50.», then «облік 5 → 4 (−1)», «облік 5 → 6 (+1)». The finishing sheet: «Нестача 1 шт.», «Надлишок 1 шт.»; «Так, завершити»: «Інвентаризацію завершено». The warehouse holds what was counted. |
| The till | Тетяна: Марсель 48 sold from the child's warehouse, 2 100 cash; «Оформити повернення» on its receipt; «Каса», «Перший підрахунок», 500 | «Продаж записано»; «Повернення записано», «Цілі: 1 шт. — на склад, з якого продали.», the coat back there; «Перший підрахунок записано». |
| Orders | Марко: «Замовлення», «Нове замовлення», Марсель 50 from the child's warehouse, «Нова пошта», «Замовити та зарезервувати»; «Відправити» › «Відправлено», «Прибув на пошту», «Клієнт забрав» › «Готівка». Another, sent, then «Товар повернувся на склад» | «Зарезервовано: 1 шт. Чекає відправлення.», one held there; «Продаж записано», the coat gone from the warehouse. The second's screen: «Повернеться на склад «Власний склад другого магазину»: Марсель чорний чорний · 52»; a reason, the tick, «Прийняти повернення»: «Повернено на склад «Власний склад другого магазину»: 1 шт.» |
| Kept while people change | With no network: Тетяна keeps a return (from «Повернути»), Марко an order's «Відправлено», Ліна a new stocktake's count. Then Тетяна taken out of `SECOND`, the last store Тетяна had; Марко out of `SECOND`, keeping `MAIN`; Ліна made a seller of `SECOND` (`grant … --role SELLER`, which takes the old role away). Back on the network | Тетяна's return: refused (401), «Доступ до магазину закрито. Зверніться до власника.», still kept. Марко's «Відправлено»: refused (403), «Немає доступу до цієї операції або складу. Зверніться до менеджера.», still kept. Ліна's count: refused for the right (403), nothing recorded, the phone lets it go: «Підрахунок не записано: у вас більше немає права проводити інвентаризацію. Зверніться до власника.» Given back and reopened: «Повернення записано один раз»; Марко's step recorded once, one order sent. The stocktake Ліна can no longer finish: the owner, «Продовжити» on its tag («Триває з … · Ліна»), finishes it. |
| The shared warehouse's list, its store stopped | Ліна starts it through `SECOND` (API). The warehouse paused (a database change). The owner blocks `SECOND` on «Магазини». The warehouse opened again; Галина opens the list through `MAIN`; the owner lets `SECOND` trade again | Paused, the list is on Ліна's page through `SECOND`, not on Галина's through `MAIN` (the API: 404). Blocked, Ліна reopened sees only «Магазин заблоковано власником з 04.12.2026» and «Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.»; through `MAIN` the list is still not reached. Opened again: «Магазин «Магазин у ТЦ», що почав цей список, не працює: список можна лише відхилити, а файли додати до нового списку.»; «Дії зі списком» offers «Файли списку · 1» and «Відхилити список»; rejected with a reason: «Відхилено: … Залишків цей список не змінив.» |
| An archived store | Ліна starts the list again through `SECOND`. The owner: «Закрити в архів». The order sent come back and the goods sold, through the API; «Закрити в архів» again. Галина rejects the list through `MAIN`; the owner, «Відкрити знову» | Refused while it holds goods: «Закрити в архів можна лише порожній магазин. Спершу продайте, перемістіть чи спишіть те, що лишилось, і завершіть замовлення:», «Що лишилось у магазині»: «Власний склад «Власний склад другого магазину» · 14 шт.», «Відкриті замовлення · 1». Emptied, archived: «Магазин у ТЦ»: в архіві. Тетяна reopened: «Магазин закрито, в архіві з 04.12.2026». The list through `MAIN`: the same banner, rejected. Opened again, Тетяна works in `SECOND`. |

## Findings

None in the app.

**In the runbook, one sentence was not precise** (step 9): the list page of
a store that stopped trading, seen through the other store, "offers only
«Відхилити список»". Of what changes the list it does; it also opens the
list's files to read («Файли списку»), which the banner itself names, to
add them to a new list. The sentence now says so.

The runbook also says what was seen: in step 7, a return and an order's
step kept out of a store behave as a sale does, a role changed rather than
taken away, and who finishes a stocktake its starter can no longer finish;
in step 9, the list page under a blocked, paused or archived store, and that
nothing in the app pauses a warehouse.

## Not rehearsed

- **Transfers on a screen:** there is none; the API only, as the deeper
  rehearsal did.
- **The expected cash of the child's sales in the drawer:** the drawer is
  closed once a day, its day starting at 06:00 Kyiv time; only the first
  count was made. Rehearsed across a real 06:00 on 2026-12-07
  ([report](drawer-over-days-rehearsal-2026-12-07-report.md)).
- **Telegram's MainButton:** the pages were opened without a Telegram
  version, each screen's one action on the page.
- **A warehouse paused from the app:** nothing pauses one but a change in
  the database.
- **A store emptied by its own work:** the goods were sold, and the order
  returned, through the API.
  On phones on 2026-12-07: emptied by a sale kept on a phone and the order
  cancelled on one, then archived
  ([report](kept-work-rest-rehearsal-2026-12-07-report.md)).
- **A store archived while a phone keeps an operation there.** Rehearsed
  on 2026-12-05
  ([report](kept-work-going-back-rehearsal-2026-12-05-report.md)).

## CI

Only documents changed, the script beside its evidence, and the phones'
driver (`version: null`): no code, script or test of the app.
