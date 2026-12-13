# A transfer sale's return typed from paper after the close, naming a person who has left: refused, then the app opened again — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 7 checks held on the first run. The app's code
is main's, unchanged; the finding it touches (the sheet's list read once)
stands as written, and opening the app again is the way round it.

Evidence: [the run](../../output/verification/2026-12-13-outage-paper-left-reopen/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

Two runs of the same night left an item each. A return's and a payment's
sheet went on offering a person who had left after the refusal
([report](outage-paper-left-more-rehearsal-2026-12-13-report.md), «Not
rehearsed»: the app opened again on these screens; at the till that read
the list anew). A card sale's return from paper after a close
([report](outage-paper-card-back-rehearsal-2026-12-13-report.md), «Not
rehearsed»: a return by transfer). The rules: a return from paper may name
who took it, a person of the store from a list (ADR-0021); the check and
the list are one function (ADR-0013 §5.3, G4); naming someone else is
refused, nothing recorded; a return offers the sale's own way; what is
typed from paper counts in the drawer's period it is typed in (ADR-0013
§5.1); a close shows the transfer's sum beside the cash and asks a reason
for cash alone (owner, answer 11; G41). The user asked, after PR #286 was
merged, for as many items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. No outage was staged:
the paper says «Сервер не відповідав». The return and payment naming a
person who left, of the same night, is loaded for the install, people,
phones and the paper's sheet.

1. **Installed at main.** Through the API, before any count, the owner
   sells «Лоран бежевий» M at MAIN, 1 800, by transfer. Оксана makes MAIN's
   first count, 1 000, moved a business day back.
2. **On paper, a quarter of an hour back:** the sale returned, 1 800 sent
   back by transfer, Дарина named as who took it.
3. **Before the paper is typed,** Оксана closes the drawer counting 1 000.
4. **Дарина leaves MAIN.** Ніна types the paper naming her; then opens the
   app again and starts again.
5. **The next evening** (the closes moved a business day back again),
   Оксана counts 1 000 again.

## What held

| Part | What was done | What held |
|---|---|---|
| The close before the paper | 1 000 counted | «Збіглося до копійки», «Переказ 0,00 грн»; nothing asked. |
| Naming Дарина | Ніна presses | Refused (422): «Ця людина не може приймати це в цьому магазині. Оберіть іншу або залиште «не вказано».»; nothing recorded. |
| The app opened again | The return started again | **The sheet's «Хто прийняв» no longer offers Дарина** («Не вказано Богдана Віра Власниця Лариса Марко Ніна Оксана Олена»). |
| «Не вказано» | Pressed | One return (201), marked, by transfer, naming nobody: «Повернено під час збою · за папером 13.12, 02:21 … 1 800,00 грн переказом повернули під час збою». |
| The next close | 1 000 counted | «Збіглося до копійки», «Переказ −1 800,00 грн» beside the drawer; nothing asked. |

Ніна's page logged the refusal's own answer (422) and nothing else.

## What it shows

- **Opening the app again reads a return's list anew,** as at the till:
  the way round the stale list until it is fixed (known risks).
- **A return by transfer from paper goes as one by card:** the cash is
  left alone, nothing asked; the next close's «Переказ» says what went
  back, to be checked against the account.

## Not rehearsed

- **A payment's sheet** opened again: the same list (`paperMark.tsx`);
  only the return's was run. Run later that night: read anew, by
  transfer after a close ([report](outage-paper-left-payment-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
