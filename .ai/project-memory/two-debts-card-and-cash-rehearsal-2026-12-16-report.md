# A part of one of a buyer's two debts paid in cash and of the other by card, from her card in «Покупці» — rehearsed 2026-12-16

Baseline: `2e1a876` (main, PR #299).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
night of 2026-12-16. All 9 checks held on the second run. The first run
stopped on one check that was the script's miss, not the app's (below). The
app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-16-two-debts-card-and-cash/rehearsal.md),
[the first run](../../output/verification/2026-12-16-two-debts-card-and-cash/first-run.md)
and the script beside them.

## Why this was next

A run of 2026-12-15 paid a part of each of a buyer's two debts from her
card, both in cash ([report](two-debts-part-each-rehearsal-2026-12-15-report.md),
«Not rehearsed»: a part of one debt by card and of the other in cash). The
rules: the card's «Внесок», with more than one debt, asks «На який борг
вносить?» first, nothing chosen (owner decision, 2026-10-01;
`credits/Customer.tsx`); each payment is of one debt, paid one way, given by
the button that takes it, «Готівка», «Картка» or «Переказ» (owner decision,
2026-10-04; ADR-0012 §B12, G23); a debt's payment in cash is the drawer's
(G7), one by card the terminal's, shown beside the drawer at the close. The
user picked the next rehearsal pair after PRs #299 and #300 were merged.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of
2026-12-13 is loaded for the install, people, phones, the drawer and the
buyers' list; the choice and the card are 2026-12-15's, copied.

1. **Installed at main.** Through the API, the owner sells on credit at
   MAIN to Ірина Боржник twice: «Лоран шоколад» L, 2 000, 500 paid now;
   «Лоран бежевий» M, 1 800, 800 paid now. Оксана makes MAIN's first count,
   1 000, moved a business day back.
2. **Her card.** Оксана, «Ще» › «Покупці», Ірина's row: «Внесок»; the
   «Лоран шоколад» debt, 600, «Готівка»; back on her card, «Внесок» again;
   the «Лоран бежевий» debt, 400, «Картка».
3. **«Покупці»** under «Винні зараз», then «Сплачені».
4. **The close.** Оксана counts 1 600. Then the day's report for MAIN,
   through the API.

## What held

| Part | What was done | What held |
|---|---|---|
| «Внесок» on her card | Pressed | «На який борг вносить?», both debts, nothing chosen. |
| The first | «Лоран шоколад», 600, «Готівка» | «Готівка · У касу 600,00 грн», «Внесок 600,00 грн прийнято готівкою. Залишок боргу 900,00 грн.» |
| The second | «Внесок» again; «Лоран бежевий», 400, «Картка» | Asked again, both offered, 900 and 1 000. «Картка · Проведіть на терміналі 400,00 грн», «Внесок 400,00 грн прийнято карткою. Залишок боргу 600,00 грн.», «Усього винні … 1 500,00 грн». Two payments, one each (201). |
| As recorded | — | Each debt paid by its own payment, each its own way: `OPEN 600.00 CASH, OPEN 400.00 CARD`; 900 and 600 owed. |
| «Покупці» after | «Винні зараз», «Сплачені» | Ірина's row, «2 борги», 1 500; not under «Сплачені». |
| The close | 1 600 counted | «Мало бути 1 600,00 грн» — the first count's 1 000 and the 600 in cash — «Збіглося до копійки»; beside the drawer, «Картка звірте з чеком терміналу 400,00 грн». |
| The day's report | MAIN, through the API | By card 400; in cash 1 900, the two sales' 1 300 paid now and the 600; debt payments 2 300. |

The page's console logged no errors.

**The first run's miss.** It expected debt payments of 1 000 in the day's
report and logged the app's 2 300 as a finding. The report counts a debt's
first payment, the one made with its sale, among the debt payments
(`reports/sales.py`, `Figures`: «payments towards a debt — the first, made
with the sale, and every later one»), so 2 300 is the two sales' 1 300 and
the 1 000. The script was fixed and run again; the first run is kept beside
it as `first-run.md`.

## What it shows

- **Each part goes in the way it was paid.** The card's 400 never reaches
  the drawer: the close expects the cash alone and names the card's sum
  for the terminal's receipt, and the day's report has each way's money.
- **The choice does not depend on the way:** «Внесок» asks which debt
  before any way is offered, both times.

## Not rehearsed

- **«Переказ» for one of them:** the same button row; it shows beside the
  drawer as the card does (2026-12-13's close showed «Переказ 300,00 грн»).
  Run later the same day: so it did, «Переказ 400,00 грн» beside the
  drawer, the card's line 0
  ([report](two-debts-cash-and-transfer-rehearsal-2026-12-16-report.md)).
- **A phone in Telegram:** Chromium pages, as before; there «Внесок» is
  Telegram's own button.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
