# A blocked store: its buyer paying at another store's till, and cash put into its drawer kept there — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 10 checks held on the second run. The first ran
to its end, every fact held, but four checks failed on the script (kept
beside it). The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-blocked-elsewhere/rehearsal.md),
its [first run](../../output/verification/2026-12-13-blocked-elsewhere/first-run.md),
and the script beside them. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The blocked store's money of the same night held a kept expense and a kept
payment of a debt, and left two items unrun
([report](blocked-money-rehearsal-2026-12-13-report.md), «Not rehearsed»):
- the buyer's debt paid in MAIN while SECOND is blocked;
- «Розмін», cash put into the drawer, kept there.

The user asked, after PR #286 was merged, for as many items as the night
allows, one by one.

Owner decisions 2026-10-01: a debt is paid in the store that sold while it
trades, and in any store of the network that trades while it does not. The
other store finds it only by the buyer's whole phone (2026-10-10), and the
debt stays the selling store's. «Розмін» is a movement of the drawer, which
asks whether the store trades before anything else (`cash/service.py`), so
it was expected to be held as the expense was.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The blocked store's two
counts of the same night are loaded for its install, people, phones, the
block and the drawer's count; «Розмін» is the 2026-12-12 steps' («Гроші» ›
«Каса · …» › «Внести в касу»), the payment the till's «Внесок».

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   takes two Марсель 48 into SECOND's own warehouse and sells one on credit
   to Олена Винна: 2 600, 600 paid now, 2 000 owed. On her page Зоряна, a
   seller of SECOND alone, makes SECOND's first count, 500.
2. **Kept.** With no network, Ліна puts 500 «Розмін» into SECOND's drawer.
   The owner blocks SECOND, «Перевірка в магазині у ТЦ».
3. **Back on the network.** Ліна's page, then her app opened again.
4. **Paid elsewhere.** While SECOND is blocked, Оксана, a seller of MAIN
   alone, at MAIN's till: «Внесок», Олена's whole phone, «Шукати за цим
   номером», her debt, 300, «Готівка».
5. **SECOND trades again** («Перевірку закінчено»). Ліна's app is opened in
   SECOND.

The first run (from 01:12) went through every part, and each fact held, as
its queries and the pages' words show. Four checks failed on the script:
- psql drops the trailing space of «0 », so «no movement» read «0» where
  the check looked for «0 » (three checks);
- the till's heading «Магазини, що не працюють» reads in capitals in the
  page's words (`t-label`).

The second (from 01:13) has the checks fixed.

## What held

| Part | What was done | What held |
|---|---|---|
| Debt | Ліна, through the API | Олена owes SECOND 2 000. |
| First count | Зоряна on her page | «Перший підрахунок записано», 500; no movement of the drawer. |
| Kept | Ліна's «Розмін» with no network, 01:14:57 | «Внесення ще не підтверджено» on her page; the server holds no movement. |
| Block | The owner, with a reason | SECOND `BLOCKED`. |
| Back on the network | Ліна's page | Sent once and refused (403): nothing recorded. Her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.». |
| Opened again | Ліна's app | SECOND's plate, «Магазин заблоковано власником з 13.12.2026»; no sections. Still kept. |
| Paid elsewhere | Оксана at MAIN's till | Her number first: «За цим номером у цьому магазині боргів немає. Внесок приймає магазин, де продали.», then «Борг магазину, що зараз не працює? Шукати за цим номером». Under «Магазини, що не працюють»: Олена Винна, «Магазин «Магазин у ТЦ»», 2 000,00. Paid: «Внесок записано», «Внесок 300,00 грн прийнято готівкою. Залишок боргу 1 700,00 грн.» One payment (201); the database has it on SECOND's debt, taken by MAIN. |
| Trades again | Ліна's app opened in SECOND | Sent once by itself: «Внесення записано один раз: 500,00 грн.» One movement, in, 500. Her phone keeps nothing. Олена still owes 1 700. |

The pages' consoles logged only Ліна's requests with no network and the
refusals (403) while SECOND was blocked.

## Findings

None. What the run shows:
- **A blocked store's buyer pays at another store's till** while it is
  blocked, as the owner decided: found by the whole phone alone, taken by
  that store, the debt left the blocked store's.
- **A blocked store holds a kept «Розмін»** as it holds an expense (the
  same movement, the other way), and sends it once when it trades again.

## Not rehearsed

- **The payment at MAIN's drawer:** that MAIN's close counts the 300 Оксана
  took, and SECOND's does not, was not read. Rehearsed later that night
  ([report](elsewhere-lands-rehearsal-2026-12-13-report.md)).
- **The blocked store's own list of the debt** («Покупці» of SECOND) after
  it trades again, with the payment taken by MAIN: not opened on a page.
  Rehearsed later that night, the same report.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
