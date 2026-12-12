# «Прибув на пошту» and «Клієнт забрав» kept on phones across going back whole — rehearsed 2026-12-11

Baseline: `6ed6347` (main, PR #277).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in one
run on the evening of 2026-12-11. All 8 checks held. The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-11-kept-order-steps/rehearsal.md),
with its script beside it. Branch: `docs/rehearsals-pairs-1211`.

## Why this was next

The kept-work runs of 2026-12-07 and 2026-12-10
([report](kept-work-rest-rehearsal-2026-12-07-report.md),
[report](kept-stale-cancel-rehearsal-2026-12-10-report.md)) took an
order's «Відправлено» and «Скасувати замовлення» across going back. They
listed the other steps as not rehearsed: «Прибув на пошту», «Клієнт
забрав» and «Повернено на склад». The user chose this pair on 2026-12-11
with three more. The return to the warehouse is left for a pair of its
own, as checks are added two at a time.

## How

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. Another
rehearsal ran in `birka-edge-check` at the same time; this one stayed out
of its project, ports and volumes. The 2026-12-07 kept-work script is
loaded for its people, goods, screens and checks, with the two steps
added as kinds of it: kept in the order's `pending` journal, sent to
`/api/v1/orders/{id}/arrive` and `/collect`.

The phones are pages of the app in a headless Chromium, a Pixel 7's
screen in Kyiv's time, each with its own storage, opened without a
Telegram version. «Never sent»: the phone had no network when the button
was pressed.

1. **Installed at main and used through the API:** the 2026-12-07
   script's people and goods. Two orders of `MAIN` by «Нова пошта»: B,
   Марсель 48, sent; C, Лоран бежевий XL, 1 900, sent and arrived. A
   night, collected by the owner's computer.
2. **Kept, never sent:** Ніна opens «Замовлення» › «Відправлено», order
   B's card, and presses «Прибув на пошту». Оксана opens «Прибув на
   пошту», order C's card, «Клієнт забрав», and presses «Накладений
   платіж».
3. **Going back whole on the same server** to the night, at main's code,
   the server runbook's block as printed. Nothing changed since the night
   but the two kept steps, so nothing was listed at its `# here` lines.
4. **Each page back on the network**, left open.

## What held

| Part | What was done | What held |
|---|---|---|
| Kept | Ніна's «Прибув на пошту» on order B; Оксана's «Клієнт забрав», «Накладений платіж», on order C; neither phone has a network. | Each page says it is kept: «Операцію «Прибув на пошту» ще не підтверджено», «Операцію «Клієнт забрав» ще не підтверджено». The server holds neither: B sent, C arrived. |
| Going back whole | The block, as printed. | The API runs main; the server holds the night's state. |
| A, «Прибув на пошту» | Ніна's page back on the network. | It sends the step once (200). Order B is `ARRIVED`; her phone keeps nothing; no order, sale or close added or lost. Her page shows order B's card. |
| B, «Клієнт забрав» | Оксана's page back on the network. | It sends the step once (200). Order C is `COLLECTED`, and its sale is recorded once: 1 900, `CARRIER_COD`. Her phone keeps nothing; her page says «Продаж записано один раз». |

Each page logged its requests while it had no network
(`ERR_INTERNET_DISCONNECTED`); nothing else.

## Findings

None. What the run shows:
- **An order's step kept across going back whole is sent once** when the
  page is back on the network, against the order as the night holds it.
  Together with the runs of 2026-12-07 and 2026-12-10, four of an order's
  five steps have been: «Відправлено», «Скасувати замовлення», «Прибув на
  пошту» and «Клієнт забрав».
- **«Клієнт забрав» kept records its sale once**, with the way it was
  paid, and the page says «Продаж записано один раз».

## Not rehearsed

- **«Повернено на склад»** («Прийняти повернення», with its reason)
  across going back: the pair after this one. Rehearsed on 2026-12-12
  ([report](kept-returns-rehearsal-2026-12-12-report.md)).
- **«Клієнт забрав» paid at the counter or in parts:** cash, card or a
  debt would also reach the drawer or «Покупці»; «Накладений платіж» was
  run. Cash and in parts rehearsed on 2026-12-12
  ([report](kept-collect-paid-rehearsal-2026-12-12-report.md)).
- **A step kept on an order the night does not hold yet:** owner pack
  № 93, rehearsed on 2026-12-07.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
