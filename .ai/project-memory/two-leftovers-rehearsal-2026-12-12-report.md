# «Завершити» after the app is opened again as a seller, and an invoice kept with something paid at once across going back — rehearsed 2026-12-12

Baseline: `6b1642f` (main, PR #282).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
evening of 2026-12-12. All 10 checks held on the first run. The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-two-leftovers/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212d`.

## Why this was next

Two leftovers of the runs that afternoon:
- **«Завершити» after the app is opened again as a seller**
  ([report](role-leftovers-rehearsal-2026-12-12-report.md), «Not
  rehearsed»). The page left open had still offered it, and it was refused
  when pressed. A stocktake opens only for whoever may read and correct the
  stock (`App.tsx`, `canStocktake`), and a seller may not correct it; what
  her app offers once opened again was read, not assumed.
- **An invoice kept with something paid at once**
  ([report](kept-invoices-rehearsal-2026-12-12-report.md), «Not
  rehearsed»): only nothing paid had been run.

The user chose this pair fourth on 2026-12-12, after PR #282.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The invoices' script of
that afternoon is loaded for its install, people, phones, night, going back
and the invoice as a kind. The role leftovers' stocktake steps are copied, so
that one chain of scripts is loaded.

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   makes Марсель in SECOND and takes three of 50 and two of 52 into its own
   warehouse. The owner adds «Зоря» to MAIN.
2. **Case F.** Ліна opens «Ще» › «Інвентаризація» on her page, begins a
   stocktake of SECOND's own warehouse, and counts both positions. The owner
   makes her a seller of SECOND (`scripts.people grant … --role SELLER`). She
   opens the app again.
3. **A night**; the owner's computer collects it.
4. **Case I.** Олена, a manager of MAIN: «Гроші» › «Ви винні
   постачальникам» › «Накладні магазину …» › «Записати накладну», «Зоря»,
   4 000, «Сплачено одразу, грн» 1 000, «накладна № 44»; «Записати
   накладну» pressed with no network. Going back whole to the night, by the
   server runbook's block as printed (13.6 s). Her page goes back on the
   network; «Перевірити результат накладної» is pressed, as its words ask.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | Goods; «Зоря» | 50: 3, 52: 2 in SECOND's own warehouse. |
| F, counted | As a manager | Her «Ще» has «Інвентаризація». The stocktake is begun and both positions recorded. |
| F, opened again | As a seller | The app opens on her till. Her «Ще» now has «Покупці», «Прийшов товар», «Брак», «Перевірка каталогу» and «Вношу продаж з паперу». It has no «Інвентаризація», and nothing on her screens offers «Завершити». The stocktake stays open on the server, its counts kept; the stock as it was. |
| Night | Collected | «Зоря», no invoice. |
| I, kept | Олена's invoice with 1 000 paid at once, no network | «Накладну ще не підтверджено»; the server holds no invoice. |
| I, going back | The block as printed | The night's state: «Зоря», no invoice. |
| I, back on the network | Her press | Sent once, recorded once: 4 000 on «Зоря» with its 1 000 paid as one entry, 3 000 owed. «Накладну записано один раз. Накладну «Зоря» на 4 000,00 грн записано. Залишок 3 000,00 грн.» Its tag says «сплачено 1 000,00 грн з 4 000,00 грн»; her phone keeps nothing. |

Only Олена's page logged anything: its requests while it had no network.

## Findings

None. What the run shows:
- **A manager's step is gone from the app once it is opened again under
  the new role.** The page left open had offered «Завершити» (that
  afternoon); opened again, the app has no way to the stocktake for a
  seller. Nothing on her screens mentions the stocktake she began. It stays
  open, its counts kept, for whoever may finish it: the owner finished such
  a stocktake from its tag on 2026-12-04.
- **An invoice kept with a part paid at once is recorded once, with that
  part**, across going back whole, on a supplier the night holds.

## Not rehearsed

- **The open stocktake finished by another manager of SECOND** after the
  change: not run here (the owner did it on 2026-12-04). Run on
  2026-12-13: offered to her, continued and finished ([report](stocktake-other-manager-rehearsal-2026-12-13-report.md)).
- **An invoice with a part paid at once, on a supplier made since the
  night:** it would be let go as one with nothing paid was
  ([report](kept-invoices-rehearsal-2026-12-12-report.md)); not run, nor
  what its words say of the money paid. Run later that evening: let go with
  the same words alone, nothing said of the money paid
  ([report](two-more-leftovers-rehearsal-2026-12-12-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
