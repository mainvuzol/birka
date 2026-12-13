# A return and a debt's payment typed from paper, each naming a person who has left the store — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. 7 of 9 checks held on the first run. **The two that
did not are the finding of the till's run, now for a return and a payment
too:** after the server refuses a person who has left, the sheet still
offers her. The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-13-outage-paper-left-more/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

At the till, the sheet went on offering a person who had left until the app
was opened again ([report](outage-paper-left-rehearsal-2026-12-13-report.md),
a finding). Its «Not rehearsed» held the same for a return or a payment,
which read their list the same way by the code (`frontend/src/sales/paperMark.tsx`,
the `paper-people` query). The rules: a return or a payment from paper may
name who took it, a person of the store from a list (ADR-0021); the check
and the list are one function (ADR-0013 §5.3, G4); naming someone else is
refused, nothing recorded, and the seller fixes the mark and sends it
again. The user asked, after PR #286 was merged, for as many items as the
night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. No outage was staged:
the paper says «Сервер не відповідав». The till's run is loaded for the
install, people, phones and the paper's sheet.

1. **Installed at main.** Through the API, the owner sells «Лоран
   бежевий» M at MAIN, 1 800, cash, and on credit to Ірина Боржник, 2 000,
   500 paid now.
2. **Both started, naming Дарина.** Ніна starts the return from paper of
   that sale, and Оксана Ірина's payment of 300 from paper, each naming
   Дарина as who took it, a quarter of an hour back; neither pressed.
3. **Дарина leaves.** The owner takes her out of MAIN
   (`scripts.people remove … --store MAIN`). Each presses.
4. **Again.** Each opens its sheet again, chooses «Не вказано», and presses
   again.

## What held

| Part | What was done | What held |
|---|---|---|
| The return naming Дарина | Ніна presses | Refused (422): «Ця людина не може приймати це в цьому магазині. Оберіть іншу або залиште «не вказано».»; nothing recorded. |
| Its sheet again | Opened after the refusal | **Did not hold: it still offers Дарина.** |
| The return again | «Не вказано» | One return (201): «Повернено під час збою · за папером 13.12, 01:57», naming nobody. |
| The payment naming Дарина | Оксана presses | Refused (422), the same words; nothing recorded. |
| Its sheet again | Opened after the refusal | **Did not hold: it still offers Дарина.** |
| The payment again | «Не вказано» | One payment (201): «Внесок 300,00 грн з паперу записано: готівкою. Залишок боргу 1 200,00 грн.», naming nobody. |
| The database | — | One return and one payment from paper, each naming nobody, the paper's time kept. Ірина owes 1 200. |

The pages' consoles logged no errors but the refusals' own answers.

## Findings

- **The till's finding holds for a return and a payment from paper:** after
  `OUTAGE_SELLER_UNKNOWN`, each sheet still offers the person refused. Its
  list (`paper-people`) is read when the paper switch turns on and again
  only after a read that failed. The same fix as the till's, not adopted:
  read the list again on that refusal. Recorded in
  [known risks](known-risks.md) with the till's. **Fixed afterwards** on
  `fix/paper-people-refresh-1213`, with the till's.

## Not rehearsed

- **The app opened again** on these screens: at the till that read the
  list anew; not run here. Run later that night for a return: the list
  read anew, the person gone ([report](outage-paper-left-reopen-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
