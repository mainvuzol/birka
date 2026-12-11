# The drawer's gaps of 2026-12-07: a count kept across 06:00, a day with no close, the bot's word to the owner and a manager's close — rehearsed 2026-12-09

Baseline: `115c4055` (the second store's drawer across 06:00, merged as
PR #274).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in two
runs. The first ran two nights across a real 06:00 Kyiv and stopped right
after it, on the script's own sign-in. Its two gaps were seen on the
phones; the API's figures for them were not read. The second ran the other
two gaps as their own pair in one sitting. All 21 of its checks held. The
app's code is main's, unchanged; nothing needed fixing.

Evidence: [the first run](../../output/verification/2026-12-07-drawer-gaps/rehearsal.md)
(and its start of 00:30, stopped for the power,
[stopped-for-power.md](../../output/verification/2026-12-07-drawer-gaps/stopped-for-power.md));
[the pair](../../output/verification/2026-12-09-drawer-close-bot/rehearsal.md);
each with its script and the stand-in Telegram's calls
(`telegram-calls.jsonl`) beside it. Branch: `docs/rehearsals-gaps-1207`.

## Why this was next

The user chose it on 2026-12-07, after PR #274, with the restore's gaps of
2026-12-06 and the kept work's other kinds. The second store's drawer
across 06:00 ([report](drawer-over-days-rehearsal-2026-12-07-report.md))
listed as not rehearsed: a difference at the close and the bot's word to
the owner; a close kept on a phone across 06:00; a whole day with no close
(`unclosed_days`); a manager closing the child store's drawer, and the
owner's view of both stores' days.

## How

Both runs install the server at main by the runbook's steps, as the second
store's rehearsal of 2026-12-03 did. They use the compose project
`birka-edge-check`, with Caddy on this Mac's loopback and nothing else
published. The shop is made with the child's warehouse. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without
a Telegram version.

The people:
- Тетяна, a seller of `SECOND` (Магазин у ТЦ), and Ліна, its manager;
- Оксана, a seller of `MAIN` (Магазин на Ринку);
- the owner, who gets the bot's messages.

**The bot's messages reach a stand-in Telegram.** The containers sit on an
internal network. On it, a stand-in answers as `api.telegram.org`, with a
certificate from the rehearsal's own authority. The watcher's container
trusts that authority beside certifi's bundle (a file mounted over the
bundle). The stand-in records each call: method, chat, text and whether it
was silent. Before anything else, the watcher's own `check_bot` reached it
over TLS.

**One close a business day decides the shape.** A store closes once in
each business day (06:00 to 06:00 Kyiv), and its first count is that day's
close.
- **The first run** (started 00:47 on 2026-12-08, the business day of
  07.12) made the first counts at once. The stores traded on 08.12 and
  nobody closed. The counts were then taken before the 06:00 of 09.12 and
  sent after it. Nothing was faked. Between parts the stand's containers
  were stopped, because the power could go out from 01:00 to 06:00.
- **The pair** (2026-12-09, 21:48) moved both first counts one business
  day back in the database right after they were made (`business_day` and
  `closed_at`, one day, printed in the evidence). That way both stores
  could close the same evening. That was the one thing staged. These two
  gaps cross no 06:00 and leave no day unclosed. Everything after the move
  is the app's own, on the real clock.

## What held

| Run, part | What was done | What held |
|---|---|---|
| 1, the business day of 07.12 (00:47, 08.12) | Each store's first count: 500 at `SECOND` (Тетяна), 300 at `MAIN` (Оксана). A cash sale at each: 2 100 from the child's warehouse, 2 300 from the shared one. | «Перший підрахунок записано» and «Продаж записано», each. |
| 1, the business day of 08.12 (09:00) | A cash sale at each store: 2 200 at `SECOND`, 2 400 at `MAIN`. Ліна gives 150 out of `SECOND`'s drawer for packets (through the API). Nobody closes. | The expense: 201. Each drawer reads: last close 07.12, not closed today, may be closed, no day unclosed yet. |
| 1, across the 06:00 of 09.12 | With no network, Оксана counts `MAIN`'s drawer at 05:44:04 (5 000). Ліна counts `SECOND`'s at 05:53:31 (4 550 against 4 650), from «Гроші» › «Каса · Магазин у ТЦ». Both phones are back on the network at 06:00:22. | Both banners say «Підрахунок ще не підтверджено», each count kept. Ліна's count, 410 s old, is recorded: «Касу закрито · Магазин у ТЦ · Ліна · закриття 09.12», «Мало бути 4 650,00 грн», «Порахували 4 550,00 грн», «Нестача 100,00 грн», «Не закрито: 08.12 — цей день увійшов у це закриття.», «Чому не збігається? (обов’язково)». Оксана's count, 978 s old, is not: «Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття.», with «Закрити касу» offered. The run stopped at its next step (below). |
| 2, the first counts | Each store's first count, as above, then moved to 08.12. | Each drawer reads: last close 08.12, not closed today, may be closed. |
| 2, today's trade (09.12) | A cash sale at each store: 2 100 at `SECOND`, 2 300 at `MAIN`. Ліна gives 150 out for packets (through the API). | Each «Продаж записано»; the expense 201. |
| 2, a manager closes the child store's drawer | Ліна, `SECOND`'s manager, goes to «Гроші» › «Каса · Магазин у ТЦ» › «Закрити касу» and counts 2 350, against 2 450. She writes «Дала зайву решту». | «Касу закрито · Магазин у ТЦ · Ліна · закриття 09.12», «Нестача 100,00 грн», 2 450 expected. Her page asks «Чому не збігається? (обов’язково)», with «Поки причину не записано, інші розділи недоступні.». Then «Причину записано» and «Причина: «Дала зайву решту» · Ліна». The close through the API: closed by Ліна, −100, no day unclosed. |
| 2, the bot's word, with a reason | — | Within the same minute the owner, and only the owner, gets a silent message: «Каса «Магазин у ТЦ», 09.12: нестача 100,00 грн. / Підрахунок: Ліна, 21:49 — 2350,00 грн; мало бути 2450,00 грн. / Причина: «Дала зайву решту».» |
| 2, a close with no reason | Оксана closes `MAIN`'s drawer with 2 650 against 2 600 and writes nothing. Her phone goes off the network. | «Касу закрито», «Надлишок 50,00 грн». No message in the first 12 minutes. At 22:05:53, 16 minutes after the close, the owner gets a silent message: «Каса «Магазин на Ринку», 09.12: надлишок 50,00 грн. / Підрахунок: Оксана, 21:49 — 2650,00 грн; мало бути 2600,00 грн. / Причину не вказано.» Every message of the run went to the owner, none to Ліна or Оксана. |
| 2, the owner's view | The owner goes to «Гроші» › «Закриття · {store}» for each store. | `SECOND`: «09.12 · Ліна Нестача 100,00 грн 21:49 · порахували 2 350,00 · мало бути 2 450,00» and «08.12 · Тетяна Перший підрахунок». `MAIN`: «09.12 · Оксана Надлишок 50,00 грн 21:49 · порахували 2 650,00 · мало бути 2 600,00 · причину не вказано» and «08.12 · Оксана Перший підрахунок». Her «Ще» reads «Ще — є що перевірити». No console errors on any of the four pages. |

## Findings

None in the app or the documents. What the runs show:
- **A count taken before 06:00 and sent within ten minutes after it is
  recorded, as the new day's close.** Ліна counted the drawer of 08.12 at
  05:53. It reached the server at 06:00:22 and became the close of 09.12.
  That close covers 08.12's trade and names 08.12 as «Не закрито». This is
  ADR-0012 §7, the business day by the close's moment at the server. By
  the same rule `SECOND` cannot close again on the evening of 09.12
  (`ALREADY_CLOSED_TODAY`), and that day's trade would go into the next
  close. The run did not reach that evening. Whether a count kept across
  06:00 should keep the day it was taken in is the owner's reading, asked
  as [owner pack](redesign/2026-11-19-owner-pack.md) № 102 on 2026-12-09.
- **A count over ten minutes old is refused, and its day goes into the
  evening's close.** These are ADR-0013 §9's words, as built.
- **The bot's word comes within the minute when the reason is written, and
  15 minutes after the close when it is not.** It is silent, it goes to
  the owner alone, and its time is the close's (21:49 both times).
- **A manager closes another store's drawer from «Гроші»**, and is asked
  for the reason as a seller is. The owner's «Закриття» shows the reason
  that is missing, not the one written.

## The first run stopped on its own sign-in

The script signed in to the API once, at 00:47 on 2026-12-08. A session
lasts 12 hours (`session_ttl_seconds`). Its first read after 06:00 on
2026-12-09, 29 hours later, was refused `SESSION_EXPIRED`. The phones'
pages were unaffected: they signed in anew when opened. The stand was then
removed as planned. That stopped the run before the reason, the bot's
messages, Оксана's evening close and the owner's lists. The pair signs in
again before every read.

The user asked on 2026-12-09 for checks in pairs, not four at once. The
other two gaps ran as their own pair the same evening.

## Not rehearsed

- **The figures of a count kept across 06:00, through the API**, and that
  store's own close on the evening after it. The first run's page text
  showed them; its reads did not run. Rehearsed on 2026-12-10
  ([report](drawer-kept-across-six-rehearsal-2026-12-10-report.md)).
- **A day with no close in the bot's message** («Не закрито: …» in the
  text sent to the owner): seen on Ліна's page in the first run, not in a
  message. Rehearsed on 2026-12-10, the same report.
- **A difference under 1 грн**, which the bot does not report (G41).
  Rehearsed 10.12 to 11.12
  ([report](drawer-next-close-rehearsal-2026-12-11-report.md)).
- **Telegram itself:** the stand-in answers as Telegram does for
  `getMe` and `sendMessage`, nothing more.
- **Telegram's MainButton:** the pages were opened without a Telegram
  version.

## CI

Only documents changed, and the scripts beside their evidence: no code,
script or test of the app.
