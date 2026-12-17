# A sale and a return of days before the store's first count, fixed by the owner choosing their days on «Інший день» — rehearsed 2026-12-17

Baseline: `f29ba82` (main, PR #305).
Status: rehearsed on a laptop, in Docker, on real pages of the app, late on
2026-12-17. All 9 checks of the first run held. The app's code is main's,
unchanged. This is the first run since the first count's words were fixed
(#305), and the new words held on real pages. Nothing in the app needed
fixing.

Evidence: [the run](../../output/verification/2026-12-17-before-first-count-sale-return/rehearsal.md)
and the script beside it.

## Why this was next

A manager's fix of a payment taken before the store's first count, run on
2026-12-16, left two items untried: the owner fixing it, and a sale or a
return rather than a payment
([report](before-first-count-fix-rehearsal-2026-12-16-report.md), «Not
rehearsed»).

The rules:
- The owner's and managers' correction is of a day: today, yesterday or
  another chosen on a calendar, each the drawer's day from 06:00 (G8;
  `cash/Cash.tsx`, `CorrectStep`).
- The owner or a manager corrects any money row with a period (a sale, a
  debt's payment or a refund), any time, while the store trades (ADR-0012
  §7).
- A money row's period is its drawer's next close's (`birka_drawer_period`,
  revision 0035). So money taken before any close is in the period the
  first count closes.
- A correction of a closed period changes no expected cash (§7).
- An opening count has no expected sum and no difference (§4.8). Since
  2026-12-16, a correction falling to one says it was before the first
  count and moves no sum in the drawer (§7).
- In «Звіт» a correction counts on the day it is made, and a past day never
  changes (§7). A refund's correction counts the other way, because its
  money went out (`reports/sales.py`).

The user picked this pair after PRs #304 and #305 were merged.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of 2026-12-16
is loaded for the install, people, phones, the first count and its page.

1. **Installed at main.** Through the API, before any count, Оксана sells
   at MAIN «Лоран шоколад» L for 1 200 by «Картка»: the buyer paid cash.
   Then she sells another for 800 in cash, and it is returned at once, the
   refund by «Картка»: the money went back in cash. On her phone she then
   makes MAIN's first count, 1 000.
2. **Staged:** the first sale moved three calendar days back, the second
   and its return two, and the first count one business day back.
3. **The owner, on her phone,** at «Гроші» › «Каса · Магазин на Ринку»,
   «Змінити спосіб оплати», «Інший день». On the sale's day she picks the
   sale and «Готівка», then on the return's day the return and «Готівка».
   The first count is then read through the API and opened in «Закриття ·
   Магазин на Ринку».
4. **Оксана closes** MAIN's drawer counting 1 000. Today's report and the
   two days' reports are read through the API.

## What held

| Part | What was done | What held |
|---|---|---|
| Before any count | The sale by «Картка», the sale in cash, its refund by «Картка»; the first count, 1 000 | All three recorded, all in the first count's period. The first count is close № 1. |
| Staged | — | The sale's drawer day 14.12, the return's 15.12, the first count's 16.12. |
| The sale's fix | «Інший день», 14.12; the sale; «Готівка» | Listed in «Операції дня» as «Продаж … 1 200,00 грн», with «перший підрахунок 16.12», and open to change. The card: «Зараз: Картка», «Це було до першого підрахунку 16.12 — суму в касі не змінить». After: «Спосіб оплати змінено: Картка → Готівка. Це було до першого підрахунку 16.12 — суму в касі не змінює.» Recorded once. |
| The return's fix | «Інший день», 15.12; the return; «Готівка» | «Повернення … 800,00 грн», with «перший підрахунок 16.12», open to change. The same words on the card and after. Recorded once. |
| The two corrections | In the database | Both card to cash and both by the owner, each naming the first count. The sale's 1 200 counted as money in, the refund's 800 as money out. |
| The first count after | Through the API; opened on her page | Still no expected sum and no difference, nothing unexplained; 1 000 counted. On the page the two fixes, «+1 200,00 грн» and «−800,00 грн», are in a list a reader hears as «Що змінили після підрахунку». No «Що пояснює різницю» list, and no words about a difference. |
| Today's close | 1 000 counted | «Мало бути 1 000,00 грн», the first count's, «Збіглося до копійки»: the fixes moved no expected cash. The card line says 0,00 for the terminal. |
| The reports | Today's; 14.12's; 15.12's | Today: cash corrected +400 (1 200 in, 800 out), card −400. 14.12 keeps 1 200 by card and 15.12 its 800 back by card, unchanged. |

The pages' consoles logged no errors.

## What it shows

- **A sale and a return taken before the first count are fixed like a
  payment.** Each is in the first count's period. The owner finds each by
  its day on the calendar, and the fix moves no expected cash.
- **#305's words hold on real pages,** for a sale and for a return. The
  card says before the fix that it was before the first count and will
  move no sum in the drawer, the answer says so after, and the day's list
  names the first count instead of a close. The first count's page lists
  the fixes as changed after it.
- **«Звіт» counts a refund's fix the other way, today,** and leaves both
  past days as they were.

**One thing seen, not judged.** Asked since as owner question № 109
(2026-12-18). The first count's page still shows the card
line as it was counted: «Картка оплати 1 200,00 грн · повернення 800,00 грн
· звірте з чеком терміналу 400,00 грн». The two fixes are listed under it.
The run of 2026-12-16 showed the same for a payment. No rule says whether a
past count's card line should follow later fixes, and the line is what the
drawer said at the time. Nothing here is wrong in the money.

## Not rehearsed

- **A manager** fixing a sale or a return before the first count: the same
  right; a manager fixed a payment on 2026-12-16. Run on 2026-12-18: held
  ([report](before-first-count-elsewhere-manager-rehearsal-2026-12-18-report.md)).
- **A return taken at another store** before either store's first count:
  run on 2026-12-18, as above: it falls to the first count of the store
  that paid it back.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
