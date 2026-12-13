# A blocked store's debt paid by card at another store's till, and each store's close and «Звіт про продажі» — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 8 checks of the second run held. The first run
held 6 of 7; the one that did not was the script's own expectation, not the
app (below). The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-elsewhere-card-report/rehearsal.md),
[the first run](../../output/verification/2026-12-13-elsewhere-card-report/first-run.md)
and the script beside them. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

Where a payment taken elsewhere lands was rehearsed in cash, and only
«Каса» and «Покупці» were read
([report](elsewhere-lands-rehearsal-2026-12-13-report.md), «Not
rehearsed»: the same paid by card; «Гроші»'s other reads). The sales
report's rule (owner decision 2026-10-02, `reports/sales.py`): money is
the store's whose till it went through, so a debt paid at another store is
that store's money. The drawer counts only cash; a card is shown beside
it, to check against the terminal. The user asked, after PR #286 was
merged, for as many items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. Where a payment taken
elsewhere lands, of the same night, is loaded for the install, people,
phones, the block and the closes.

1. **SECOND's debt; each store's first count.** Through the API, Ліна, a
   manager of SECOND, sells on credit to Олена Винна, 2 600, 600 paid now:
   she owes 2 000. On their pages Зоряна makes SECOND's first count, 500,
   and Оксана MAIN's, 1 000; both are moved a business day back.
2. **Paid by card elsewhere.** The owner blocks SECOND. Оксана, a seller of
   MAIN alone, at MAIN's till: «Внесок», Олена's whole phone, «Шукати за
   цим номером», the debt under «Магазини, що не працюють», 300,
   «Картка». The owner lets SECOND trade again.
3. **Paid in cash at home.** Зоряна, at SECOND's till, takes 200 from
   Олена.
4. **The closes.** Оксана closes MAIN's drawer, counting 1 000; Зоряна
   closes SECOND's, counting 700.
5. **Today's «Звіт про продажі»,** through the API and on the owner's page.

## What held

| Part | What was done | What held |
|---|---|---|
| SECOND's debt | Through the API; the first counts on the pages | Олена owes SECOND 2 000. The first counts: SECOND 500, MAIN 1 000. |
| Paid by card elsewhere | Оксана at MAIN's till, SECOND blocked | One payment (201). The page: «Внесок записано», «Картка», «Проведіть на терміналі 300,00 грн», «Внесок 300,00 грн прийнято карткою. Залишок боргу 1 700,00 грн.». In the database: SECOND's debt, 300, `CARD`, taken by MAIN. |
| Paid at home | Зоряна at SECOND's till, trading again | Олена owes 1 500. |
| MAIN's close | Оксана counts 1 000 | «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком терміналу 300,00 грн»: the card beside the drawer, not in it. |
| SECOND's close | Зоряна counts 700 | «Мало бути 700,00 грн», «Збіглося до копійки»: its own 200, not MAIN's 300. «Картка … 0,00 грн». |
| «Звіт про продажі» | The API; the owner's page, «Гроші» › «Звіт про продажі», today | «Внески за борг»: 300,00 at «Магазин на Ринку», 800,00 at «Магазин у ТЦ», 1 100,00 together. «Картка» 300,00 at «Магазин на Ринку» alone; «Готівка» 800,00 at «Магазин у ТЦ». The sale, 2 600, is «Магазин у ТЦ»'s. |

The pages' consoles logged no errors.

**The first run's one miss was the script's.** It expected «Внески за
борг» 200 at «Магазин у ТЦ». The report counts the 600 paid at the sale as
well, made today: «a sale paid in parts, what was paid then, and every
later payment, at the store that took it» (`reports/sales.py`). The app
showed 800, as its rule says. The sale was made before SECOND's first
count, so its 600 is in today's report but in no close's expected cash.
The check was corrected and run again.

## Findings

None. What the run shows:
- **A debt's payment taken by card at another store is that store's
  money,** in «Звіт» by store, as in cash; its debt stays the blocked
  store's.
- **The drawer counts only the cash;** the card is shown beside it, to
  check against the terminal, at the store that took it.
- **«Звіт про продажі» does hold a debt's payments,** in its figures, as
  «Внески за борг». Its list «Продажі й повернення» holds sales and returns
  only. The report on where a payment taken elsewhere lands had said
  otherwise; it is corrected.

## Not rehearsed

- **The same paid by transfer:** the same rule as a card, not run.
  Run later that night: «Переказ» beside the drawer at the close, then
  «Готівка» in «Звіт» after the fix ([report](elsewhere-transfer-manager-rehearsal-2026-12-13-report.md)).
- **«Змінити спосіб оплати»** on a payment taken elsewhere: not run.
  Run later that night: the store that took it corrects it, while the
  debt's store is blocked too, and the money lands in its close and «Звіт»
  ([report](elsewhere-way-fix-rehearsal-2026-12-13-report.md)).
- **A past day's «Звіт»** with such a payment: only today's was read.
  Run later that night, through the API: the payment stayed as taken,
  the fix on its own day ([report](elsewhere-fix-next-day-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
