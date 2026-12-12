# «Розмін» and a manager's expense on a past close, each kept across going back whole — rehearsed 2026-12-12

Baseline: `6b1642f` (main, PR #282).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
evening of 2026-12-12. All 14 checks held on the first run. The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-change-past-close/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212d`.

## Why this was next

The expense and close run that afternoon
([report](kept-expense-close-rehearsal-2026-12-12-report.md)) listed two
drawer movements as not rehearsed:
- «Розмін» (cash put in) kept after a close that going back loses. It takes
  the expense's path: refused for an unknown close (`cash/service.py`,
  `record_movement`: `_closes_of`) before its command's lookup, saying
  nothing of what was recorded;
- a manager's expense named for a past close (`for_close_id`) kept across
  going back.

The user chose this pair second on 2026-12-12, after PR #282.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The expense and close
script of that afternoon is loaded for its install, people, phones, the
drawer's count, its day moved back, the night and going back.

1. **Installed at main, used through the API.** Before the night, MAIN's
   first count (Оксана, 300) and a close (Віра, 300), counted on their
   pages, each moved a business day back as that run did: 10.12 and 11.12.
   A night; the owner's computer collects it.
2. **After the night**, two managers of MAIN reach the drawer through
   «Гроші» › «Каса · Магазин на Ринку» (a manager's bar has no «Каса»):
   - **Олена**, before the next close: «Видати з каси», «Витрати», 200,
     «На що», and «Коли?» set to «До закриття 11.12». It offered «Після
     останнього закриття», «До закриття 11.12» and «До закриття 10.12».
     phones.mjs has no select, so «Коли?» was set through the page as
     choosing it would. «Видати 200,00 грн» pressed with no network: kept.
   - Оксана closes the day, 300, on her page.
   - **Лариса**, her app opened after that close: «Внести в касу», 500,
     «Внести 500,00 грн» with no network: kept.
3. **Going back whole** to the night, by the server runbook's block as
   printed (13.9 s), nothing listed at its `# here` lines. Оксана's close of
   the day is gone with the rest.
4. **Case R**, Лариса's page back on the network, then **case P**, Олена's.
   The drawer's kept commands are sent again by the page itself.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | Two closes on the pages, a day back each; the night | The night holds the first count (10.12) and the close (11.12), no movement. |
| Kept | Олена's 200 «До закриття 11.12»; Оксана's close; Лариса's 500 | «Видачу ще не підтверджено» and «Внесення ще не підтверджено». The server holds three closes and neither movement. |
| Going back | The block as printed | The night's state: two closes, no movement. |
| R, «Розмін» | Лариса's page back on the network | Sent by itself, refused (404, the close it names unknown); nothing recorded. Kept: «Внесення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть.» «Перевірити внесення» pressed three times, refused each time; from the third miss, «Зверніться до менеджера: нехай перевірить, чи записано.» Still kept. Meanwhile «Сьогодні», «Продаж» and «Замовлення» are unavailable on her phone; «Гроші» and «Ще» are not. |
| P, the past close | Олена's page back on the network | Sent once by itself, recorded once: «Витрати», 200, against the 11.12 close, not moved. «Видачу записано один раз: Витрати, 200,00 грн — до закриття 11.12.»; her phone keeps nothing. |

The pages logged their requests while they had no network, and Лариса's
four refusals (404); nothing else.

## Findings

None new. What the run shows:
- **«Розмін» typed after a close that going back loses waits on its
  phone**, as the expense did that afternoon, and as owner pack № 93's (а)
  has it. Nothing in the app lets it go. № 93 says so now. A manager's bar
  is held one section further than a seller's was: «Сьогодні» too.
- **The words ask a manager to turn to a manager.** «Зверніться до
  менеджера…» is said whatever the role (`cash/errors.ts`,
  `keptUnconfirmed`), here to Лариса, who is one. Written down for the next
  review of the words, as the refused «Завершити»'s were
  ([report](role-leftovers-rehearsal-2026-12-12-report.md)); not asked as a
  question.
- **A manager's expense named for a close the night holds is recorded once
  against it**, its result naming that close.

## Not rehearsed

- **An expense named for a past close, typed after a close that going back
  loses:** the movement names that lost close too (`after_close_id`), so
  the server would refuse it as it refused the «Розмін»; not run. Run later
  that evening: it waits ([report](kept-lost-close-expense-rehearsal-2026-12-12-report.md)).
- **A past close named that going back loses:** not run. Run later that
  evening: it waits too (the same report).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
