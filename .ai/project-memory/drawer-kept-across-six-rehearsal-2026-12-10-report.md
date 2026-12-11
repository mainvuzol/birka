# A count kept across 06:00, read through the API, and the same day's next close — rehearsed 2026-12-10

Baseline: `55ab96c` (the gaps of 2026-12-07 rehearsed, merged as PR #275).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in one
run across a real 06:00 Kyiv: from 23:02 on 2026-12-09 to 06:01 on
2026-12-10. Of its 16 checks 15 held. The one marked as not held asked
the wrong thing of a field. What it was for held, on the page and through
the API (below). The app's code is main's, unchanged; nothing needed
fixing.

Evidence: [the run](../../output/verification/2026-12-10-drawer-kept-across-six/rehearsal.md),
with its script and the stand-in Telegram's calls (`telegram-calls.jsonl`)
beside it. Branch: `fix/sign-out-after-restore-1210`.

## Why this was next

The runs of 2026-12-09 ([report](drawer-gaps-rehearsal-2026-12-09-report.md))
saw a count kept across 06:00 on the seller's page only: the first run
stopped on its own sign-in before its reads. They listed two gaps as not
rehearsed:
- the figures of such a count, through the API, and that store's own
  close on the same business day;
- the day with no close in the bot's message to the owner.

The user chose this pair on 2026-12-09, after PR #275, with the sign-out
fix and owner pack № 102.

## How

The server is installed at main by the runbook's steps, as the runs of
2026-12-09 did. It uses the compose project `birka-edge-check`, with Caddy
on this Mac's loopback and nothing else published. The shop is made with
the child's warehouse. The phones are headless Chromium pages, a Pixel 7's
screen in Kyiv's time, opened without a Telegram version. The bot's
messages reach the stand-in Telegram of 2026-12-09. Before anything else,
the watcher's own `check_bot` reached it over TLS.

The people:
- Тетяна, a seller of `SECOND` (Магазин у ТЦ), who counts;
- Ліна, its manager, who gives money out;
- the owner, who gets the bot's messages and reads «Закриття».

**One thing was staged.** The store's first count was moved one business
day back in the database right after it was made (`business_day` and
`closed_at`, one day, printed in the evidence). That gave a day with trade
and no close before the count, as the first run of 2026-12-09 had over two
nights. The trade, the count before 06:00 and everything after it are the
app's own, on the real clock. The stand's containers were stopped from
23:02 to 05:40, because the power could go out from 01:00 to 06:00. The
database's volume was kept.

## What held

| Part | What was done | What held |
|---|---|---|
| 0, the business day of 09.12 (23:02) | `SECOND`'s first count, 500, by Тетяна, then moved to 08.12. Тетяна sells Марсель 48 from the child's warehouse, 2 100 cash. Ліна gives 150 out of the drawer for packets (through the API). Nobody closes. | «Перший підрахунок записано», «Продаж записано», the expense 201. The drawer reads: last close 08.12, not closed today, Тетяна may close it, no day unclosed yet. |
| 1, across the 06:00 of 10.12 | The stand starts again at 05:40. With no network, Тетяна counts the drawer at 05:53:32: 2 350, against 2 450. Her phone is back on the network at 06:00:22, the count 411 s old. She writes «Дала зайву решту». | Before 06:00: «Підрахунок ще не підтверджено», the count kept. After it: «Касу закрито · Магазин у ТЦ · Тетяна · закриття 10.12», «Нестача 100,00 грн», «Не закрито: 09.12 — цей день увійшов у це закриття.», «Чому не збігається? (обов’язково)». |
| 1, the close through the API | The owner reads the store's closes (a fresh sign-in). | `business_day` 2026-12-10; `closed_at` 06:00:22 Kyiv, the server's moment, not the count's; closed by Тетяна; counted 2 350, expected 2 450, difference −100. `unclosed_days`: 09.12, the day it was counted in. Its period runs from the first count's moment and holds the first count's 500, the 2 100 sold and the 150 given out; `reason_required`. |
| 1, the bot's word | — | At 06:01:10 the owner, and only the owner, gets a silent message: «Каса «Магазин у ТЦ», 10.12: нестача 100,00 грн. / Підрахунок: Тетяна, 06:00 — 2350,00 грн; мало бути 2450,00 грн. / Причина: «Дала зайву решту». / Не закрито: 09.12 — цей день увійшов у це закриття.» |
| 2, the same business day (06:01) | Тетяна sells Марсель 50, 2 200 cash, and opens «Каса». A second close of 10.12 is sent through the API as her phone would send it. | «Продаж записано». «Каса» reads «Сьогодні закрито о 06:00 · Тетяна», with the close's figures and her reason, and offers no «Закрити касу». The drawer reads closed today. The second close: 422 `ALREADY_CLOSED_TODAY`, `recorded: false`, naming the close of 06:00:22 and Тетяна. |
| 2, the owner's view | The owner goes to «Гроші» › «Закриття · Магазин у ТЦ». | «10.12 · Тетяна Нестача 100,00 грн 06:00 · порахували 2 350,00 · мало бути 2 450,00», then «09.12 — не закрито», then «08.12 · Тетяна Перший підрахунок». No console errors on the owner's page; Тетяна's are her page's requests while it had no network. |

The run's other message is the watcher's own «⚠️ Резервне копіювання ще не
налаштоване…», at 05:40, to the owner: this stand sets up no backups, as in
the runs of 2026-12-09.

## The check that asked the wrong thing

At 06:01 the script checked that the drawer read closed today, that
`may_close` was false, and that «Каса» offered no «Закрити касу». The
drawer read `closed_today: true` and `may_close: true`, so the check
failed. But `may_close` answers whether this person closes this store's
drawer while the store is in its state: a trading store's `cash:close`
(`may_close` in `backend/app/modules/cash/service.py`). It does not answer
whether a close can be made now. The page offers «Закрити касу» only when
`may_close` is true and the day is not closed yet (`frontend/src/cash/Cash.tsx`).
The runs of 2026-12-07 and 2026-12-09 read it the same way: «may be
closed» there meant this person.

What the check was for held:
- `closed_today: true`;
- no «Закрити касу» on her «Каса»;
- the second close refused with `ALREADY_CLOSED_TODAY`.

The script and its record are left as they ran.

## Findings

None in the app or the documents. What the run shows:
- **A count kept across 06:00 is, in every figure, the close of the day
  it reached the server.** Its day, its moment, the time in the bot's
  message and in «Закриття» (06:00, not the count's 05:53), and the day
  named as not closed (09.12, when it was counted) all follow the
  server's moment. This is ADR-0012 §7, as built.
- **That store cannot close again the same business day, and that day's
  trade waits for the next.** The 2 200 sold at 06:01 is in no close yet;
  it goes into the close of 11.12. Whether a count kept across 06:00
  should keep the day it was taken in is the owner's reading, owner pack
  [№ 102](redesign/2026-11-19-owner-pack.md), asked on 2026-12-09. Its
  question now also says that the message and «Закриття» show the time
  the count reached the server.
- **The bot names the day nobody closed** in the owner's message, in the
  page's own words.

## Not rehearsed

- **The close of the next business day (11.12)**, holding the trade of
  10.12 sold after the kept count's close. It would take another night.
  Rehearsed after an ordinary close, 10.12 to 11.12
  ([report](drawer-next-close-rehearsal-2026-12-11-report.md)).
- **A difference under 1 грн**, which the bot does not report (G41).
  Rehearsed the same night, the same report.
- **Telegram itself:** the stand-in answers as Telegram does for
  `getMe` and `sendMessage`, nothing more.
- **Telegram's MainButton:** the pages were opened without a Telegram
  version.

## CI

The rehearsal changed nothing in the app: only this report and the script
beside its evidence. The same branch carries the sign-out fix, with its
own tests.
