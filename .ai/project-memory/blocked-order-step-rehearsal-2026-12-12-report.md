# A blocked store: an order's step kept there, and the blocked store chosen at the door — rehearsed 2026-12-12

Baseline: `8ed6994` (main, PR #283).
Status: rehearsed on a laptop, in Docker, on real pages of the app, late in
the evening of 2026-12-12. All 9 checks held on the first run. The app's
code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-blocked-order-step/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212e`.

## Why this was next

The blocked store's run that evening
([report](blocked-store-more-rehearsal-2026-12-12-report.md)) held a kept
sale and a kept return at a blocked SECOND, and listed two gaps: an order's
step kept there, and what Марко finds when he chooses the blocked store at
his door. The user chose this pair third on 2026-12-12, after PR #283.

A refusal for a store that does not trade comes before any lookup
(`authz/scope.py`, `STORE_NOT_TRADING`), saying nothing of what was
recorded, so a step was expected to be held as the sale and the return were.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The blocked store's
script of that evening is loaded for its install, people, phones and the
block; an order's card is the 2026-12-11 order steps'.

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   takes two Марсель 48 into SECOND's own warehouse and makes an order of
   one there, by Нова пошта: it waits to be sent.
2. **Kept.** Тетяна, a seller of SECOND alone, opens the order's card,
   «Відправити», and presses «Відправлено» with no network. The owner
   blocks SECOND, «Перевірка в магазині у ТЦ».
3. **Back on the network.** Тетяна's page, then her app opened again.
   Марко, a seller of both stores, opens the app and chooses SECOND at the
   door.
4. **SECOND trades again** («Перевірку закінчено»). Тетяна's app is opened
   in SECOND.

## What held

| Part | What was done | What held |
|---|---|---|
| Order | Made through the API | `READY_TO_DISPATCH`, from SECOND's own warehouse. |
| Kept | «Відправлено» with no network | «Операцію «Відправлено» ще не підтверджено» on her page; the server holds the order unsent. |
| Block | The owner, with a reason | SECOND `BLOCKED`. |
| Back on the network | Her page | Sent once and refused (403): nothing recorded. Her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.». |
| Opened again | Her app | SECOND's plate: «Магазин заблоковано власником з 12.12.2026», «Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.», «Спробувати ще раз»; no sections. The step still kept. |
| Марко's door | Opened, SECOND chosen | The door names it «Заблоковано власником з 12.12.2026». Chosen, it opens on the same plate, with «Змінити магазин» back to the door; no sections. His page sends nothing but its sign-in. |
| Trades again | Her app opened in SECOND | It sends her step once by itself: «Операцію «Відправлено» записано один раз»; the order `DISPATCHED`, by one command; her phone keeps nothing. |

Only Тетяна's page logged anything: its requests with no network and the
refusals (403) while SECOND was blocked.

## Findings

None. What the run shows:
- **A blocked store holds a kept order's step as it holds a sale and a
  return,** and sends it once when the store trades again: three kinds
  now, each held, none lost.
- **The blocked store chosen at the door opens on its plate**, the same one
  its own people see, with «Змінити магазин» for whoever has another store.
  Nothing is offered there to do.

## Not rehearsed

- **A manager's kept work at a blocked store** (a delivery, a correction):
  the same refusal before any lookup; not run. Run later that evening:
  each held and sent once when SECOND traded again
  ([report](blocked-delivery-correction-rehearsal-2026-12-12-report.md)).
- **An order of the blocked store's own warehouse taken through the other
  store**: SECOND's own warehouse is private to it; nothing to run.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
