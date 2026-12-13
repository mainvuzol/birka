# A paper sale naming who sold, and a debt's payment from paper by transfer naming who took it — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 7 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-outage-paper-named/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The paper sales, returns and payments typed earlier that night left
«Хто продав» and «Хто прийняв» at «Не вказано», and none was by transfer
([the evening before's paper](outage-earlier-day-rehearsal-2026-12-13-report.md),
[its return, and a payment by card](outage-earlier-return-card-rehearsal-2026-12-13-report.md),
«Not rehearsed»). The rules: the paper sale's mark says who sold and the
paper's time, as the paper says, while `by` stays whoever typed it (owner
decisions 2026-10-04 and 2026-10-07; ADR-0013 §5.6); a return's or a
payment's says who took it (owner decision 2026-10-10; ADR-0021); whoever
is named is chosen from the store's people in «З паперу», «Не вказано»
first (В-ЗП5 (а)); money taken by transfer during the outage is checked
against the paper (owner decision 2026-10-07). The user asked, after PR
#286 was merged, for as many items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The paper return and
payment of the evening before are loaded for the paper's sheet, the
install, people and phones.

1. **Installed at main.** Through the API, the owner sells Лоран шоколад L
   to Ірина Боржник on credit, 2 000, 500 paid now.
2. **The paper sale, naming who sold.** Оксана, a seller of MAIN: «Вношу
   продаж з паперу»; in «З паперу», «Сервер не відповідав» and, under
   «Хто продав», Дарина; the paper's time, 01:32, a quarter of an hour
   before; Лоран бежевий M, 1 800, «З паперу · Готівка».
3. **The payment by transfer, naming who took it.** «Внесок», Ірина's
   debt, «Вношу внесок з паперу», «Сервер не відповідав», «Хто прийняв»:
   Дарина, 01:32, 300, «З паперу · Переказ».
4. **«Звіт про продажі» on the owner's page**, «Продажі й повернення».

**Not staged:** the outage itself. The paper is typed afterwards, as a
seller brings it.

## What held

| Part | What was done | What held |
|---|---|---|
| The sale | Оксана, from paper, Дарина named | Recorded once (201). Its receipt: «Продано під час збою · продавець: Дарина · за папером 13.12, 01:32». In the database: sold by Дарина on the paper, typed by Оксана. |
| The payment, before the press | Under the panel's buttons | «Хто прийняв: Дарина · за папером сьогодні, 01:32»: who is named is seen before the press. |
| The payment | «З паперу · Переказ» | Recorded once (201). «Внесок під час збою · хто прийняв: Дарина · за папером 13.12, 01:32», «Уже взяли під час збою», «Внесок 300,00 грн з паперу записано: переказом — отримано під час збою, звірте з папером.»; nothing says «Перевірте, що переказ надійшов». In the database: `TRANSFER`, taken by Дарина on the paper. Ірина owes 1 200. |
| «Звіт про продажі» | The owner's page | «Продано під час збою · продавець: Дарина · за папером 13.12, 01:32 · внесено: Оксана». |

The pages' consoles logged no errors.

## Findings

None. What the run shows:
- **The person the paper names goes with the record,** beside whoever typed
  it: on the receipt, in the database and in the owner's «Звіт».
- **A transfer from paper is checked against the paper,** never waited
  for as a transfer at the counter is.

## Not rehearsed

- **A return from paper naming who took it:** the same picker and the same
  mark, «Повернено під час збою · хто прийняв: …»; not run. Run later that
  night ([report](outage-paper-left-rehearsal-2026-12-13-report.md)).
- **A person named who has since left the store:** the list holds the
  store's people now; not run. Run later that night: refused, and the
  till's sheet still offers her until the app is opened again, a finding
  (the same report).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
