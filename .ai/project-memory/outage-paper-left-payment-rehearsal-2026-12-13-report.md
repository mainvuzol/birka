# A debt's payment by transfer typed from paper after the close, naming a person who has left: refused, then the app opened again — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 7 checks held on the first run. The app's code
is main's, unchanged; the finding it touches (the sheet's list read once)
stands as written, and opening the app again is the way round it for a
payment too.

Evidence: [the run](../../output/verification/2026-12-13-outage-paper-left-payment/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The return's run of the same night showed a return's sheet read its list
anew once the app was opened again, and left the payment's
([report](outage-paper-left-reopen-rehearsal-2026-12-13-report.md), «Not
rehearsed»: a payment's sheet opened again). The rules: a payment from
paper may name who took it, a person of the store from a list (ADR-0021);
the check and the list are one function (ADR-0013 §5.3, G4); naming
someone else is refused, nothing recorded; what is typed from paper counts
in the drawer's period it is typed in (ADR-0013 §5.1); a close shows the
transfer's sum beside the cash and asks a reason for cash alone (owner,
answer 11; G41). The user asked, after PR #286 was merged, for as many
items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. No outage was staged:
the paper says «Сервер не відповідав». The return's run of the same night
is the script's base; a debt's payment by transfer takes the return's place.

1. **Installed at main.** Through the API, before any count, the owner
   sells on credit at MAIN to Ірина Боржник, 2 000, 500 paid now. Оксана
   makes MAIN's first count, 1 000, moved a business day back.
2. **On paper, a quarter of an hour back:** Ірина paid 300 by transfer,
   Дарина named as who took it.
3. **Before the paper is typed,** Оксана closes the drawer counting 1 000.
4. **Дарина leaves MAIN.** Ніна types the paper naming her; then opens the
   app again and starts again.
5. **The next evening** (the closes moved a business day back again),
   Оксана counts 1 000 again.

## What held

| Part | What was done | What held |
|---|---|---|
| The close before the paper | 1 000 counted | «Збіглося до копійки», «Переказ 0,00 грн»; nothing asked. |
| Naming Дарина | «З паперу · Переказ» | Refused (422): «Ця людина не може приймати це в цьому магазині. Оберіть іншу або залиште «не вказано».»; nothing recorded. |
| The app opened again | The payment started again | **The sheet's «Хто прийняв» no longer offers Дарина** («Не вказано Богдана Віра Власниця Лариса Марко Ніна Оксана Олена»). |
| «Не вказано» | Pressed | One payment (201), marked, by transfer, naming nobody: «Внесок під час збою · за папером 13.12, 02:32 … Внесок 300,00 грн з паперу записано: переказом — отримано під час збою, звірте з папером. Залишок боргу 1 200,00 грн.» |
| The next close | 1 000 counted | «Збіглося до копійки», «Переказ 300,00 грн» beside the drawer; nothing asked. |

Ніна's page logged the refusal's own answer (422) and nothing else.

## What it shows

- **Opening the app again reads a payment's list anew,** as a return's
  and the till's: the way round the stale list until it is fixed (known
  risks).
- **A payment by transfer from paper** leaves the cash alone and shows
  beside the next close, to be checked against the account.

## Not rehearsed

- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
