# A stocktake left open when its manager is made a seller, finished by another manager of the store — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 7 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-stocktake-other-manager/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

Two runs of 2026-12-12 left the same item: the stocktake Ліна began as a
manager of SECOND, left open when she was made a seller, finished by
another manager of SECOND
([report](two-leftovers-rehearsal-2026-12-12-report.md),
[report](two-more-leftovers-rehearsal-2026-12-12-report.md); the owner
finished one on 2026-12-04). The rules (ADR-0022; `stocktake/service.py`):
a stocktake is started by whoever may correct the warehouse's stock
(`inventory:adjust`); one is open per warehouse, and whoever starts another
while it is open joins it; a count that differs applies at once; it is
finished by whoever may count, its sums frozen. The user asked, after PR
#286 was merged, for as many items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of a role
changed mid-work, of 2026-12-12, is loaded for the install, people, phones
and the stocktake's steps.

1. **Installed at main.** Through the API, Ліна, a manager of SECOND, makes
   «Марсель чорний» and takes three of 50 and two of 52 into SECOND's own
   warehouse. Ярина is given a manager's role in SECOND too.
2. **Ліна begins** a stocktake of that warehouse on her page and counts
   Марсель 50: 2 of 3.
3. **The owner makes Ліна a seller** of SECOND
   (`scripts.people grant … --role SELLER`).
4. **Ярина** opens «Інвентаризація», that warehouse; continues, counts
   Марсель 52: 2, and finishes.
5. **The stocktake as recorded.**

## What held

| Part | What was done | What held |
|---|---|---|
| Ліна's count | Марсель 50: 2 of 3 | Recorded. |
| Ліна made a seller | — | The stocktake stays open. |
| Ярина's «Інвентаризація» | The warehouse chosen | «Триває з 02:35 · Ліна Пораховано 1 · нестача 1 шт. Продовжити»: the open one offered; «Продовжити» opened it, «Почато о 02:35 · Ліна». |
| Ярина's count and finish | Марсель 52: 2; «Завершити» | Asked: «Завершити інвентаризацію складу «Власний склад другого магазину»? НЕСТАЧА 1 шт. …»; «Інвентаризацію завершено … · Ярина Пораховано позицій: 2 Нестача 1 шт. · 1 позиція Марсель чорний чорний · 50 — −1 шт. (пораховано 2, Ліна)». |
| As recorded | — | Begun by Ліна, finished by Ярина; the counts: Ліна 2, Ярина 2; 2 positions counted, none unchecked, 1 short by one, none over. |

The pages' consoles logged no errors.

## What it shows

- **A stocktake left open by a manager made a seller is any other
  manager's of the store to finish,** as the owner's was on 2026-12-04:
  offered on the warehouse with who began it and what is counted, and
  the first manager's count stands in the result under her name.

## Not rehearsed

- **The bot's message** to the network's owners when it is finished: the
  rehearsals have no way out to Telegram.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
