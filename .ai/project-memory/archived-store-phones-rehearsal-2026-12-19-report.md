# An archived store on phones: its open stocktake finished by the other store's manager, its invoice written off by the owner — rehearsed 2026-12-19

Baseline: `de9f78c` (main, PR #311).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-19. All 6 checks held on the first run. The app's code
is main's, unchanged. Nothing in the app needed fixing.

Evidence: [the run](../../output/verification/2026-12-19-archived-store-phones/rehearsal.md)
and the script beside it.

## Why this was next

An archived store's leftovers were run through the API: a stocktake it
left open, finished by the other store's manager
([report](archive-mid-work-rehearsal-2026-12-10-report.md)), and its
invoice's rest written off by the owner
([report](archived-store-cancel-write-off-rehearsal-2026-12-12-report.md)).
On pages, the main store's «Накладні» of the stores that do not trade were
seen, and «Постачальники» of the main store not opened
([report](archived-store-pages-rehearsal-2026-12-12-report.md)). Each
listed what it left for phones. The sweep of 2026-12-19 put them together
as one pair; the user picked it as «D».

The rules, as the earlier runs read them in the code:
- One stocktake is open per warehouse, and starting one joins it, whoever
  started it and through which store (2026-12-10).
- What is still owed on a supplier's invoice is written off by the owner
  alone, with a reason (owner decision 2026-10-01); for a store that does
  not trade, by the network's owner (`InvoiceActions.tsx`, 2026-12-12).
- An archived store's invoice is paid, and a payment cancelled, through a
  store of the network that trades (2026-12-11, 2026-12-12).

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992: headless Chromium
pages, a Pixel 7's screen in Kyiv's time.

1. **Through the API,** as on 2026-12-10 and 2026-12-12: Ліна, a manager of
   SECOND (Магазин у ТЦ), makes Марсель, and the owner receives four of
   48 and four of 50 into «Спільний склад». Two Марсель 52 «Позичено» from
   «Сусідня крамниця», 2 000 each, go into SECOND's own warehouse; Тетяна
   sells both; Ліна marks them sold, an invoice of 4 000, and pays 1 000
   of it at SECOND. Ліна begins a stocktake of «Спільний склад» through
   SECOND and counts Марсель 48, 4 as on hand. The owner archives SECOND.
2. **Лариса, MAIN's manager, on her page:** «Ще» › «Інвентаризація»;
   «Продовжити»; Марсель 50 counted 3 against 4; «Завершити», «Так,
   завершити».
3. **The invoice on Лариса's page:** «Гроші» › «Ви винні постачальникам» ›
   «Накладні магазину…» › «Накладні магазинів, що не працюють», the card.
4. **The owner, at MAIN:** «Ще» › «Постачальникам» read; then the same card
   as Лариса's, «Дії з накладною» › «Списати залишок», «Сусідня крамниця
   простила решту» in «Чому списуємо», «Так, списати».

## What held

| Part | What was done | What held |
|---|---|---|
| Through the API | The goods, the borrowed lot sold and marked sold, 1 000 paid, the stocktake begun and one count, SECOND archived | Each answered as on 2026-12-10: 3 000 owed; the stocktake open; SECOND `ARCHIVED`. |
| Лариса's «Інвентаризація» | Opened | «Склад «Спільний склад» · Триває з 02:30 · Ліна · Пораховано 1 · розбіжностей немає», «Продовжити». Opened: «Почато о 02:30 · Ліна», «Не пораховані 1», «Пораховані 1». |
| Лариса finishes | Марсель 50, 3; «Завершити» | Asked: «Завершити інвентаризацію складу «Спільний склад»? НЕСТАЧА 1 шт.», «Бот надішле підсумок власнику мережі, якщо завершує не власник». Her count sent once (201), the finish once (200). «Інвентаризацію завершено … Марсель чорний чорний · 50 — −1 шт. (пораховано 3, Лариса)». In the database: SECOND's stocktake, begun by Ліна, finished by Лариса, 2 counted, 0 unchecked, 1 short in 1; counts «Ліна 4, Лариса 3»; one message to the owner queued. On hand: 48 four, 50 three. |
| Лариса's card | SECOND's invoice through MAIN | Listed under «Накладні магазинів, що не працюють»: «Сусідня крамниця 3 000,00 грн … магазин «Магазин у ТЦ» · за продане позичене: Марсель чорний чорний, 52 × 2». The card's plate: «Накладна магазину «Магазин у ТЦ» (закрито). Сплачуєте ви, борг — за «Магазин у ТЦ».» «Сплатити», and «Скасувати» on Ліна's payment; no «Дії з накладною»: nothing to write off. |
| MAIN's «Постачальникам» | Opened by the owner | Returns to suppliers only: «Цей магазин ще нічого не повертав постачальникам», «Позичене й під реалізацію», «Список постачальників». No invoice of SECOND's: they are reached from «Гроші». |
| The owner's write-off | The same card; «Дії з накладною» | Offered «Списати залишок» alone. The sheet: «Списати залишок 3 000,00 грн? Залишок 3 000,00 грн закриється без оплати. Скасувати це потім не можна.» Sent once (200). The card: «Списано 3 000,00 грн», its history «Списано 3 000,00 грн · Власниця · Сусідня крамниця простила решту». The server: `WRITTEN_OFF`, 0 owed, 3 000 written off, its note her reason; SECOND owes its suppliers 0. |

The pages' consoles logged no errors.

## What it shows

- **A stocktake an archived store left open is finished on a phone** by
  the other store's manager, as through the API: «Продовжити» offers it to
  her with who began it and when, and the result names her count.
- **The owner writes off an archived store's invoice on a phone,** through
  the main store: «Гроші» › «Накладні магазинів, що не працюють», not
  «Постачальникам». The main store's manager sees the same card with its
  plate, can pay it, and has nothing to write off.

## Not rehearsed

- **A payment cancelled on a phone through MAIN:** «Скасувати» on Ліна's
  payment was offered on both cards and not pressed. Through the API on
  2026-12-12 ([report](archived-store-cancel-write-off-rehearsal-2026-12-12-report.md)).
- **The stocktake's message sent:** no Telegram here; it was read queued.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
