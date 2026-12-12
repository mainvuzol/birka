# «Повернено на склад» kept on phones across going back whole — rehearsed 2026-12-12

Baseline: `8f92bf3` (main, PR #279).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
night of 2026-12-12. All 8 checks of the second run held. The first run
stopped before its pair, on the script's own locator for the reason's
field (its label holds the hint under it); its log was not kept. The app's
code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-returns/rehearsal.md),
with its script beside it. Branch: `docs/rehearsals-pairs-1212`.

## Why this was next

The kept-work run of 2026-12-11
([report](kept-order-steps-rehearsal-2026-12-11-report.md)) took
«Прибув на пошту» and «Клієнт забрав» across going back, and left the last
step of an order, «Повернено на склад», for a pair of its own. The user
chose it on 2026-12-12 with three more.

## How

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The
2026-12-07 kept-work script is
loaded for its people, goods, screens and checks, with the return added as
a kind of it: kept in the order's `pending` journal, sent to
`/api/v1/orders/{id}/return`.

The phones are pages of the app in a headless Chromium, a Pixel 7's
screen in Kyiv's time, each with its own storage, opened without a
Telegram version. «Never sent»: the phone had no network when the button
was pressed.

1. **Installed at main and used through the API:** the 2026-12-07
   script's people and goods. Two orders of `MAIN` by «Нова пошта», their
   goods from «Спільний склад»: B, Марсель 48, sent; C, Лоран бежевий XL,
   sent and arrived. A night, collected by the owner's computer.
2. **Kept, never sent.** Ніна opens «Замовлення» › «Відправлено», order
   B's card, «Товар повернувся на склад». She writes why, «Клієнт
   відмовився на пошті: не підійшов розмір», ticks «Усі товари фізично
   отримані на складах відправлення» and presses «Прийняти повернення».
   Оксана does the same from «Прибув на пошту» on order C: «Не забрали з
   відділення за сім днів».
3. **Going back whole on the same server** to the night, at main's code,
   the server runbook's block as printed. Nothing changed since the night
   but the two kept returns, so nothing was listed at its `# here` lines.
4. **Each page back on the network**, left open.

## What held

| Part | What was done | What held |
|---|---|---|
| Kept | Ніна's return of order B, on its way; Оксана's of order C, at the post office; neither phone has a network. | Each page says «Операцію «Прийняти повернення» ще не підтверджено». The server holds neither: B sent, C arrived; Марсель 48 3 and Лоран бежевий XL 11 in «Спільний склад». |
| Going back whole | The block, as printed. | The archive's SHA-256 matched; the API runs main; the server holds the night's state. |
| A, on its way | Ніна's page back on the network. | It sends the return once (200). Order B is `RETURNED`; Марсель 48 back in «Спільний склад», 3 → 4; her reason kept as she wrote it. Her phone keeps nothing; no order, sale or close added or lost. |
| B, at the post office | Оксана's page back on the network. | It sends the return once (200). Order C is `RETURNED`; Лоран бежевий XL back, 11 → 12; her reason kept as she wrote it. Her phone keeps nothing; no order, sale or close added or lost. |

Each page logged its requests while it had no network
(`ERR_INTERNET_DISCONNECTED`); nothing else.

## Findings

None. What the run shows:
- **A return kept across going back whole is sent once** when the page is
  back on the network, against the order as the night holds it, sent or
  arrived. The goods come back to the warehouse they left, once, and the
  reason typed offline is the one the server keeps.
- With the runs of 2026-12-07, 2026-12-10 and 2026-12-11, **all five of
  an order's steps** have now been kept across going back: «Відправлено»,
  «Скасувати замовлення», «Прибув на пошту», «Клієнт забрав» and
  «Повернено на склад».

## Not rehearsed

- **A return of an order with goods from two warehouses:** each line goes
  back to its own; one warehouse was run. Run later that evening: each line
  back where it was sent from, once
  ([report](two-more-leftovers-rehearsal-2026-12-12-report.md)).
- **A return kept on an order the night does not hold yet:** as owner pack
  № 93 for the other steps (2026-12-07).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
