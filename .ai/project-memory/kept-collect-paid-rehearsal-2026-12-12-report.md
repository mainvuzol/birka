# «Клієнт забрав» paid in cash and in parts, kept on phones across going back whole — rehearsed 2026-12-12

Baseline: `8f92bf3` (main, PR #279).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in one
run in the night of 2026-12-12, before 06:00. All 10 checks held. The
app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-collect-paid/rehearsal.md),
with its script beside it. Branch: `docs/rehearsals-pairs-1212`.

## Why this was next

The run of 2026-12-11
([report](kept-order-steps-rehearsal-2026-12-11-report.md)) kept
«Клієнт забрав» paid by «Накладений платіж», which reaches neither the
drawer nor «Покупці». It listed as not rehearsed the ways that do: cash at
the counter, and in parts, as a debt. The user chose this pair on
2026-12-12 with three more.

## How

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. Another
rehearsal ran in `birka-restore-check` at the same time; this one stayed
out of its project, ports and volumes. The 2026-12-07 kept-work script is
loaded for its people, goods, screens and checks; «Клієнт забрав» as the
2026-12-11 run added it.

What the code says: only the cash given now goes into the drawer; a
collection paid in parts records the rest as the buyer's debt, read under
«Покупці».

1. **Installed at main and used through the API:** two orders of `MAIN`
   by «Нова пошта», both sent and arrived: B, Марсель 48, 2 300; C, Лоран
   бежевий XL, 1 900.
2. **The drawer before the night.** Оксана makes `MAIN`'s first count on
   her page, 300. It is moved one business day back in the database: the
   one thing staged, as in the drawer rehearsals, so that tonight's close
   is not the day's second. A night, collected by the owner's computer.
3. **Kept, never sent.** Ніна opens order B's card, «Клієнт забрав», and
   presses «Готівка». Оксана opens order C's, «Клієнт забрав», turns
   «Оплата частинами» on — Галина, her number, 1 000 now — and presses
   «Готівка».
4. **Going back whole on the same server** to the night, at main's code,
   the server runbook's block as printed; nothing to list at its `# here`
   lines.
5. **Each page back on the network**, left open; then Оксана closes
   `MAIN`'s drawer on her page.

## What held

| Part | What was done | What held |
|---|---|---|
| Before the night | `MAIN`'s first count, 300; moved a day back. | «Перший підрахунок записано». The night holds it and both orders arrived. |
| Kept | Ніна's «Клієнт забрав» in cash on B; Оксана's in parts on C; neither phone has a network. | Each page says «Операцію «Клієнт забрав» ще не підтверджено». The server holds neither. |
| Going back whole | The block, as printed. | The archive's SHA-256 matched; the API runs main; the server holds the night's state. |
| A, in cash | Ніна's page back on the network. | It sends the step once (200). Order B is `COLLECTED`, its sale recorded once: `CASH`, 2 300. Her page says «Продаж записано один раз»; her phone keeps nothing. |
| B, in parts | Оксана's page back on the network. | It sends the step once (200). Order C is `COLLECTED`, its sale recorded once, 1 900. «Покупці» of `MAIN`: Галина owes 900, one debt. Her phone keeps nothing. |
| The drawer | Оксана closes `MAIN`'s drawer: 3 600 counted. | Expected 3 600: the first count's 300, Ніна's 2 300 and the 1 000 Галина paid now. Nothing short or over, no reason asked; «Касу закрито». |

Each page logged its requests while it had no network
(`ERR_INTERNET_DISCONNECTED`); nothing else.

## Findings

None. What the run shows:
- **«Клієнт забрав» kept in cash, or in parts, is sent once** after going
  back whole, and its money lands where a collection made on the day
  would put it: all of it in the drawer for cash; for parts, what was paid
  now in the drawer and the rest as the buyer's one debt under «Покупці».
- **The buyer typed offline is the one the server keeps:** Галина, with
  her number, one debt of 900.

## Not rehearsed

- **«Картка», «Переказ» and «Оплачено переказом заздалегідь»** (the
  sheet's «Переказ наперед»): they reach neither the drawer nor «Покупці»;
  not run. Rehearsed on 2026-12-12, on the network
  ([report](collect-other-ways-rehearsal-2026-12-12-report.md)).
- **Parts paid by card now:** the debt would be the same, the drawer
  untouched; not run. Rehearsed on 2026-12-12, the same report.
- **A collection in parts for a buyer who already owes:** her debts would
  add up; one debt was run. Rehearsed on 2026-12-12, the same report.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
