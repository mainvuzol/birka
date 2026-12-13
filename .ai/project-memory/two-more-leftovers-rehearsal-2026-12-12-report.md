# An order's return from two warehouses, and an invoice with a part paid at once on a supplier made since, kept across going back whole — rehearsed 2026-12-12

Baseline: `8ed6994` (main, PR #283).
Status: rehearsed on a laptop, in Docker, on real pages of the app, late in
the evening of 2026-12-12. All 9 checks of the second run held. The first
stopped on the script before the night (below). The app's code is main's,
unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-two-more-leftovers/rehearsal.md),
with [the first run](../../output/verification/2026-12-12-two-more-leftovers/first-run.md)
and the script beside them. Branch: `docs/rehearsals-pairs-1212e`.

## Why this was next

Two leftovers of the runs that day, the user's fourth pick on 2026-12-12
after PR #283 («pick two» of three):
- **A return of an order whose goods came from two warehouses**
  ([report](kept-returns-rehearsal-2026-12-12-report.md), «Not
  rehearsed»): each line goes back to its own; one warehouse had been run.
- **An invoice with a part paid at once, on a supplier made since the
  night** ([report](two-leftovers-rehearsal-2026-12-12-report.md), «Not
  rehearsed»): it would be let go as one with nothing paid is; what its
  words say of the money paid was not known.

The third, the stocktake left open finished by another manager of SECOND,
is close to what the owner did on 2026-12-04, and was left.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The two leftovers'
script of that evening is loaded for its install, people, phones, night,
going back and the invoice with a part paid; an order's card and its return
are the order steps' and returns' steps, copied.

Only SECOND reaches two warehouses here: «Спільний склад» and its own.

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   takes two Марсель 50 into SECOND's own warehouse and makes order E of
   SECOND by Нова пошта: a Марсель 48 from «Спільний склад» (2 400) and a
   Марсель 50 from its own (2 500). She sends it. The owner adds «Зоря» to
   MAIN. A night; the owner's computer collects it.
2. **After the night.** The owner adds «Фортуна». With no network:
   - **R.** Тетяна, a seller of SECOND: order E's card, «Товар повернувся
     на склад», «Клієнт відмовився на пошті: обидва не підійшли», the tick
     that the goods are in hand, «Прийняти повернення».
   - **P.** Лариса, a manager of MAIN: «Записати накладну», «Фортуна»,
     4 000, «Сплачено одразу, грн» 1 000, «накладна № 12».
3. **Going back whole** to the night by the server runbook's block as
   printed (13.9 s): «Фортуна» is lost; order E is sent, as the night has
   it.
4. **Each page back on the network.** An order's kept steps are sent again
   by the page itself; Лариса's check is pressed, as its words ask.

## What held

| Part | What was done | What held |
|---|---|---|
| Night | Collected | Order E sent; Марсель 48 in «Спільний склад»: 3; Марсель 50 in SECOND's own: 1. «Зоря», no invoice. |
| Kept | R and P with no network | «Операцію «Прийняти повернення» ще не підтверджено» on Тетяна's page; its card says the 50 «Повернеться на склад «Власний склад другого магазину»». «Накладну ще не підтверджено» on Лариса's. The server holds neither. |
| Going back | The block as printed | The night's state: order E sent, no «Фортуна», no invoice. |
| R | Back on the network | Sent once and recorded: order E `RETURNED`; the 48 back in «Спільний склад» (3 → 4), the 50 back in SECOND's own (1 → 2), each where it was sent from; her reason kept as she wrote it. «Операцію «Прийняти повернення» записано один раз»; her phone keeps nothing. |
| P | Her press | Sent once and refused (404): nothing recorded, nor its 1 000. Her phone lets it go and keeps nothing. It says «Не вдалося виконати операцію. Спробуйте ще раз.» over an empty «Нова накладна»; nothing of the 4 000 or the 1 000 paid. |

The pages' consoles logged only their requests with no network and the
refusal (404).

## Findings

None that needed fixing. What the run shows:
- **A return of an order from two warehouses, kept across going back, puts
  each line back where it was sent from,** once.
- **An invoice with a part paid at once, on a supplier made since, is let
  go as one with nothing paid is,** with the same words alone. They say
  neither that the invoice was not recorded nor that the 1 000 paid was
  not either; the form it leaves is empty. (Money paid at once is part of
  the invoice's record; it does not touch the drawer.) Owner pack № 93
  names it with the invoice's words, for the owner's answer there.

## The first run

It stopped before the night, on the script: it read order E's status
through the owner, and the owner may not read an order with a line from
SECOND's own warehouse (403 `PRIVATE_WAREHOUSE`, as she may not take goods
into it either). The order had been made and sent. The second run reads its
status from the database.

## Not rehearsed

- **The stocktake left open after the role change, finished by another
  manager of SECOND:** left, as above. Run on 2026-12-13 ([report](stocktake-other-manager-rehearsal-2026-12-13-report.md)).
- **A return of part of such an order:** a return takes the whole order
  back; nothing to run.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
