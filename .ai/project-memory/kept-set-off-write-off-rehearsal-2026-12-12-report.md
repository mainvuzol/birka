# A set-off and a write-off kept across going back whole, each on an invoice made since — rehearsed 2026-12-12

Baseline: `8ed6994` (main, PR #283).
Status: rehearsed on a laptop, in Docker, on real pages of the app, late in
the evening of 2026-12-12. All 12 checks of the third run held. The two runs
before it stopped on the script, not the app (below). The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-set-off-write-off/rehearsal.md),
with [the first](../../output/verification/2026-12-12-kept-set-off-write-off/first-run.md)
and [the second run](../../output/verification/2026-12-12-kept-set-off-write-off/second-run.md)
and the script beside them. Branch: `docs/rehearsals-pairs-1212e`.

## Why this was next

The payments' run that evening
([report](kept-payments-rehearsal-2026-12-12-report.md)) found a payment on
an invoice made since the backup waiting on its phone, and listed a set-off
and a write-off the same way as not rehearsed. It had not read «Сьогодні»
while the payment waited either. The user chose this pair first on
2026-12-12, after PR #283.

A set-off and a write-off each look their invoice up first
(`suppliers/invoices.py`, `set_off`, `write_off`: `_locked`), before their
command's lookup, so each phone was expected to keep its own.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The payments' script of
that evening is loaded for its install, people, phones, night, going back
and the invoices' journal.

1. **Installed at main, used through the API.** The owner adds «Зоря» and
   «Фортуна» to MAIN and returns two of «Лоран шоколад» L from «Спільний
   склад» to «Зоря». A night; the owner's computer collects it.
2. **After the night.** The owner records an invoice of 3 000 on «Зоря»
   («накладна № 41») and one of 2 000 on «Фортуна» («накладна № 42»). Each
   is opened on «Накладні», its card, «Дії з накладною»:
   - **S.** Олена, a manager of MAIN: «Зарахувати повернення», the return
     chosen, 1 000 counted; «Зарахувати 1 000,00 грн» pressed with no
     network.
   - **W.** The owner, on her phone: «Списати залишок», «Постачальник
     пробачив борг»; «Так, списати 2 000,00 грн» pressed with no network.
3. **Going back whole** to the night by the server runbook's block as
   printed (14.3 s): both invoices are lost; the return stays.
4. **Each page back on the network.** Each check is pressed, as its words
   ask (a supplier's kept operations are checked by their button alone).
   Олена then taps «Гроші» on her section bar, which the invoice's card
   shows, and the bar is read on «Гроші».
   The owner's check is pressed three times more.

## What held

| Part | What was done | What held |
|---|---|---|
| Night | Collected | The return of two to «Зоря»; no invoice. |
| Kept | S and W with no network | «Залік ще не підтверджено» on Олена's page, «Списання ще не підтверджено» on the owner's. The server holds both invoices and neither entry. |
| Going back | The block as printed | The night's state: the return, no invoice. |
| S | Her press | Sent once and refused (404, the invoice unknown): nothing recorded. Her phone keeps it and waits: «Залік ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться.» |
| S, meanwhile | «Гроші» on her bar | Her bar: «Сьогодні», «Продаж» and «Замовлення» unavailable; «Гроші» and «Ще» open. Still kept. (The run's check line says «← Гроші»; the tap was on the bar's «Гроші».) |
| W | Her press | Sent once and refused (404): nothing recorded. Her phone keeps it and waits, «Списання ще не підтверджено». |
| W, checked | Three times more | Each sent and refused; still kept. From her third miss the words add «Зверніться до менеджера: нехай перевірить, чи записано.», said to the owner herself. |

The pages' consoles logged only their requests with no network and the
refusals (404).

## Findings

None that needed fixing. What the run shows:
- **A set-off and a write-off on an invoice made since the backup wait on
  their phones,** as the payment does: owner pack № 93's (а) holds for
  every operation on such an invoice. Neither can be settled from the phone;
  the owner decides, as № 93 asks.
- **While one waits, a manager's «Сьогодні», «Продаж» and «Замовлення»
  are unavailable,** as with a kept expense on a lost close
  ([report](kept-expense-close-rehearsal-2026-12-12-report.md)). The
  payment's run read none: the list «Накладні» puts the bar aside, while an
  invoice's card shows it.
- **Words, for the next review of them (not a question):** «Зверніться до
  менеджера» is said to the owner too. The payments' and «Розмін» runs
  heard it said to a manager (`keptUnconfirmed`, from three misses, whatever
  the role). Asked later that evening as owner pack № 104, with the words
  heard on a page left open after a role change
  ([role leftovers](role-leftovers-rehearsal-2026-12-12-report.md)).

## The two runs before

- **The first** stopped before anything was kept: the script tapped
  «Зарахувати повернення» while the actions sheet was still sliding in, and
  a sheet lets such a tap go (`shared/Sheet.tsx`). The second waits for it.
- **The second** held everything before Олена's bar, then stopped: it
  tapped «Сьогодні», which is unavailable while her set-off waits. The
  third reads the bar and opens «Сьогодні» only where it can be pressed.

## Not rehearsed

- **A set-off on an invoice the night holds, of a return made since:** its
  refusal for the unknown return comes after the command's lookup
  (`nothing_recorded`), so the phone would let it go; not run. Run later
  that evening: let go with «Не вдалося виконати операцію. Спробуйте ще
  раз.» alone, nothing said of the return or the sum
  ([report](kept-set-off-later-return-rehearsal-2026-12-12-report.md)).
- **The owner's own «Сьогодні» while her write-off waits:** not read. Read
  later that evening: unavailable, with «Продаж» and «Замовлення», as a
  manager's are ([report](kept-set-off-later-return-rehearsal-2026-12-12-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
