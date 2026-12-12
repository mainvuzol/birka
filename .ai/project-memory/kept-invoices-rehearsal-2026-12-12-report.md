# Two suppliers' invoices kept on phones across going back whole, one on a supplier made since the night — rehearsed 2026-12-12

Baseline: `1f6ef6f` (main, PR #281).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
afternoon of 2026-12-12. All 9 checks of the third run held. The two runs
before it stopped on the script, or on one check the script expected wrongly
(below). The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-invoices/rehearsal.md),
with the [first](../../output/verification/2026-12-12-kept-invoices/first-run.md)
and [second](../../output/verification/2026-12-12-kept-invoices/second-run.md)
runs and the script beside it. Branch: `docs/rehearsals-pairs-1212c`.

## Why this was next

The morning's run ([report](kept-correction-expense-rehearsal-2026-12-12-report.md))
ran an expense in place of a supplier's invoice. It listed an invoice kept
across going back as not rehearsed. Returns to a supplier were rehearsed
that way on 2026-12-07 ([report](kept-work-rest-rehearsal-2026-12-07-report.md));
invoices were not. The user chose this pair second on 2026-12-12, after
PR #281.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The morning's
correction-and-expense script is loaded for its install, phones, night and
going back.

1. **Installed at main, used through the API.** The owner adds the supplier
   «Зоря» to MAIN. The night is taken and collected.
2. **After the night** the owner adds «Фортуна». Two managers of MAIN each
   record an invoice on their page with no network, through «Гроші» › «Ви
   винні постачальникам» › «Накладні магазину …» › «Записати накладну»:
   - Лариса: «Фортуна», 4 000, «накладна № 12»: kept;
   - Олена: «Зоря», 3 000, «накладна № 31»: kept.
3. **Going back whole** to the night, by the server runbook's block as
   printed (13.6 s). «Фортуна» is lost with the day.
4. **Each page back on the network.** A supplier's kept operations are
   checked at their button alone (G11), so each page sent nothing by itself
   until «Перевірити результат накладної» was pressed, as its words ask.

## What held

| Part | What was done | What held |
|---|---|---|
| The night | «Зоря» added | The night holds «Зоря», no «Фортуна», no invoice. |
| Kept | Both invoices with no network | «Накладну ще не підтверджено» on both pages; the server holds «Фортуна» and neither invoice. |
| Going back | The block as printed | The night's state: «Зоря» alone, no invoice. |
| F, on «Фортуна» | Лариса's page back on the network; nothing sent by itself; her press | Sent once and refused: 404, the supplier unknown, after the command's lookup; nothing recorded. Her phone lets it go and keeps nothing. Its words are «Не вдалося виконати операцію. Спробуйте ще раз.» alone, on an empty «Нова накладна». |
| Z, on «Зоря» | Олена's page back on the network; nothing sent by itself; her press | Sent once and recorded once: «Накладну записано один раз», «Накладну «Зоря» на 3 000,00 грн записано. Залишок 3 000,00 грн.». Her phone keeps nothing. |

## The runs before

- **The first** looked for «Накладні» in a manager's «Ще». A manager reaches
  them from «Гроші» › «Ви винні постачальникам», as the morning's
  blocked-store run did.
- **The second** held every check of the app but one, which was the
  script's own expectation. It expected «Накладну не записано…», as the
  morning's correction says «Коригування не записано…». The page said only
  the generic words.

## Findings

1. **An invoice on a supplier made after the night is let go once its
   check is pressed, but its words never say it was not recorded.** The
   server looks the command up first and refuses with `recorded: false`
   (`modules/suppliers/invoices.py`, `nothing_recorded`), so the phone lets
   it go, as № 93's (б) wants. The page then says «Не вдалося виконати
   операцію. Спробуйте ще раз.», on the empty form, the supplier gone.
   Trying again cannot work. A return to a supplier says the same
   (2026-12-07, finding 4). The words for «the thing it was on is gone» are
   the owner's, with № 93. Its text and developer row now name the invoice
   too; nothing was changed.

## Not rehearsed

- **A payment, set-off or write-off** kept on an invoice made since the
  night: not run. A payment, that evening: it waits on its phone
  ([report](kept-payments-rehearsal-2026-12-12-report.md)).
- **An invoice kept with something paid at once** (`paid_now`): only
  nothing paid was run. Run that evening on a supplier the night holds:
  recorded once, with its part paid
  ([report](two-leftovers-rehearsal-2026-12-12-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
