# Two managers' expenses named for a past close, typed after a close going back loses — rehearsed 2026-12-12

Baseline: `8ed6994` (main, PR #283).
Status: rehearsed on a laptop, in Docker, on real pages of the app, late in
the evening of 2026-12-12. All 12 checks held on the first run. The app's
code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-lost-close-expense/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212e`.

## Why this was next

The «Розмін» run that evening
([report](kept-change-past-close-rehearsal-2026-12-12-report.md)) recorded
a manager's expense named for a past close once, typed before the next
close. It listed two cases as not rehearsed: such an expense typed after a
close that going back loses, and one naming that lost close itself. The user
chose this pair second on 2026-12-12, after PR #283.

A movement sends the newest close its screen showed (`after_close_id`) and
the close it is named for (`for_close_id`); the server refuses either one
unknown before its command's lookup (`cash/service.py`, `record_movement`:
`_closes_of`), so each phone was expected to keep its own and wait, as the
«Розмін» did.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The «Розмін» script of
that evening is loaded for its install, people, phones, night, going back,
the drawer's count and «Коли?».

1. **Installed at main, used through the API.** On phones: MAIN's first
   count (Оксана) and a close (Віра), 300 each, each moved a business day
   back, as that run did: the closes of 10.12 and 11.12. A night; the
   owner's computer collects it.
2. **After the night.** Оксана closes the day, 300: the close of 12.12.
   Then two managers of MAIN reach the drawer through «Гроші» › «Каса · …»,
   «Видати з каси», «Витрати», and press «Видати …» with no network.
   «Коли?» offers «Після останнього закриття» and the three closes:
   - **H.** Олена's 200, «фарба для вітрини», «До закриття 11.12», a close
     the night holds.
   - **L.** Лариса's 150, «лампочки в примірочну», «До закриття 12.12», the
     close going back loses.

   (phones.mjs has no select: «Коли?» is set through the page, as a
   person's choice would set it.)
3. **Going back whole** to the night by the server runbook's block as
   printed (13.8 s): the close of 12.12 is lost.
4. **Each page back on the network.** The drawer's kept commands are sent
   again by the page itself.

## What held

| Part | What was done | What held |
|---|---|---|
| Night | Collected | Two closes, 10.12 and 11.12; no movement. |
| After it | Оксана's close; H and L with no network | The close of 12.12 recorded. «Коли?» set as each manager chose. «Видачу ще не підтверджено» on both pages; the server holds three closes and neither expense. |
| Going back | The block as printed | The night's state: two closes, no movement. |
| H | Back on the network | Sent and refused (404, a close it names unknown): nothing recorded. Her phone keeps it and waits. Her drawer reads «Каса відкрита · останнє закриття 11.12, 18:42 · Віра»; the kept «Видача 200,00 грн · Витрати — сервер не відповів…» under it. |
| L | Back on the network | The same: sent, refused (404), nothing recorded, kept, waiting. |

The pages' consoles logged only their requests with no network and the
refusals (404).

## Findings

None that needed fixing. What the run shows:
- **An expense typed after a close that going back loses waits,** whichever
  close it is named for: one the night holds, or the lost close itself.
  What decides is the newest close its screen showed. Owner pack № 93's (а)
  holds for it, as for the expense, the «Розмін» and the close typed after
  such a close
  ([report](kept-expense-close-rehearsal-2026-12-12-report.md)).
- **Its screen meanwhile shows the drawer as the server has it again:** the
  night's last close, with the kept expense below it. Before going back the
  same screen read «Сьогодні закрито о 18:43 · Оксана»; that close is gone
  from it now, and nothing on it says so.

## Not rehearsed

- **The same typed before any close the night does not hold, naming a lost
  close:** the drawer would show no close newer than the night's, so it
  cannot name one going back loses; nothing to run.
- **An expense with no close chosen** («Після останнього закриття») typed
  after the lost close: it names that close as the newest shown, as the
  expense run of that afternoon did, and waited there
  ([report](kept-expense-close-rehearsal-2026-12-12-report.md)); not run
  again.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.
