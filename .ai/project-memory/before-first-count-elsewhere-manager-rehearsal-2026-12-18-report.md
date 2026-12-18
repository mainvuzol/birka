# A sale at one store and a return taken at the other, of days before the stores' first counts, each fixed by its store's manager — rehearsed 2026-12-18

Baseline: `1aa95ba` (main, PR #307).
Status: rehearsed on a laptop, in Docker, on real pages of the app, just
after midnight on 2026-12-18. All 9 checks of the second run held. The
first run stopped at the return, on the script's own miss (below). The
app's code is main's, unchanged. Nothing in the app needed fixing.

Evidence: [the run](../../output/verification/2026-12-18-before-first-count-elsewhere-manager/rehearsal.md),
[the first run](../../output/verification/2026-12-18-before-first-count-elsewhere-manager/first-run.md)
and the script beside them.

## Why this was next

The owner's fix of a sale and a return taken before the first count, run
on 2026-12-17, left two items untried: a manager fixing them, and a return
taken at another store before either store's first count
([report](before-first-count-sale-return-rehearsal-2026-12-17-report.md),
«Not rehearsed»).

The rules:
- The owner's and managers' correction is of a day: today, yesterday or
  another chosen on a calendar, each the drawer's day from 06:00 (G8;
  `cash/Cash.tsx`, `CorrectStep`).
- The owner or a manager corrects any money row with a period at its
  drawer, any time, while the store trades (ADR-0012 §7).
- Any store of the network may take goods back, and the store taking them
  hands the money back (owner decisions, 2026-10-01; `refunds/service.py`,
  `taken_at_store_id`). So the return's period is that store's drawer's.
  Intact goods go back to the warehouse they were sold from when the store
  taking them reaches it.
- Money taken before a drawer's first close is in the period its first
  count closes (`birka_drawer_period`, revision 0035).
- A correction of a closed period changes no expected cash (§7). An
  opening count has no expected sum and no difference (§4.8), so a
  correction falling to one says it was before the first count and moves
  no sum in the drawer (§7, 2026-12-16).
- In «Звіт» a correction counts on the day it is made, at the store whose
  till the money went through, a refund's the other way; a past day never
  changes (§7; `reports/sales.py`). «Звіт» reads calendar days in the
  store's zone.

The user picked this pair, with a sweep of the end-to-end tests and owner
question № 109, after PRs #306 and #307 were merged.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of 2026-12-17
is loaded for the install, people, phones and the fix on «Інший день».

1. **Installed at main;** Ліна granted as SECOND's manager. Through the
   API, before any count, Оксана sells at MAIN «Лоран шоколад» L for 1 200
   by «Картка»: the buyer paid cash. She sells another for 900 in cash,
   which Зоряна takes back at SECOND, the refund by «Картка»: the money
   went back in cash from SECOND's drawer. On their phones, Зоряна makes
   SECOND's first count, 500, and Оксана MAIN's, 1 000.
2. **Staged:** the first sale moved three calendar days back, the second
   and its return two, and both first counts one business day back.
3. **Лариса, MAIN's manager,** at «Гроші» › «Каса · Магазин на Ринку»,
   «Змінити спосіб оплати», «Інший день», the sale's day: the sale,
   «Готівка». **Ліна, SECOND's manager,** at «Каса · Магазин у ТЦ», the
   return's day: the return, «Готівка». Both first counts are read through
   the API, and SECOND's is opened by Ліна in «Закриття · Магазин у ТЦ».
4. **Оксана closes** MAIN counting 1 000, and Зоряна SECOND counting 500.
   The reports of today and of the two past days are read through the API.

## What held

| Part | What was done | What held |
|---|---|---|
| Before any count | The two sales at MAIN; the return at SECOND by «Картка»; each store's first count | Each recorded. The return is in SECOND's drawer, and each row is in its own drawer's first period. Each store's first count is its close № 1. |
| Staged | — | The sale's drawer day 14.12, before MAIN's first count of 16.12. The return's 15.12, before SECOND's first count of 16.12. |
| Лариса's fix | «Інший день», 14.12; the sale; «Готівка» | Listed «Продаж … 1 200,00 грн» with «перший підрахунок 16.12», open to change. The card: «Зараз: Картка», «Це було до першого підрахунку 16.12 — суму в касі не змінить». After: «… — суму в касі не змінює.» Recorded once. |
| Ліна's fix | At SECOND, «Інший день», 15.12; the return; «Готівка» | Listed «Повернення … 900,00 грн» with «перший підрахунок 16.12», open to change. The same words. Recorded once. |
| The two corrections | In the database | The sale's by Лариса at MAIN's drawer, money in, naming MAIN's first count. The return's by Ліна at SECOND's drawer, money out, naming SECOND's first count. |
| The first counts after | Through the API; SECOND's opened by Ліна | Both still have no expected sum and no difference, nothing unexplained. SECOND's page lists Ліна's fix, «−900,00 грн», under «Що змінили після підрахунку»: nothing of a difference. |
| Today's closes | MAIN 1 000, SECOND 500 | «Мало бути 1 000,00 грн» and «Мало бути 500,00 грн», each its first count's, both «Збіглося до копійки»: the fixes moved no expected cash. |
| The reports | Today's; 15.12's; 16.12's | Today: MAIN cash +1 200 and card −1 200; SECOND, whose drawer paid the return, cash −900 and card +900. MAIN keeps the sale by card on 15.12 and the cash sale on 16.12. SECOND keeps its refund by card on 16.12. Nothing in the past days changed. |

The pages' consoles logged no errors.

**The first run's miss.** It stopped at the return: the script named
SECOND's own warehouse, and the API answered «Intact goods go back to the
warehouse they were sold from». The goods were sold from the network's
warehouse, which SECOND reaches, so naming another is refused, as the rules
say. The script was fixed and run again; the first run is kept beside it
as `first-run.md`.

## What it shows

- **A manager fixes a sale or a return taken before the first count as the
  owner does,** and only at the drawer that took the money: Лариса at
  MAIN's, Ліна at SECOND's.
- **A return taken at another store before either first count falls to
  the first count of the store that paid it back.** The fix names that
  count, moves nothing there, and «Звіт» counts it at that store, today.
- **#305's words hold for each store's own first count.**

**One thing seen, now a question.** SECOND's first count still shows its
card line as it was counted, «звірте з чеком терміналу −900,00 грн», after
the fix moved that refund to cash. So did MAIN's on 2026-12-17. Every close
freezes its card and transfer sums as counted, for comparing by eye with
the terminal's slip (ADR-0012 §4, points 9–10), and nothing says whether a
past close should also show them after later fixes. Asked as owner
question № 109 (`redesign/2026-11-19-owner-pack.md`, section 2и); now so
until answered.

## Not rehearsed

- **A debt's payment taken at another store** before either first count:
  its drawer is the store that took it, as a return's. Run later on
  2026-12-18, fixed by MAIN's manager and by the owner: it falls to the
  first count of the store that took it
  ([report](before-first-count-elsewhere-debt-rehearsal-2026-12-18-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
