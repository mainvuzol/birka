# A return and a debt payment of an outage typed from paper after the drawer's close: their marks, their money, and the pair on two closes — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, with a
real outage (the API stopped), past midnight on 2026-12-13. All 7 checks
held on the first run. The app's code is main's, unchanged; nothing needed
fixing.

Evidence: [the run](../../output/verification/2026-12-13-outage-return-payment-close/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The paper sale of the same night held the pair with «Продаж під час збою»
([report](outage-paper-close-rehearsal-2026-12-13-report.md)). The close's
other quick reason is for the pair a return or a debt payment typed after
the close leaves: «Повернення чи внесок під час збою» (owner decision G8,
business-rules.md). The 2026-12-07 restore left the same drawer pair
uncounted for a return typed again across a close
([report](restore-gaps-rehearsal-2026-12-07-report.md), «Not rehearsed»).
The user asked, after PR #286 was merged, for as many items as the night
allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The paper sale of the
same night is loaded for the install, people, phones, the first count, the
staging of a business day, the outage and the close with a quick reason.

1. **Installed at main, used through the API.** Оксана, a seller of MAIN,
   sells Лоран бежевий M for 2 500 in cash, and Марсель 48 on credit to
   Ірина Боржник: 3 000, 1 000 paid now, 2 000 owed. On her page she makes
   MAIN's first count, 5 000. It is moved a business day back.
2. **The outage.** `docker compose stop api`; her app opened as from the
   bot. On paper she hands 2 500 back for the Лоран and takes 400 from
   Ірина: the drawer holds 5 000 − 2 500 + 400 = 2 900.
   `docker compose start api`, then the readiness check.
3. **The close before the paper.** She counts 2 900. «Повернення чи внесок
   під час збою», «Записати причину».
4. **The paper typed.** At the till:
   - «Повернути», the sale found, «Вношу повернення з паперу», «Сервер не
     відповідав», the paper's time, its one unit, «З паперу · Повернути
     покупцю …»;
   - «Внесок», Ірина's debt, «Вношу внесок з паперу», the same, 400, «З
     паперу · Готівка».
5. **The next evening.** The closes are moved a business day back again.
   She counts 2 900 again and taps the same reason.

**Staged:** the business days, as in the drawer pairs before. The outage
is real.

## What held

| Part | What was done | What held |
|---|---|---|
| Sale and debt | Оксана, through the API | Ірина owes 2 000. |
| First count | Оксана on her page | «Перший підрахунок записано», 5 000; a business day back. |
| The outage | The API stopped; her app opened | «Сервер не відповідає. Продавайте на папері: …», «Спробувати ще раз». Ready again within a minute of the start. |
| The close before the paper | She counts 2 900 | «Мало бути 5 000,00 грн», «Порахували 2 900,00 грн», «Нестача 2 100,00 грн». One tap fills «Повернення чи внесок під час збою», recorded with her name. The close: 2 900 of 5 000, −2 100. |
| The return typed | «Повернути», from paper | One return (201). «Повернення записано», «Повернено під час збою · за папером 13.12, 01:28», «2 500,00 грн готівкою повернули під час збою — вдруге не повертайте.» |
| The payment typed | «Внесок», from paper | One payment (201). «Внесок записано», «Внесок під час збою · за папером 13.12, 01:28», «Уже взяли під час збою 400,00 грн», «Внесок 400,00 грн з паперу записано: готівкою. Залишок боргу 1 600,00 грн.» |
| In the database | — | Each marked as of the outage, the paper's time kept, in period 3, the one after the close. Ірина owes 1 600. |
| The next evening | She counts 2 900 again | «Мало бути 800,00 грн», «Порахували 2 900,00 грн», «Надлишок 2 100,00 грн». The same tap, recorded. The closes: −2 100, then +2 100, each «Повернення чи внесок під час збою». |

Her page's console logged one 502, from the app opened while the API was
stopped.

## Findings

None. What the run shows:
- **A return and a debt payment of the outage typed after the close leave
  the pair the other way round:** the money left (and came) before the
  close, and is in the app only after it. Each reason is one tap.
- **Each says it was handed over already,** so that the money is not given
  back, or taken, again.
- **For the restore of 2026-12-07:** a return typed again across a close
  moves the drawer the same way, in the period it is typed. That run's
  restore was not repeated here.

## Not rehearsed

- **A return or payment of an earlier day** («Це було вчора»): the paper's
  time and the typing fell on the same business day. Rehearsed later that
  night ([report](outage-earlier-return-card-rehearsal-2026-12-13-report.md)).
- **A return or payment by card from paper:** only cash moves the drawer.
  A payment by card from paper, later that night: it says not to charge
  the terminal again (the same report). A card sale's return and a payment
  by card, typed after the close: the next close's card line, nothing asked
  ([report](outage-paper-card-back-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
