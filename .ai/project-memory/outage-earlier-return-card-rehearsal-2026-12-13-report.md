# A sale and its return of the evening before typed from paper after midnight, and a debt's payment from paper by card — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 6 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-outage-earlier-return-card/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The paper return and payment typed after the close of the same night were
of that night's own time, in cash
([report](outage-return-payment-close-rehearsal-2026-12-13-report.md),
«Not rehearsed»: a return or payment of an earlier day; by card from
paper). The rules: anything typed from paper counts on the day it was
typed, its mark naming the paper's time (owner decisions 2026-10-04,
2026-10-07 and 2026-10-10; ADR-0013 §5.6, ADR-0021); «Звіт про продажі»
cuts days by the store's calendar; a payment taken by card during the
outage never says to charge the terminal: the customer is gone and a
second charge is the risk (owner decision 2026-10-07). The user asked,
after PR #286 was merged, for as many items as the night allows, one by
one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The paper of the
evening before and the paper return and payment of the same night are
loaded for the paper's sheet, the install, people and phones.

1. **Installed at main, at 01:44.** Through the API, the owner sells
   Лоран шоколад L to Ірина Боржник on credit, 2 000, 500 paid now. MAIN's
   «Звіт» of 12.12 and of 13.12.
2. **A sale and its return of yesterday, from paper.** Оксана, a seller of
   MAIN: «Вношу продаж з паперу», «Сервер не відповідав», 19:00, «Це було
   вчора», Лоран бежевий M, 1 800, «З паперу · Готівка». Then «Повернути»,
   the sale, «Вношу повернення з паперу», 20:30, «Це було вчора», its one
   unit, «З паперу · Повернути покупцю …».
3. **A payment of yesterday, from paper, by card.** «Внесок», Ірина's debt,
   «Вношу внесок з паперу», 20:45, «Це було вчора», 300, «З паперу ·
   Картка».
4. **The reports again**, through the API.
5. **«Звіт про продажі» on the owner's page**, «Продажі й повернення».

**Not staged:** the outage itself. The paper is of the evening before, as a
seller brings it the next day.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | The owner, through the API | 12.12: nothing. 13.12: the credit sale alone, 500 paid. Ірина owes 1 500. |
| The sale and its return | Оксана, from paper, «Це було вчора» | Each recorded once (201). The return: «Повернення записано», «Повернено під час збою · за папером 12.12, 20:30», «Уже повернули під час збою», «1 800,00 грн готівкою повернули під час збою — вдруге не повертайте.». In the database: typed 13.12, the paper's 12.12 20:30 beside it. |
| The payment by card | Оксана, from paper, «Це було вчора» | Recorded once (201). «Внесок під час збою · за папером 12.12, 20:45», «Уже взяли під час збою», «Внесок 300,00 грн з паперу записано: карткою — оплату провели під час збою, на терміналі не проводьте ще раз.»; nothing says «Проведіть на терміналі». In the database: `CARD`, typed 13.12, the paper's 12.12 20:45. Ірина owes 1 200. |
| After | The owner, through the API | 12.12's report as it was. 13.12: two sales, 3 800; one return, 1 800, handed back; «Внески за борг» 800 (the 500 paid at the credit sale and the 300). |
| «Звіт про продажі» | The owner's page, today | On 13.12: «Повернення −1 800,00 грн», «віддано 1 800,00 грн готівкою», «Повернено під час збою · за папером 12.12, 20:30 · внесено: Оксана»; its sale, «Продано під час збою · за папером 12.12, 19:00 · внесено: Оксана». |

The pages' consoles logged no errors.

## Findings

None. What the run shows:
- **A return and a payment of the evening before count on the day they are
  typed,** as a sale does; the day before's report does not change. Each
  mark names the paper's day and time.
- **A payment from paper by card never says to charge the terminal:** it
  says the card was charged during the outage, and not to charge it again.

## Not rehearsed

- **By transfer from paper** («отримано під час збою, звірте з папером»):
  not run. Run later that night
  ([report](outage-paper-named-rehearsal-2026-12-13-report.md)).
- **A card from paper at the drawer's close:** shown beside the drawer, as
  any card (rehearsed for a card taken elsewhere,
  [report](elsewhere-card-report-rehearsal-2026-12-13-report.md)); not run
  from paper. Run later that night, a card sale and a transfer typed after
  the close ([report](outage-paper-card-close-rehearsal-2026-12-13-report.md)).
- **Who took it, named on the paper** («Хто прийняв»): left «Не вказано».
  Named on a payment later that night
  ([report](outage-paper-named-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
