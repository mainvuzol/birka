# A payment of a day before the store's first count, fixed by a manager choosing that day on «Інший день» — rehearsed 2026-12-16

Baseline: `c5f0aa7` (main, PR #301).
Status: rehearsed on a laptop, in Docker, on real pages of the app, on the
evening of 2026-12-16. All 8 checks of the second run held. The first run
stopped short on one check that was the script's miss, not the app's
(below). The app's code is main's, unchanged; the money held throughout.
**One wording to fix:** the screens say the fix «explains the difference»
of the first count, which has none. The user chose to have the words fixed
in the app, in a pull request of its own (below).

Evidence: [the run](../../output/verification/2026-12-16-before-first-count-fix/rehearsal.md),
[the first run](../../output/verification/2026-12-16-before-first-count-fix/first-run.md)
and the script beside them.

## Why this was next

A manager's fix of a day two days back, run on 2026-12-13, left a day
before the store's first count on the calendar
([report](other-day-fix-manager-rehearsal-2026-12-13-report.md), «Not
rehearsed»). The rules: the owner's and managers' correction is of a day,
today, yesterday or another chosen on a calendar, each the drawer's day
from 06:00 (G8; `cash/Cash.tsx`, `CorrectStep`); the owner or a manager
corrects any money row with a period, any time, while the store trades
(ADR-0012 §7); a money row's period is its drawer's next close's
(`birka_drawer_period`, revision 0035), so money taken before any close is
in the period the first count closes; a correction of a closed period
changes no expected cash and explains that close (§7); an opening count
records what was counted, with no expected sum and no difference (§4.8);
in «Звіт» a correction counts on the day it is made, and a past day never
changes (§7). The rules say nothing of a correction that falls to an
opening count. The user picked this pair after PRs #301 and #302 were
merged.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of 2026-12-13
is loaded for the install, people, phones, the payment by card and the fix
on «Інший день».

1. **Installed at main.** Through the API, the owner sells on credit at
   MAIN to Ірина Боржник, 2 000, 500 paid now. Before any count, Оксана
   takes 300 from Ірина in cash and taps «Картка». Then she makes MAIN's
   first count, 1 000.
2. **Staged:** the payment moved two calendar days back, the first count
   one business day back.
3. **Лариса, a manager of MAIN,** at «Гроші» › «Каса · Магазин на Ринку»,
   «Змінити спосіб оплати», «Інший день», the payment's day on the
   calendar: the payment, «Готівка». The first count read through the API
   and opened in «Закриття · Магазин на Ринку».
4. **Оксана closes** MAIN's drawer counting 1 000. Today's report and the
   payment's day's, through the API.

## What held

| Part | What was done | What held |
|---|---|---|
| Before any count | 300 by «Картка»; the first count, 1 000 | The payment recorded once. The first count is close № 1, and both of Ірина's payments, 500 and 300, are in its period. |
| Staged | — | The payment of 14.12, 22:00, the drawer's day 14.12; the first count's day 15.12. |
| «Інший день» | 14.12 on the calendar | «Операції дня» lists the payment, «закриття 15.12», open to change. |
| Лариса's fix | «Готівка» | The card: «Зараз: Картка», «Пояснить різницю закриття 15.12». Recorded once, by her, naming the first count: card to cash, 300. «Спосіб оплати змінено: Картка → Готівка. Пояснює різницю закриття 15.12.» |
| The first count after | Through the API; opened on her page | Still no expected sum and no difference, nothing unexplained; 1 000 counted. Through the API, explained 300. On the page: «Перший підрахунок 15.12 … Порахували 1 000,00 грн», the card's 300 beside it, and under it «Виправлення способу оплати Картка → Готівка Лариса +300,00 грн». No «Пояснено» line. |
| Today's close | 1 000 counted | «Мало бути 1 000,00 грн», the first count's, «Збіглося до копійки»: the fix moved no expected cash. |
| The reports | Today's; 14.12's | Today: cash corrected +300, card −300. 14.12 keeps the 300 by card, unchanged. |

The pages' consoles logged no errors.

**The first run's miss.** Its checks held but one, which the script got
wrong: it read a boolean joined to text as `t`, and PostgreSQL writes
`true`. The script was fixed and run again; the first run is kept beside
it as `first-run.md`.

## What it shows

- **A payment taken before the first count is fixed like any older one.**
  It is in the first count's period, a manager finds it by its day on the
  calendar, and the fix moves no expected cash: the first count already
  held the money, as the next count would have.
- **«Звіт» counts the fix today and leaves the payment's day as it was.**

## The words, to fix

The card says «Пояснить різницю закриття 15.12», and the answer «Пояснює
різницю закриття 15.12», of a first count. A first count has no difference
(ADR-0012 §4.8), and the page shows none, but lists the fix under it. The
server records the fix as explaining that close, as its trigger requires of
any fix of a closed period. Nothing is wrong in the money. Only the words
promise a difference that does not exist. Whether a fix that falls to a
first count should say so differently, for example that the money went
into the first count, was not written anywhere. Asked at the end of this
round, the user chose on 2026-12-16 to have them fixed in the app now, in a
pull request of its own, rather than as a question for the owner.

## Not rehearsed

- **The owner** fixing it: the same right, any row with a period; a manager
  was run. Run on 2026-12-17, the owner fixing a sale and a return
  ([report](before-first-count-sale-return-rehearsal-2026-12-17-report.md)).
- **A sale or a return** before the first count, rather than a payment: the
  same period. Run on 2026-12-17, as above: both held.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
