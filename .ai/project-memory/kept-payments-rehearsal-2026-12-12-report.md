# Payments on suppliers' invoices kept across going back whole, one on an invoice made since — rehearsed 2026-12-12

Baseline: `6b1642f` (main, PR #282).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
evening of 2026-12-12. All 10 checks of the second run held. The first run
held all but one, and that one was the script's (below). The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-payments/rehearsal.md),
with [the first run](../../output/verification/2026-12-12-kept-payments/first-run.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212d`.

## Why this was next

The invoices' run that afternoon
([report](kept-invoices-rehearsal-2026-12-12-report.md)) listed a payment
kept on an invoice made since the night as not rehearsed. The server
runbook's lists of work kept across going back («With pages left open»,
«Kept work on something made after the backup holds its phone») had no
payment to a supplier at all. The user chose this pair first on 2026-12-12,
after PR #282.

A payment's refusal for an unknown invoice comes before its command's lookup
(`suppliers/invoices.py`, `pay`: `_locked`) and says nothing of what was
recorded, so the phone was expected to keep it. That is how an expense on a
close that going back lost was kept that afternoon
([report](kept-expense-close-rehearsal-2026-12-12-report.md)).

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The invoices' script of
that afternoon is loaded for its install, people, phones, night and going
back.

1. **Installed at main, used through the API.** The owner adds the suppliers
   «Зоря» and «Фортуна» to MAIN and records «Зоря»'s invoice of 3 000. A
   night; the owner's computer collects it.
2. **After the night.** The owner records «Фортуна»'s invoice of 4 000. With
   no network, two managers of MAIN pay from the invoice's tag on
   «Гроші» › «Ви винні постачальникам» › «Накладні магазину …»:
   - Лариса: «Фортуна», «Сплатити», «Увесь залишок 4 000,00 грн»,
     «Сплатити 4 000,00 грн»;
   - Олена: «Зоря», «Сплатити», 1 000 on the keys, «Сплатити 1 000,00 грн».
3. **Going back whole** to the night, by the server runbook's block as
   printed (13.8 s), nothing listed at its `# here` lines.
4. **Case S**, Лариса's page back on the network, then **case N**, Олена's.
   Each is checked by its button alone (G11): back on the network, each page
   sent nothing until «Перевірити результат оплати» was pressed.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | Two suppliers, «Зоря»'s invoice; the night | The night holds «Зоря»'s 3 000, open, nothing paid. |
| Kept | Both payments with no network | «Оплату ще не підтверджено» on both pages. The server holds both invoices, open, and neither payment. |
| Going back | The block as printed | The night's state: «Зоря»'s invoice alone, nothing paid. |
| S, made since | Лариса's page, «Перевірити результат оплати» | Sent once, refused (404, the invoice unknown); nothing recorded. Kept: «Оплату ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться.» Pressed three more times, refused each time; from the third, «Зверніться до менеджера: нехай перевірить, чи записано.» Still kept. |
| N, held by the night | Олена's page, «Перевірити результат оплати» | Sent once, recorded once: «Оплату записано один раз», «Оплату 1 000,00 грн записано. Залишок 2 000,00 грн.» 2 000 owed; her phone keeps nothing. |

Only Лариса's page logged anything: her requests while she had no network,
and the four refusals (404).

## The run before

**The first** expected the server's two invoices in the other order than
psql lists them. The server held both, open, and neither payment, as the
rows under that check show. It also read Лариса's sections on the payment's
screen, which puts the menu aside (spec S21). The rerun expects the rows in
their order and reads the sections from «Накладні».

## Findings

None new. What the run shows:
- **A payment on an invoice made since the night waits on its phone**, as
  owner pack № 93's (а) has it for a buyer's debt paid since. Nothing in the
  app lets it go. № 93 says so now.
- **While it waits, «Накладні» puts the menu aside**: its screen counts as a
  task (`App.tsx`, `taskScreen`), and «← Гроші» leads out. The list on the
  page left open still shows «Фортуна»'s 4 000, which the server no longer
  has. A page left open across going back shows what it read before, as the
  runbook says of a sale's receipt.
- **A payment on an invoice the night holds is recorded once.**

## Not rehearsed

- **A set-off or a write-off** kept on an invoice made since: not run;
  each looks the invoice up first, as a payment does (`_locked`). Run later
  that evening: each waits on its phone
  ([report](kept-set-off-write-off-rehearsal-2026-12-12-report.md)).
- **The sections read elsewhere** while the payment waits (on «Сьогодні»):
  not read. Read while a set-off waited, from «Гроші»: a manager's
  «Сьогодні», «Продаж» and «Замовлення» unavailable (the same report).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
