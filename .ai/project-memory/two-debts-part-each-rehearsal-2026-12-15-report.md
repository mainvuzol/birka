# A part of each of a buyer's two debts paid from her card in «Покупці», both left open — rehearsed 2026-12-15

Baseline: `25a1291` (main, PR #298).
Status: rehearsed on a laptop, in Docker, on real pages of the app, on the
evening of 2026-12-15. All 8 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-15-two-debts-part-each/rehearsal.md)
and the script beside it.

## Why this was next

A run of 2026-12-13 paid off a buyer's two debts one after the other from
her card ([report](two-debts-card-rehearsal-2026-12-13-report.md), «Not
rehearsed»: a part of each debt paid, both left open). There the second
«Внесок» had one debt left and asked nothing. With both still open it
should ask again. The rules: the card's «Внесок», with more than one debt,
asks «На який борг вносить?» first, nothing chosen; with one, it is that
debt's payment (owner decision, 2026-10-01; `credits/Customer.tsx`); each
payment is of one debt; «Покупці» adds a buyer's debts up on one row and
shows one status at a time, «Винні зараз · Сплачені · Списані» (owner
decision, 2026-11-01, В2 (а)); a debt's payment in cash is the drawer's
(G7). The user picked the next rehearsal pair after PRs #297 and #298 were
merged.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of
2026-12-13 is loaded for the install, people, phones, the drawer and the
card's «Внесок».

1. **Installed at main.** Through the API, the owner sells on credit at
   MAIN to Ірина Боржник twice: «Лоран шоколад» L, 2 000, 500 paid now;
   «Лоран бежевий» M, 1 800, 800 paid now. Оксана makes MAIN's first count,
   1 000, moved a business day back.
2. **Her card.** Оксана, «Ще» › «Покупці», Ірина's row: «Внесок»; the
   «Лоран шоколад» debt, 600 in cash; back on her card, «Внесок» again; the
   «Лоран бежевий» debt, 400 in cash.
3. **«Покупці»** under «Винні зараз», then «Сплачені».
4. **The close.** Оксана counts 2 000.

## What held

| Part | What was done | What held |
|---|---|---|
| Her card | — | «Винні 2 500,00 грн»: «Лоран бежевий … 1 000,00 грн», «Лоран шоколад … 1 500,00 грн». |
| «Внесок» on her card | Pressed | «На який борг вносить?», both debts, nothing chosen. |
| The first | «Лоран шоколад», 600, «Готівка» | «Внесок 600,00 грн прийнято готівкою. Залишок боргу 900,00 грн.», «Усього винні магазину «Магазин на Ринку» 1 900,00 грн». |
| The second | «Внесок» on her card again | **Asked again**, both debts offered: «Лоран бежевий … 1 000,00 грн», «Лоран шоколад … 900,00 грн». «Лоран бежевий», 400, «Готівка»: «Залишок боргу 600,00 грн.», «Усього винні … 1 500,00 грн». Two payments, one each (201). |
| As recorded | — | Each debt paid by its own payment, both still open: 900 and 600 owed. Her card's history names each payment's goods. |
| «Покупці» after | «Винні зараз», «Сплачені» | «Винні 1 500,00 грн · 1 покупець · 2 борги»; Ірина's row, «2 борги», 1 500. Under «Сплачені»: «Сплачених боргів тут немає.» |
| The close | 2 000 counted | «Мало бути 2 000,00 грн» — the first count's 1 000 and both parts — «Збіглося до копійки». |

The page's console logged no errors.

## What it shows

- **«Внесок» asks which debt every time more than one is open.** Nothing is
  chosen for the seller, and nothing is spread between the debts: each
  payment is of the one debt picked.
- **A part paid leaves the debt open, and the buyer's row adds up what is
  left** of both, one row, «2 борги».

## Not rehearsed

- **A part of one debt by card and of the other in cash:** the same choice
  and the same payment screen; only cash was run. Run on 2026-12-16: each
  part went in its own way, the close expected the cash alone and named
  the card's sum for the terminal
  ([report](two-debts-card-and-cash-rehearsal-2026-12-16-report.md)).
- **A phone in Telegram:** Chromium pages, as before; there «Внесок» is
  Telegram's own button.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
