# A card sale and a transfer payment of an outage, typed from paper after the drawer's close: what the closes say beside the terminal's slip — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 6 checks of the second run held. The first run
held 5 of 6; the one that did not was the script's own spelling of the
receipt's words, not the app (below). The app's code is main's, unchanged;
nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-outage-paper-card-close/rehearsal.md),
[the first run](../../output/verification/2026-12-13-outage-paper-card-close/first-run.md)
and the script beside them. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The paper's cash typed after the night's close gives the pair the runbook
expects, +X then −X, each with its reason
([a sale](outage-paper-close-rehearsal-2026-12-13-report.md),
[a return and a payment](outage-return-payment-close-rehearsal-2026-12-13-report.md)).
A card from paper at the drawer's close was not run
([report](outage-earlier-return-card-rehearsal-2026-12-13-report.md), «Not
rehearsed»), nor a transfer. The rules: what is typed from paper is dated
the day it is typed, its money in the drawer's period it is typed in
(ADR-0013 §5.1); a card of the outage was charged on the terminal at once,
and its record says not to charge it again, a transfer to check it against
the paper (owner, 2026-10-07); a close shows the card's and the transfer's
sums for comparing by eye with the terminal's slip (owner, answer 11); a
reason is asked for cash alone (G41). The user asked, after PR #286 was
merged, for as many items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. No outage was staged:
the paper says «Сервер не відповідав»; a real outage was rehearsed with the
cash pair. The paper that names is loaded for the install, people, phones,
the paper's sheet and the staging of a business day.

1. **Installed at main.** Through the API, the owner sells on credit to
   Ірина Боржник, 2 000, 500 paid now, before any count. Оксана makes
   MAIN's first count, 1 000, moved a business day back.
2. **On paper during an outage,** a quarter of an hour back: «Лоран
   бежевий» M, 2 300, by card, charged on the terminal; Ірина pays 300 by
   transfer. Nothing typed yet.
3. **The close before the paper.** Оксана counts 1 000.
4. **The paper typed.** The sale, «З паперу · Картка»; the payment, «З
   паперу · Переказ».
5. **The next evening.** The closes moved a business day back again;
   Оксана counts 1 000 again.

**Staged:** the business days (steps 1 and 5), as in the drawer pairs
before.

## What held

| Part | What was done | What held |
|---|---|---|
| The close before the paper | Оксана counts 1 000 | «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком терміналу 0,00 грн», «Переказ 0,00 грн». Nothing asked. **The terminal's slip of that day has the 2 300.** |
| The card sale typed | «З паперу · Картка» | One sale (201). The receipt: «Продано під час збою · за папером 13.12, 01:51», «Оплату провели під час збою, на терміналі не проводьте ще раз.», never «Проведіть на терміналі». In the database: by card, in the period after the close. |
| The transfer typed | «З паперу · Переказ» | One payment (201): «Внесок 300,00 грн з паперу записано: переказом — отримано під час збою, звірте з папером.» Ірина owes 1 200. |
| The next close | Оксана counts 1 000 | «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком терміналу 2 300,00 грн», «Переказ 300,00 грн». Nothing asked. **That day's slip has none of it.** |

The page's console logged no errors.

**The first run's one miss was the script's.** The receipt begins the line
with a capital, «Оплату провели…», and the check looked for it in lower
case. Everything else it checked held. The check was corrected and run
again.

## What it shows

- **A card or transfer of the outage typed after that day's close leaves
  the cash alone,** so nothing is asked: no reason, no difference.
- **The pair is by eye, against the slip:** that day's close shows the card
  without the 2 300 the terminal's slip of that day has; the next close
  shows the 2 300 its day's slip lacks. The transfer the same, against the
  account. The runbook's «Expect the pair» now says so.

## Not rehearsed

- **A return by card from paper** after a close: −X on the card line the
  same way; not run. Run later that night, with a payment by card: the
  next close's «Картка оплати 300,00 грн · повернення 1 800,00 грн»,
  nothing asked ([report](outage-paper-card-back-rehearsal-2026-12-13-report.md)).
- **A real terminal's slip:** the slip is the story's; the close's figures
  are what was read.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
