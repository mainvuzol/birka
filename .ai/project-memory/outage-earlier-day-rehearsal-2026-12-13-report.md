# A sale of the evening before typed from paper after midnight: the day it counts on, and its mark in the sales list and «Звіт» — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 6 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-outage-earlier-day/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The paper sale typed after the close, of the same night, read only its
receipt, and its paper's time fell on the day it was typed
([report](outage-paper-close-rehearsal-2026-12-13-report.md), «Not
rehearsed»). The server runbook says a sale typed from paper is dated the
day it is typed, with its mark in the receipt, the sales list and «Звіт»,
and a past day's report does not change. The user asked, after PR #286 was
merged, for as many items as the night allows, one by one.

«Звіт про продажі» cuts its days by the store's calendar, midnight to
midnight in its zone (`reports/sales.py`). After midnight, a paper of the
evening before is of another day there.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The paper sale of the
same night is loaded for the install, people, phones and the paper's sheet.

1. **Installed at main, at 01:31.** Through the API, the owner reads MAIN's
   «Звіт про продажі» of 12.12 and of 13.12.
2. **The paper of the evening before.** Оксана, a seller of MAIN, at the
   till: «Вношу продаж з паперу», «Сервер не відповідав», «Час з паперу»
   20:00, «Це було вчора», Лоран бежевий M, 1 800, «З паперу · Готівка».
3. **The reports again**, through the API.
4. **The sales list.** On her page, «Повернути», «Лоран».
5. **«Звіт про продажі» on the owner's page:** «Гроші» › «Звіт про
   продажі» › «Продажі й повернення».

**Not staged:** the outage itself. The paper is of the evening before, as a
seller brings it the next day; the outage of the same night was real, in
the paper sale's run.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | The owner, through the API | MAIN sold nothing on 12.12 or 13.12. |
| The paper typed | Оксана at the till | One sale (201). Its receipt: «Продаж записано», «Продано під час збою · за папером 12.12, 20:00», 1 800,00 грн. In the database: typed 13.12, the paper's 12.12 20:00 beside it. |
| After | The owner, through the API | 12.12's report as it was, nothing sold; 13.12's holds the sale, 1 800, paid in full. |
| The sales list | Оксана, «Повернути», «Лоран» | Under «Сьогодні»: «Лоран бежевий бежевий · M · 01:31 · 1 шт. · Продано під час збою». |
| «Звіт про продажі» | The owner's page | «Сьогодні · 13.12»: «Магазин на Ринку» 1 800,00, «Оплачено одразу повністю» 1 800,00, «Готівка» 1 800,00. Under «Продажі й повернення», on 13.12: «01:31 · Оксана · Лоран бежевий бежевий, M × 1», «оплачено повністю готівкою · «Магазин на Ринку»», «Продано під час збою · за папером 12.12, 20:00 · внесено: Оксана». |

The pages' consoles logged no errors.

## Findings

None. What the run shows:
- **A paper of the evening before counts on the day it is typed,** in the
  report as at the till; the day before's report does not change.
- **The mark goes with it everywhere it was looked for:** the receipt, the
  sales list and «Звіт», with the paper's day and time, and who typed it.

## Not rehearsed

- **Who sold, named on the paper** («Хто продав» in «З паперу»): left
  «Не вказано», so the mark names only who typed it. Named later that night
  ([report](outage-paper-named-rehearsal-2026-12-13-report.md)).
- **A return or a payment of an earlier day** from paper: the same rule,
  not run. Run later that night
  ([report](outage-earlier-return-card-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
