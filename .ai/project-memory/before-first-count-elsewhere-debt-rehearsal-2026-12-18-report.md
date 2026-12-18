# Two debts' payments taken at the other store, of days before either store's first count, fixed at the drawer that took each — rehearsed 2026-12-18

Baseline: `89f593f` (main, PR #308).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
evening of 2026-12-18. All 10 checks of the second run held. The first run
stopped at the owner's fix, on the script's own miss (below). The app's
code is main's, unchanged. Nothing in the app needed fixing.

Evidence: [the run](../../output/verification/2026-12-18-before-first-count-elsewhere-debt/rehearsal.md),
[the first run](../../output/verification/2026-12-18-before-first-count-elsewhere-debt/first-run.md)
and the script beside them.

## Why this was next

The managers' fix of a sale and a return taken before the stores' first
counts, run earlier on 2026-12-18, left one item untried: a debt's payment
taken at another store before either first count
([report](before-first-count-elsewhere-manager-rehearsal-2026-12-18-report.md),
«Not rehearsed»). It closes the before-first-count series begun on
2026-12-16. Each half had been run apart: a payment taken at another store
after the first counts (2026-12-13 to 2026-12-16), and a payment of a day
before the first count at the store that sold (2026-12-16).

The rules:
- While the store that sold is blocked or archived, any store of the
  network that trades takes its debts' payments, and the debt stays the
  selling store's (owner decisions, 2026-10-01; `api/v1/credits.py`). The
  money is the taking store's: its drawer, its close, its report (the
  elsewhere runs of 2026-12-13).
- The owner's and managers' correction is of a day: today, yesterday or
  another chosen on a calendar, each the drawer's day from 06:00 (G8;
  `cash/Cash.tsx`, `CorrectStep`).
- The owner or a manager corrects any money row with a period at its
  drawer, any time, while the store trades (ADR-0012 §7).
- Money taken before a drawer's first close is in the period its first
  count closes (`birka_drawer_period`, revision 0035).
- A correction of a closed period changes no expected cash (§7). An
  opening count has no expected sum and no difference (§4.8), so a
  correction falling to one says it was before the first count and moves
  no sum in the drawer (§7, 2026-12-16).
- A debt's history shows each payment's way as it stands after
  corrections (ADR-0012, B10).
- In «Звіт» a correction counts on the day it is made, at the store whose
  till the money went through; a past day never changes (§7;
  `reports/sales.py`). «Звіт» reads calendar days in the store's zone.

The user picked this pair after PRs #308 and #309 were merged, to close the
series.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of 2026-12-18
before it is loaded for the install, people, phones and the fix on «Інший
день».

1. **Installed at main;** Ліна granted as SECOND's manager. Through the
   API, before any count: Ліна sells at SECOND on credit to Олена, 2 600,
   600 paid now; the owner at MAIN to Ірина, 2 000, 500 paid now. SECOND
   blocked: Оксана takes 300 from Олена at MAIN's till in cash and marks
   «Картка»; SECOND trades again. MAIN blocked: Зоряна takes 400 from
   Ірина at SECOND's till in cash and marks «Переказ»; MAIN trades again.
   On their phones, Зоряна makes SECOND's first count, 500, and Оксана
   MAIN's, 1 000.
2. **Staged:** the 300 moved three calendar days back, the 400 two, and
   both first counts one business day back.
3. **Лариса, MAIN's manager,** at «Гроші» › «Каса · Магазин на Ринку»,
   «Змінити спосіб оплати», «Інший день», the 300's day: «Внесок»,
   «Готівка». **The owner,** entering «Магазин у ТЦ» at the door, at «Каса
   · Магазин у ТЦ», the 400's day: «Внесок», «Готівка». Both debts and both
   first counts are read through the API, and MAIN's first count is opened
   by Лариса in «Закриття · Магазин на Ринку».
4. **Оксана closes** MAIN counting 1 000, and Зоряна SECOND counting 500.
   The reports of today and of the two past days are read through the API,
   at both stores.

## What held

| Part | What was done | What held |
|---|---|---|
| Before any count | Both debts; SECOND blocked, the 300 at MAIN by «Картка»; MAIN blocked, the 400 at SECOND by «Переказ»; each store's first count | Each block and its end answered. Each payment recorded at the store that took it, in that drawer's first period; Олена owes 1 700, Ірина 1 100. Each store's first count is its close № 1. |
| Staged | — | The 300 on MAIN's drawer day 15.12, the 400 on SECOND's 16.12: each before either store's first count of 17.12. |
| Лариса's fix | «Інший день», 15.12; «Внесок»; «Готівка» | Listed «Внесок … 300,00 грн» with Олена's goods and «перший підрахунок 17.12», open to change. The card: «Зараз: Картка», «Це було до першого підрахунку 17.12 — суму в касі не змінить». After: «… — суму в касі не змінює.» Recorded once. |
| The owner's fix | At SECOND's door, «Інший день», 16.12; «Внесок»; «Готівка» | Listed «Внесок … 400,00 грн» with «перший підрахунок 17.12», open to change. «Зараз: Переказ» and the same words. Recorded once. |
| The two corrections | In the database | The 300's by Лариса at MAIN's drawer, money in, naming MAIN's first count. The 400's by the owner at SECOND's drawer, money in, naming SECOND's first count. |
| The debts after | Through the API | Each still its selling store's, owed as before. Each history shows its payment taken at the other store, «Готівка», marked corrected. |
| The first counts after | Through the API; MAIN's opened by Лариса | Both still have no expected sum and no difference, nothing unexplained. MAIN's page lists Лариса's fix, «+300,00 грн», under «Що змінили після підрахунку»: nothing of a difference. |
| Today's closes | MAIN 1 000, SECOND 500 | «Мало бути 1 000,00 грн» and «Мало бути 500,00 грн», each its first count's, both «Збіглося до копійки»: the fixes moved no expected cash. |
| The reports | Today's; 15.12's and 16.12's at both stores | Today: MAIN cash +300 and card −300; SECOND cash +400 and transfer −400. MAIN keeps the 300 by card on 15.12, SECOND the 400 by transfer on 16.12. Nothing at either on the other's day: each payment is the taking store's, not the debt's. |

The pages' consoles logged no errors.

**The first run's miss.** It stopped at the owner's fix: the script opened
her app at the door's first store, MAIN, whose «Гроші» has no drawer of
SECOND. The owner of the network enters the store she corrects at the
door, as the screens are built. The script was fixed and run again; the
first run is kept beside it as `first-run.md`. In it Лариса's fix was
recorded once, with the same words.

## What it shows

- **A debt's payment taken at another store before either first count falls
  to the first count of the store that took it,** not of the debt's store.
  The fix is made there, names that count, moves nothing there, and «Звіт»
  counts it at that store, today.
- **The debt stays its own store's and owes the same;** its history says
  where the payment was taken and that its way was corrected.
- **The owner and a manager fix it the same way,** each at the drawer that
  took the money.

With this run, every item the before-first-count series left untried has
been run, but a phone in Telegram: a payment, a sale and a return; by the
owner and by a manager; at the store that sold and at another.

**Seen again, already asked.** MAIN's first count still shows its card
line as counted, «звірте з чеком терміналу 300,00 грн», after the fix
moved that payment to cash: owner question № 109
(`redesign/2026-11-19-owner-pack.md`, section 2и). So as it is until
answered.

## Not rehearsed

- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
