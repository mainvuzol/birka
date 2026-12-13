# «Клієнт забрав» by card, transfer and advance transfer, and in parts by a buyer who already owes — rehearsed 2026-12-12

Baseline: `80c8430` (main, PR #280).
Status: rehearsed on a laptop, in Docker, on real pages of the app, on the
morning of 2026-12-12. All 9 checks of the second run held. The first run's
one check that did not hold was the script's (below). The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-collect-other-ways/rehearsal.md),
[the first run](../../output/verification/2026-12-12-collect-other-ways/first-run.md),
with the script beside them. Branch: `docs/rehearsals-pairs-1212b`.

## Why this was next

The run of 2026-12-12 before it
([report](kept-collect-paid-rehearsal-2026-12-12-report.md)) collected in
cash and in parts with cash. It listed as not rehearsed the ways that reach
neither the drawer nor «Покупці», parts paid by card, and a buyer who
already owes. The user chose this pair on 2026-12-12 with three more.

## How

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The 2026-12-12
collect script is loaded for its people, goods, the order's card and the
drawer's count. Nothing is kept or taken back: that path was rehearsed the
same night, and the way pressed does not change it.

What the code says (`cash/service.py`, `OTHER_WAYS`): only cash is counted
in the drawer; card, transfer, advance transfer and cash on delivery are
shown beside the close, not counted. The sheet's third way is «Переказ
наперед»; the last report called it «Оплачено переказом заздалегідь».

1. **Installed at main and used through the API:** five orders of `MAIN`
   by «Нова пошта», all sent and arrived. They are C, Лоран бежевий XL,
   1 900; D, Марсель 48, 2 300; E, Марсель 50, 2 100; F, Лоран шоколад L,
   1 700; and G, Лоран бежевий M, 1 500.
2. **The drawer.** Оксана makes `MAIN`'s first count on her page, 300. It
   is moved one business day back in the database: the one thing staged,
   as in the drawer rehearsals.
3. **Галина's first debt.** After the count, order C is collected through
   the API in parts: Галина, her number, 1 000 now in cash.
4. **Case A, on the network.** Ніна presses «Клієнт забрав» and «Картка»
   on D, then «Переказ» on E. Оксана presses «Переказ наперед» on F.
5. **Case B, on the network.** Оксана opens G's «Клієнт забрав» and turns
   «Оплата частинами» on. She types Галина and her number, then 500 now,
   and presses «Картка».
6. **The close.** Оксана closes `MAIN`'s drawer: 1 300 counted.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | First count 300; C in parts, 1 000 in cash. | «Перший підрахунок записано». «Покупці»: Галина owes 900, one debt. D–G arrived. |
| A, three ways | «Картка» on D, «Переказ» on E, «Переказ наперед» on F. | Each sheet answered and closed. D, E and F are `COLLECTED`. Their sales: `CARD` 2 300, `TRANSFER` 2 100, `PREPAID_TRANSFER` 1 700. «Покупці» as before. |
| B, the number | Галина's number typed in G's sheet. | The sheet says «За номером уже винні 900,00 грн» before the part is typed. |
| B, in parts by card | 500 now, «Картка». | G is `COLLECTED`, its sale `CARD`, 1 500. «Покупці»: Галина owes 1 900, two debts, on one row. |
| The close | 1 300 counted. | Expected 1 300: the first count's 300 and Галина's 1 000 in cash. Nothing short or over, no reason asked. Beside it: card 2 800 (D's 2 300 and G's 500 now), transfer 2 100, advance transfer 1 700. |

Оксана's close page shows «Картка звірте з чеком терміналу 2 800,00 грн»
and «Переказ 2 100,00 грн». The advance transfer is in the owner's reading
of the close only (`prepaid_transfer` is read by whoever sees the money,
`cash/read.py`). The pages' consoles were clean.

## The first run

Order C was collected through the API before Оксана's first count. A close
sums the money recorded since the close before it (`period_sums`, by the
close's number), so that 1 000 fell in the first count's period. On a real
drawer it would already be in the 300 counted. The close rightly expected
300, and the check, which expected 1 300, did not hold. Every other check
held. The rerun collected C after the count.

## Findings

None. What the run shows:
- **Card, transfer and advance transfer reach neither the drawer nor
  «Покупці».** Each is recorded with its way and shown beside the close,
  not counted.
- **A part paid now by card leaves the drawer untouched**, and the rest is
  owed as with cash.
- **A buyer who already owes is told by number**: «За номером уже винні
  900,00 грн» in the sheet. The new debt adds to the old on her one row:
  1 900, two debts.

## Not rehearsed

- **These ways kept across going back:** the kept path is the same for
  every way; cash and parts were rehearsed across it the same night.
- **The buyer's two debts paid off together** in «Покупці»: not run.
  Run on 2026-12-13: one after the other from her card, «На який борг
  вносить?» first, then the one left; she went under «Сплачені» ([report](two-debts-card-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
