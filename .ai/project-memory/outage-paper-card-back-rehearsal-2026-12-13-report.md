# A card sale's return and a debt's payment by card, both of an outage, typed from paper after that day's close — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 6 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-outage-paper-card-back/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

A sale by card and by transfer from paper after a close left the cash
alone and asked nothing; the pair was by eye against the terminal's slip
([report](outage-paper-card-close-rehearsal-2026-12-13-report.md), «Not
rehearsed»: a return by card from paper after a close). A payment by card
was run beside it. The rules: what is typed from paper is dated the day it
is typed, its money in the drawer's period it is typed in (ADR-0013 §5.1);
a return offers the sale's own way (ADR-0021); a card of the outage was
charged on the terminal at once, and its record says not to charge it
again (owner, 2026-10-07); a close shows the card's sums for comparing by
eye with the terminal's slip (owner, answer 11); a reason is asked for cash
alone (G41). The user asked, after PR #286 was merged, for as many items as
the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. No outage was staged:
the paper says «Сервер не відповідав». The person who left at the till, of
the same night, is loaded for the install, people, phones, the paper's
sheet and the paper return.

1. **Installed at main.** Through the API, before any count, the owner
   sells «Лоран бежевий» M at MAIN, 1 800, by card, and on credit to Ірина
   Боржник, 2 000, 500 paid now. Оксана makes MAIN's first count, 1 000,
   moved a business day back.
2. **On paper, a quarter of an hour back:** the card sale returned, 1 800
   back to the card on the terminal; Ірина pays 300 by card.
3. **Before typing the paper,** Оксана closes the drawer, counting 1 000.
4. **The paper typed:** the return, the sale's own way; the payment, «З
   паперу · Картка».
5. **The next evening** (the closes moved a business day back again),
   Оксана counts 1 000 again.

## What held

| Part | What was done | What held |
|---|---|---|
| The close before the paper | 1 000 counted | «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком терміналу 0,00 грн»; nothing asked. The terminal's slip of that day would have −1 800 and +300. |
| The return typed | The sale's own way | Recorded once, marked, the card's: «Повернено під час збою · за папером 13.12, 02:04», «1 800,00 грн на картку повернули під час збою — вдруге не повертайте.» |
| The payment typed | «З паперу · Картка» | Recorded once, marked: «Внесок 300,00 грн з паперу записано: карткою — оплату провели під час збою, на терміналі не проводьте ще раз. Залишок боргу 1 200,00 грн.» |
| The next close | 1 000 counted | «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка оплати 300,00 грн · повернення 1 800,00 грн · звірте з чеком терміналу −1 500,00 грн»; nothing asked. That day's slip has none of it. |

The pages' consoles logged no errors.

## What it shows

- **A return and a payment by card from paper go as a sale did:** the
  cash is left alone and nothing is asked; the card's line of the close
  after the paper is typed says what came in and what went back, by eye
  against the slip of the day the money moved.

## Not rehearsed

- **A return by transfer from paper** after a close: the same rule; not
  run. Run later that night: «Переказ −1 800,00 грн» beside the next
  close's drawer, nothing asked ([report](outage-paper-left-reopen-rehearsal-2026-12-13-report.md)).
- **A real terminal's slip:** the slip is the story's; the close's figures
  are what was read.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
