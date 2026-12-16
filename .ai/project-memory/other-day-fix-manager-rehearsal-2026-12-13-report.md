# A payment of two days back fixed today by a manager choosing «Інший день» — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 6 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-other-day-fix-manager/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

Yesterday's payment fixed on the page, run the same night, chose «Вчора»,
and the owner did it ([report](past-day-fix-pages-rehearsal-2026-12-13-report.md),
«Not rehearsed»: «Інший день» on the calendar, and a manager). The rules:
the owner's and managers' correction is of a day — today, yesterday, or
another chosen on a calendar — each the drawer's day from 06:00 (G8); a
closed day's event explains that close's difference and changes no
expected sum now (G7, G43; `cash/Cash.tsx`, `CorrectStep`). The user
asked, after PR #286 was merged, for as many items as the night allows, one
by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. Yesterday's fix on the
page, of the same night, is loaded for the install, people, phones, the
payment by card and the close with a reason.

1. **Installed at main.** Through the API, the owner sells on credit at
   MAIN to Ірина Боржник, 2 000, 500 paid now. Оксана makes MAIN's first
   count, 1 000, moved a business day back.
2. **The payment and the close.** Оксана takes 300 from Ірина in cash and
   taps «Картка»; she closes counting 1 300 and writes why.
3. **Staged before the fix:** the payment moved two calendar days back in
   the database, the closes two business days back.
4. **Лариса, a manager of MAIN,** at «Гроші» › «Каса · Магазин на Ринку»,
   «Змінити спосіб оплати», «Інший день», that day on the calendar: the
   payment, «Готівка».

## What held

| Part | What was done | What held |
|---|---|---|
| The payment and the close | 300 by «Картка»; 1 300 counted | Recorded once; «Надлишок 300,00 грн», the reason written. |
| Staged | Two days back | The payment of 11.12 at 02:38 (the drawer's day 10.12); the close of the business day 10.12. |
| «Інший день» | 2026-12-10 on the calendar | «Операції дня» lists «Внесок · 02:38 · Оксана 300,00 грн … закриття 10.12». |
| Лариса's fix | «Готівка» | The card says «Зараз: Картка», «Пояснить різницю закриття 10.12»; recorded once, by her: «Спосіб оплати змінено: Картка → Готівка. Пояснює різницю закриття 10.12.»; that close: 300 explained by her correction, nothing unexplained. |

The pages' consoles logged no errors.

## What it shows

- **A manager finds and fixes an older day's operation as the owner does,**
  by the calendar's day, and the fix explains that day's close.

## Not rehearsed

- **A day before the store's first count** on the calendar: not run. Run
  on 2026-12-16: the payment was in the first count's period, fixed the
  same way, moving no expected cash; the screens said it explains the
  first count's difference, which it has none of, words the user chose
  to have fixed
  ([report](before-first-count-fix-rehearsal-2026-12-16-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
