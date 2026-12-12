# A blocked store: a delivery and a correction kept there — rehearsed 2026-12-12

Baseline: `3de95b8` (main, PR #284).
Status: rehearsed on a laptop, in Docker, on real pages of the app, late in
the evening of 2026-12-12. All 11 checks held on the first run. The app's
code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-blocked-delivery-correction/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212f`.

## Why this was next

The blocked store's order-step run that evening
([report](blocked-order-step-rehearsal-2026-12-12-report.md)) held a kept
«Відправлено» at a blocked SECOND, as a sale and a return had been held
([report](blocked-store-more-rehearsal-2026-12-12-report.md)). It listed a
delivery and a correction kept there as not rehearsed. The user chose this
pair second on 2026-12-12, after PR #284.

A refusal for a store that does not trade comes before any lookup
(`authz/scope.py`, `STORE_NOT_TRADING`), saying nothing of what was
recorded, so both were expected to be held as the others were.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The order-step script
of that evening is loaded for its install, people, phones and the block;
the delivery's and the correction's screens are the 2026-12-07 kept-work
script's.

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   takes two Марсель 48 into SECOND's own warehouse.
2. **Kept.** With no network:
   - Зоряна, a seller of SECOND alone, records a delivery of two more
     Марсель 48 into it («Прийшов товар», «Записати прихід · 2 шт.»);
   - Ліна writes one off as lost (the model's «Виправити залишок», 48 in
     SECOND's own warehouse, «Втрачено», «Записати · −1 шт.»).

   The owner blocks SECOND, «Перевірка в магазині у ТЦ».
3. **Back on the network.** Each page, then each app opened again.
4. **SECOND trades again** («Перевірку закінчено»). Each app is opened in
   SECOND.

## What held

| Part | What was done | What held |
|---|---|---|
| Goods | Ліна, through the API | Two Марсель 48 in SECOND's own warehouse; SECOND has one delivery, no correction. |
| Kept | The delivery and the correction with no network | «Приймання ще не підтверджено» on Зоряна's page, «Коригування ще не підтверджено» on Ліна's; the server holds neither. |
| Block | The owner, with a reason | SECOND `BLOCKED`. |
| Back on the network | Each page | Each sent once and refused (403): nothing recorded, two there still. Each phone keeps its own and says «Магазин заблоковано власником: операції в ньому зупинено.». |
| Opened again | Each app | SECOND's plate: «Магазин заблоковано власником з 12.12.2026», «Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.», «Спробувати ще раз»; no sections. Each still kept. |
| Trades again | Each app opened in SECOND | Each sends its own once by itself: «Приймання записано один раз» on Зоряна's, «Коригування записано один раз», «Облік 4 → 3» on Ліна's. Three there; SECOND has two deliveries and one correction; the phones keep nothing. |

The pages' consoles logged only their requests with no network and the
refusals (403) while SECOND was blocked.

## Findings

None. What the run shows:
- **A blocked store holds a kept delivery and a kept correction as it holds
  a sale, a return and an order's step,** and sends each once when the
  store trades again: five kinds now, each held, none lost.
- **The correction is applied to the balance as it stands when it is
  sent:** Ліна's −1 went on after Зоряна's +2 (4 → 3), though she wrote it
  when two were there. A correction says how many are lost, not what the
  balance should be, so nothing is counted wrong.

## Not rehearsed

- **A stocktake's count kept at a blocked store:** not run. Run past
  midnight: held, then recorded once; a drawer's close kept there with it
  was held, then too late
  ([report](blocked-counts-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
