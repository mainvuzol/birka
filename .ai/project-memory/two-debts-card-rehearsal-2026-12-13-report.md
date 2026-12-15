# A buyer's two debts paid off one after the other from her card in «Покупці» — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 7 checks of the third run held. The first two
runs stopped on the script's own misses and are kept beside the evidence
(below). The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-two-debts-card/rehearsal.md)
and the script beside it;
[first run](../../output/verification/2026-12-13-two-debts-card/first-run.md),
[second run](../../output/verification/2026-12-13-two-debts-card/second-run.md).
Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

A run of 2026-12-12 showed a buyer's two debts added up on one row of
«Покупці» and left their payment
([report](collect-other-ways-rehearsal-2026-12-12-report.md), «Not
rehearsed»: the buyer's two debts paid off together in «Покупці»). There
is no single payment for both: the card's «Внесок», with more than one
debt, asks «На який борг вносить?» first, nothing chosen; with one, it is
that debt's payment (owner decision, 2026-10-01; `credits/Customer.tsx`).
«Покупці» shows one status at a time, «Винні зараз · Сплачені · Списані»
(owner decision, 2026-11-01, В2 (а)); a debt's payment in cash is the
drawer's (G7). The user asked, after PR #286 was merged, for as many items
as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of the past
day's fix on the page, of the same night, is loaded for the install,
people, phones and the drawer.

1. **Installed at main.** Through the API, the owner sells on credit at
   MAIN to Ірина Боржник twice: «Лоран шоколад» L, 2 000, 500 paid now;
   «Лоран бежевий» M, 1 800, 800 paid now. Оксана makes MAIN's first count,
   1 000, moved a business day back.
2. **Her card.** Оксана, «Ще» › «Покупці», Ірина's row: «Внесок»; the
   «Лоран шоколад» debt, 1 500 in cash; back on her card, «Внесок» again,
   1 000 in cash.
3. **«Покупці»** under «Винні зараз», then «Сплачені».
4. **The close.** Оксана counts 3 500.

## What held

| Part | What was done | What held |
|---|---|---|
| «Покупці» | — | «1 покупець · 2 борги»; Ірина's row, 2 500 owed. |
| «Внесок» on her card | Pressed | **«На який борг вносить?»**, both debts, nothing chosen: «Лоран бежевий … 1 000,00 грн», «Лоран шоколад … 1 500,00 грн». |
| The first | «Лоран шоколад», 1 500, «Готівка» | «Внесок записано … Борг сплачено повністю. … Усього винні магазину «Магазин на Ринку» 1 000,00 грн»; the result's button back to her card, by her name. |
| The second | «Внесок» on her card | **The one debt left opened at once, nothing asked;** 1 000, «Готівка»: «Борг сплачено повністю.» Two payments, one each (201). |
| As recorded | — | Each debt settled by its own payment: 1 500 and 1 000. |
| «Покупці» after | «Винні зараз», «Сплачені» | «Зараз ніхто не винен.»; under «Сплачені», «Ірина Боржник … 2 борги · закрито 13.12 Сплачено». |
| The close | 3 500 counted | «Мало бути 3 500,00 грн» — the first count's 1 000 and both payments — «Збіглося до копійки». |

The page's console logged no errors.

## The runs before

- **First run:** everything the app was asked held, but the script's
  database check named a table `credit` (it is `customer_credit`), and it
  closed the drawer on the same business day as the first count without
  moving that count back: a first count marks the drawer closed that day
  (`cash/Cash.tsx`, `isDue`), so «Закрити касу» was not offered.
- **Second run:** the script's fix did not apply (the edit stopped on a
  line it did not find); the same script ran again, with the same two
  misses.

## What it shows

- **Two debts are paid as two payments,** chosen one at a time; the last
  asks nothing. Paid off, the buyer leaves «Винні зараз» for «Сплачені»,
  and the cash is the drawer's.

## Not rehearsed

- **A part of each debt** paid, both left open: the same choice; not run.
  Run on 2026-12-15: «Внесок» asked which debt both times, each part was
  its own debt's, and «Покупці» kept her on one row with what was left
  ([report](two-debts-part-each-rehearsal-2026-12-15-report.md)).
- **A phone in Telegram:** Chromium pages, as before; there «Внесок» is
  Telegram's own button.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
