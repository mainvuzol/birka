# A set-off of a return made since, on an invoice the night holds, kept across going back whole; the owner's «Сьогодні» while her write-off waits — rehearsed 2026-12-12

Baseline: `3de95b8` (main, PR #284).
Status: rehearsed on a laptop, in Docker, on real pages of the app, late in
the evening of 2026-12-12. All 11 checks of the first run held. The app's
code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-set-off-later-return/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212f`.

## Why this was next

The set-off and write-off run that evening
([report](kept-set-off-write-off-rehearsal-2026-12-12-report.md)) found both
waiting on their phones when their invoice was made since the backup, and
listed two things as not rehearsed:
- a set-off on an invoice the night holds, of a return made since;
- the owner's own «Сьогодні» while her write-off waits.

The user chose this pair first on 2026-12-12, after PR #284.

A set-off finds its invoice, then its command's lookup finds nothing, and
only then is the return looked up (`suppliers/invoices.py`, `set_off`). So its
«Unknown return to a supplier» is said inside `nothing_recorded`, and the
phone was expected to let it go. What it says was not known.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The set-off and
write-off script of that evening is loaded for its install, people, phones,
night, going back, the invoice's card and its two sheets.

1. **Installed at main, used through the API.** The owner adds «Зоря» and
   «Фортуна» to MAIN and records an invoice of 3 000 on «Зоря» («накладна
   № 41»). A night; the owner's computer collects it.
2. **After the night.** The owner returns two of «Лоран шоколад» L from
   «Спільний склад» to «Зоря» and records an invoice of 2 000 on «Фортуна»
   («накладна № 42»). Each invoice is opened on «Накладні», its card, «Дії з
   накладною»:
   - **S.** Олена, a manager of MAIN: «Зарахувати повернення», the return
     made since chosen, 1 000 counted; «Зарахувати 1 000,00 грн» pressed
     with no network.
   - **W.** The owner, on her phone: «Списати залишок», «Постачальник
     пробачив борг»; «Так, списати 2 000,00 грн» pressed with no network.
3. **Going back whole** to the night by the server runbook's block as
   printed (14.0 s): the return and «Фортуна»'s invoice are lost; «Зоря»'s
   invoice stays.
4. **Each page back on the network.** Each check is pressed, as its words
   ask (a supplier's kept operations are checked by their button alone).
   The owner then taps «Гроші» on her section bar, which the invoice's card
   shows, and the bar is read.

## What held

| Part | What was done | What held |
|---|---|---|
| Night | Collected | «Зоря»'s invoice, open, 3 000; no return. |
| Kept | S and W with no network | «Залік ще не підтверджено» on Олена's page, «Списання ще не підтверджено» on the owner's. The server holds the return and both invoices, and neither entry. |
| Going back | The block as printed | The night's state: «Зоря»'s invoice, no return. |
| S | Her press | Sent once and refused (404, the return unknown): nothing recorded; «Зоря»'s invoice still owes 3 000. Her phone lets it go and keeps nothing. It says «Не вдалося виконати операцію. Спробуйте ще раз.» alone, over «Зоря»'s card: «Винні 3 000,00 грн», «Оплат і заліків ще не було.» Nothing is said of the return or the 1 000. |
| W | Her press | Sent once and refused (404, the invoice unknown): nothing recorded. Her phone keeps it and waits, «Списання ще не підтверджено». |
| W, meanwhile | «Гроші» on her bar | Her bar: «Сьогодні», «Продаж» and «Замовлення» unavailable; «Гроші» and «Ще» open. Still kept. |

The pages' consoles logged only their requests with no network and the
refusals (404).

## Findings

None that needed fixing. What the run shows:
- **A set-off of a return made since the backup is let go, saying only
  «Не вдалося виконати операцію. Спробуйте ще раз.»**, though its invoice
  is still there. This is the same way as an invoice on a supplier made
  since ([report](kept-invoices-rehearsal-2026-12-12-report.md)), and with a
  part paid at once
  ([report](two-more-leftovers-rehearsal-2026-12-12-report.md)). The card
  read again shows the invoice still owing all of it. The words do not say
  the set-off was not recorded, nor that its return is gone. Trying again
  cannot record it: the server no longer has the return. Owner pack № 93
  names it.
- **While the owner's write-off waits, her «Сьогодні», «Продаж» and
  «Замовлення» are unavailable,** as a manager's are while a set-off waits.
  The owner is held the same way as her people.

## Not rehearsed

- **A set-off of a return made since, on an invoice also made since:** the
  invoice is looked up first and is unknown (404 before the command's
  lookup), so it waits, as the evening's set-off did; nothing new to run.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
