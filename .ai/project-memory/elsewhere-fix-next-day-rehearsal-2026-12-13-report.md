# A payment taken elsewhere, marked «Картка» though in cash, fixed after the close: yesterday's «Звіт» and the next close — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 8 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-elsewhere-fix-next-day/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

Two runs of the same night left an item each. The owner's fix after the
close ([report](elsewhere-close-explained-rehearsal-2026-12-13-report.md),
«Not rehearsed»: what the drawer should hold next) and the card's report
([report](elsewhere-card-report-rehearsal-2026-12-13-report.md): a past
day's «Звіт» with such a payment). The rules: a mix-up found after the
close explains that close's difference (G43); what the drawer should hold
is the last count plus what moved since, a correction counting only when
it corrects the period's own rows (`cash/service.py`, `expected_cash`, B4
step 11); in «Звіт» a correction counts on the day it is made, so a past
day never changes (owner decisions, 2026-10-04; `reports/sales.py`). The
user asked, after PR #286 was merged, for as many items as the night
allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The owner's fix after
the close, of the same night, is loaded for the install, people, phones,
the close with a reason and the fix.

1. **Installed at main.** Through the API, Ліна, a manager of SECOND, sells
   on credit to Олена Винна, 2 600, 600 paid now. Зоряна makes SECOND's
   first count, 500, and Оксана MAIN's, 1 000; both moved a business day
   back.
2. **SECOND blocked; the payment.** Оксана, at MAIN's till, takes 300 for
   Олена's debt in cash and taps «Картка».
3. **MAIN's close.** Оксана counts 1 300 and writes why.
4. **The owner's fix**, at «Гроші» › «Каса · Магазин на Ринку», «Змінити
   спосіб оплати»: card to cash. Today's «Звіт» through the API.
5. **Staged:** the payment moved one calendar day back in the database,
   as if taken yesterday and fixed today. Yesterday's «Звіт» and today's,
   through the API.
6. **The next evening** (the closes moved a business day back again):
   Оксана counts 1 300 again.

## What held

| Part | What was done | What held |
|---|---|---|
| The payment | 300 at MAIN's till, «Картка» | Recorded once; Олена owes 1 700. |
| MAIN's close | 1 300 counted | «Надлишок 300,00 грн»; the reason written. |
| The owner's fix | Card to cash | Recorded once, explaining MAIN's close. Today's «Звіт», the payment and the fix the same day: card 300 in, −300 corrected, 0; cash +300. |
| Yesterday's «Звіт» | The payment a day back | **The payment 300 by card, as taken; the fix moved nothing there.** |
| Today's «Звіт» | — | The fix on its own day: card −300, cash +300; the till's sum 0, the fix moving nothing into or out of it. |
| The next close | 1 300 counted | «Мало бути 1 300,00 грн», «Збіглося до копійки», the card 0; nothing asked. **The fix, explaining the close before, is not counted again.** |

The pages' consoles logged no errors.

## What it shows

- **A fix after the close is the closed day's alone:** the next close
  starts from what was counted, and the 300 is not expected twice.
- **A past day's «Звіт» never changes;** the fix shows on the day it was
  made, card to cash, the day's till sum unchanged.

## Not rehearsed

- **Yesterday's operation chosen on the page:** the payment was moved back
  after the fix, so «Змінити спосіб оплати» picked it from today's list;
  choosing a past day there was not run.
- **«Звіт»'s page for a past day:** read through the API.
  Both run later that night, staged before the fix: «Вчора» listed it,
  and yesterday's «Звіт» page stayed as it was
  ([report](past-day-fix-pages-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
