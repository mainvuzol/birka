# A blocked store: an expense and a buyer's payment kept there — rehearsed 2026-12-13

Baseline: `f1bcbd5` (main, PR #285).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 12 checks held on the second run; the first
stopped on the script, before anything was kept (kept beside it). The
app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-blocked-money/rehearsal.md),
its [first run](../../output/verification/2026-12-13-blocked-money/first-run.md),
and the script beside them. Branch: `docs/rehearsals-pairs-1212g`.

## Why this was next

By that night a blocked store had held a kept sale, return, order step,
delivery, correction and stocktake count, and a drawer's close until it
was too late ([report](blocked-counts-rehearsal-2026-12-13-report.md)), but
nothing of the drawer's money or of a debt. The user chose this pair second, after PR
#285, in the same batch.

The drawer asks whether the store trades before anything else of a
movement (`cash/service.py`). A debt's payment names the store taking the
money and is refused there by name, before any answer is replayed
(`credit/service.py`; owner decisions 2026-10-01: a debt is paid in the
store that sold while it trades, and in any store that trades while it
does not). So both were expected to be held as the other kinds were.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The blocked store's two
counts of the same night are loaded for its install, people, phones, the
block and the drawer's count; the expense is the 2026-12-12 expense's
steps, the payment the till's «Внесок» of the 2026-12-05 kept work.

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   takes two Марсель 48 into SECOND's own warehouse and sells one on credit
   to Олена Винна: 2 600, 600 paid now (a payment of its own), 2 000 owed.
   On her page Зоряна, a seller of SECOND alone, makes SECOND's first
   count, 500.
2. **Kept.** With no network:
   - Тетяна, a seller of SECOND, gives out 150 from SECOND's drawer («Каса»
     › «Видати з каси», «Витрати», «Пакети для магазину»);
   - Зоряна takes 300 from Олена at the till («Внесок», «Відкрити борг:
     Олена Винна», «Готівка»).

   The owner blocks SECOND, «Перевірка в магазині у ТЦ».
3. **Back on the network.** Each page, then each app opened again.
4. **SECOND trades again** («Перевірку закінчено»). Each app is opened in
   SECOND.

The first run (from 00:20) stopped on two slips of the script, before
anything was kept: it counted no payment of Олена's debt yet, and the 600
paid at the sale is one; and it gave the expense to Ліна, whose sections,
as a manager's, have «Гроші» and no «Каса». The second (from 00:33) starts
from one payment and gives the expense to Тетяна, as a seller gave one out
on 2026-12-12.

## What held

| Part | What was done | What held |
|---|---|---|
| Debt | Ліна, through the API | Олена owes 2 000; one payment, the 600 paid at the sale. |
| First count | Зоряна on her page | «Перший підрахунок записано», 500; no movement of the drawer. |
| Kept | The expense and the payment with no network, 00:33:41 | «Видачу ще не підтверджено» on Тетяна's page, «Внесок ще не підтверджено» on Зоряна's («Внесок 300,00 грн готівкою за «Марсель чорний чорний × 1» — сервер не відповів.»); the server holds neither. |
| Block | The owner, with a reason | SECOND `BLOCKED`. |
| Back on the network | Each page | Each sent once and refused (403): nothing recorded. Each phone keeps its own and says «Магазин заблоковано власником: операції в ньому зупинено.». |
| Opened again | Each app | SECOND's plate, «Магазин заблоковано власником з 13.12.2026»; no sections. Each still kept. |
| Trades again | Each app opened in SECOND | Each sends its own once by itself. Тетяна's: «Видачу записано один раз: Витрати, 150,00 грн.», listed under «Видано й внесено після закриття» (the first count had closed the day at 00:33). Зоряна's: «Внесок записано один раз», «Олена Винна: залишок боргу 1 700,00 грн.» One movement of 150; two payments; the phones keep nothing. |

The pages' consoles logged only their requests with no network and the
refusals (403) while SECOND was blocked.

## Findings

None. What the run shows:
- **A blocked store holds a kept expense and a kept payment of a debt as it
  holds the other kinds,** and sends each once when it trades again: eight
  kinds now, with the stocktake's count; a drawer's close is held too, but
  is too late after ten minutes.
- **The payment's refusal names the block before anything else**, though
  the debt is looked up first (`credit/service.py`): the phone keeps it
  and says the store is blocked, as for a sale.

## Not rehearsed

- **Олена's debt paid in MAIN while SECOND is blocked** (owner decisions
  2026-10-01: a debt is paid in any store that trades while the one that
  sold does not): not run. Rehearsed later that night, with the «Розмін»
  below ([report](blocked-elsewhere-rehearsal-2026-12-13-report.md)).
- **«Розмін» or money put into the drawer** kept there: the same movement,
  another way; not run. Rehearsed later that night, the same report.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
