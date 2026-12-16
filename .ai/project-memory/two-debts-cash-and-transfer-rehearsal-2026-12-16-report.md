# A part of one of a buyer's two debts paid in cash and of the other by transfer, from her card in «Покупці» — rehearsed 2026-12-16

Baseline: `c5f0aa7` (main, PR #301).
Status: rehearsed on a laptop, in Docker, on real pages of the app, on the
evening of 2026-12-16. All 9 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-16-two-debts-cash-and-transfer/rehearsal.md)
and the script beside it.

## Why this was next

The run of earlier the same day paid a part of one debt in cash and of the
other by card ([report](two-debts-card-and-cash-rehearsal-2026-12-16-report.md),
«Not rehearsed»: «Переказ» for one of them). The rules: the card's
«Внесок», with more than one debt, asks «На який борг вносить?» first,
nothing chosen (owner decision, 2026-10-01; `credits/Customer.tsx`); each
payment is of one debt, paid one way, given by the button that takes it
(owner decision, 2026-10-04; ADR-0012 §B12, G23); a debt's payment in cash
is the drawer's (G7); card and transfer are not counted, and are shown
beside the drawer after the count (ADR-0012 §4.10). The user picked it
after PRs #301 and #302 were merged.

## How

That run, with «Переказ» where it pressed «Картка»: its script is loaded
and its steps kept. One server at main, compose project `birka-kept-check`,
Caddy on this Mac's loopback (58280/58643), the phones' server on 58992.

1. **Installed at main.** Through the API, the owner sells on credit at
   MAIN to Ірина Боржник twice: «Лоран шоколад» L, 2 000, 500 paid now;
   «Лоран бежевий» M, 1 800, 800 paid now. Оксана makes MAIN's first count,
   1 000, moved a business day back.
2. **Her card.** Оксана, «Ще» › «Покупці», Ірина's row: «Внесок»; the
   «Лоран шоколад» debt, 600, «Готівка»; back on her card, «Внесок» again;
   the «Лоран бежевий» debt, 400, «Переказ».
3. **«Покупці»** under «Винні зараз», then «Сплачені».
4. **The close.** Оксана counts 1 600. Then the day's report for MAIN,
   through the API.

## What held

| Part | What was done | What held |
|---|---|---|
| «Внесок» on her card | Pressed | «На який борг вносить?», both debts, nothing chosen. |
| The first | «Лоран шоколад», 600, «Готівка» | «Залишок боргу 900,00 грн». |
| The second | «Внесок» again; «Лоран бежевий», 400, «Переказ» | Asked again, both offered, 900 and 1 000. «Переказ · Перевірте, що переказ надійшов 400,00 грн», «Внесок 400,00 грн прийнято переказом. Залишок боргу 600,00 грн.» Two payments, one each (201). |
| As recorded | — | `OPEN 600.00 CASH, OPEN 400.00 TRANSFER`; 900 and 600 owed. |
| «Покупці» after | «Винні зараз», «Сплачені» | Ірина's row, «2 борги», 1 500; not under «Сплачені». |
| The close | 1 600 counted | «Мало бути 1 600,00 грн», «Збіглося до копійки»; beside the drawer, «Картка звірте з чеком терміналу 0,00 грн», «Переказ 400,00 грн». |
| The day's report | MAIN, through the API | By transfer 400, by card nothing; in cash 1 900; debt payments 2 300, the sales' first payments among them. |

The page's console logged no errors.

## What it shows

- **A transfer goes where a card goes:** never into the drawer, named
  beside it at the close, its own line in the day's report. The payment's
  screen asks to check that the transfer came, where a card's asks to run
  it on the terminal.

## Not rehearsed

- **A phone in Telegram:** Chromium pages, as before; there «Внесок» is
  Telegram's own button.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
