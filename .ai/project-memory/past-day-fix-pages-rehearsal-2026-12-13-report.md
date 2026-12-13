# Yesterday's payment fixed today by choosing «Вчора», and «Звіт про продажі» for yesterday and today, on the owner's page — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 8 checks of the third run held. The first two
runs stopped on the script, not the app, and are kept: the first staged
nothing (a payment taken at its own store has no `taken_at_store_id`); the
second held every step but one check that looked for the buyer's name in
«Операції дня», which names no buyer by design. The app's code is main's,
unchanged.

Evidence: [the run](../../output/verification/2026-12-13-past-day-fix-pages/rehearsal.md),
[the first run](../../output/verification/2026-12-13-past-day-fix-pages/first-run.md),
[the second run](../../output/verification/2026-12-13-past-day-fix-pages/second-run.md)
and the script beside them. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The fix's next day, run the same night, staged the payment a day back
after the fix, and read «Звіт» through the API
([report](elsewhere-fix-next-day-rehearsal-2026-12-13-report.md), «Not
rehearsed»: yesterday's operation chosen on the page, and «Звіт»'s page
for a past day). The rules: the owner's and managers' correction is of a
day — today, yesterday, or another — each the drawer's day from 06:00
(G8); a closed day's event explains that close's difference and changes no
expected sum now (G7, G43; `cash/Cash.tsx`, `CorrectStep`); in «Звіт» a day
is the store's own, and a correction counts on the day it is made, so a
past day never changes (owner decisions, 2026-10-02 and 2026-10-04;
`reports/sales.py`). The user asked, after PR #286 was merged, for as many
items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The owner's fix after
the close, of the same night, is loaded for the install, people, phones and
the close with a reason.

1. **Installed at main.** Through the API, the owner sells on credit at
   MAIN to Ірина Боржник, 2 000, 500 paid now. Оксана makes MAIN's first
   count, 1 000, moved a business day back.
2. **The payment and the close.** Оксана takes 300 from Ірина in cash and
   taps «Картка»; she closes counting 1 300 and writes why.
3. **Staged before the fix:** the payment moved one calendar day back in
   the database, the closes one business day back: yesterday's payment,
   found at yesterday's close.
4. **«Звіт про продажі» › «Вчора»** on the owner's page.
5. **The fix:** «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб
   оплати», «Вчора», the payment, «Готівка».
6. **«Звіт» again:** «Вчора», then «Сьогодні».

## What held

| Part | What was done | What held |
|---|---|---|
| The payment and the close | 300 by «Картка»; 1 300 counted | Recorded once; «Надлишок 300,00 грн», the reason written. |
| Staged | A day back | The payment of 12.12 at 02:34; the close of the business day 11.12. |
| «Звіт» › «Вчора» | The owner's page | «Внески за борг 300,00 0,00 300,00», «Картка 300,00 0,00 300,00» (MAIN, SECOND, «Усі разом»). |
| The fix, «Вчора» | Chosen on the page | «Операції дня» lists «Внесок · 02:34 · Оксана 300,00 грн … закриття 11.12 Картка», no buyer's name; the card says «Зараз: Картка», «Пояснить різницю закриття 11.12»; recorded once: «Спосіб оплати змінено: Картка → Готівка. Пояснює різницю закриття 11.12.»; yesterday's close: 300 explained, nothing unexplained. |
| «Звіт» › «Вчора» again | — | **Unchanged,** on the page and through the API. |
| «Звіт» › «Сьогодні» | — | The fix on its own day: «Картка −300,00 0,00 −300,00»; the cash +300. |

The page's console logged no errors.

## What it shows

- **A past day's operation is found and fixed on the page** by «Вчора»,
  the drawer's day from 06:00, and the fix explains that day's close.
- **«Звіт» for a past day stays as it was;** the fix shows on the day it
  was made.
- **The fix's «Вчора» and the report's are different days before 06:00:**
  the fix's is the drawer's (06:00 to 06:00), the report's the calendar's.
  Here both held the payment of 12.12 at 02:34 (the drawer's day 11.12).
  Nothing was wrong; it is how the code reads them.

## Not rehearsed

- **«Інший день»,** a day chosen on the calendar: not run.
- **A manager** choosing «Вчора»: the owner did.
  Both run later that night: a manager chose a day two back on the
  calendar, and her fix explained that day's close ([report](other-day-fix-manager-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
