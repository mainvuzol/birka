# A blocked store's close across a real 06:00 and the evening's close after it; a launch older than its hour — rehearsed 2026-12-19

Baseline: `de9f78c` (main, PR #311).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in one
run from 04:55 to 06:03 Kyiv on 2026-12-19, across a real 06:00. Of its 12
checks 11 held. The one marked as not held asked for words the app does not
mean to show there: what it was for held (below). The app's code is
main's, unchanged. Nothing in the app needed fixing.

Evidence: [the run](../../output/verification/2026-12-19-past-six-old-launch/rehearsal.md)
and the script beside it.

## Why this was next

Two items were left because only a real night shows them:
- **The evening's close after a block that outlasts 06:00,** with the
  server's clock past it. On 2026-12-13 one phone's clock was moved to
  06:05; the server's stayed at 01:17, and no close followed
  ([report](blocked-drawer-hours-rehearsal-2026-12-13-report.md), «Not
  rehearsed»).
- **A launch payload older than its hour.** On 2026-12-04 each reopening
  signed afresh
  ([report](going-back-pages-rehearsal-2026-12-04-report.md), «Not
  rehearsed»).

The sweep of 2026-12-19 put them together; the user picked the pair as
«C».

The rules:
- A close reaching the server over ten minutes after it was counted is
  refused (`COUNT_IS_STALE`, G31). `close_day` asks whether the store
  trades first, then the count's age.
- The page's words then depend on the drawer's day of the count and of
  now, 06:00 to 06:00 (`staleToday`, owner decision 2026-10-21, В3). Of
  another day: «Підрахунок не записано — він дійшов надто пізно. Закрийте
  касу, як завжди, увечері: цей день увійде в те закриття.»
- The launch data Telegram signs is taken for an hour
  (`telegram_init_data_max_age_seconds`, 3 600); the session it gives
  lasts 12 hours (owner, 2026-10-03). The app sends the launch data once;
  reloading the page sends it again, and «A new launch from Telegram signs
  them in again, and so does reloading the page within its launch data's
  hour» (`App.tsx`).

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992: headless Chromium
pages, a Pixel 7's screen in Kyiv's time. The run of 2026-12-13 is loaded
for the install, people, phones, the block and the kept close. The script
waited until 04:55 to start, so that the block would cross 06:00.

1. **Installed at main.** Зоряна, a seller of SECOND, makes its first
   count, 500, on her page; it is moved a business day back, as on
   2026-12-13. Through the API, Тетяна sells for 1 500 in cash before
   06:00.
2. **C2, the launch.** Оксана, a seller of MAIN, opens her app from a
   launch Telegram signed 55 minutes before. Past the launch's hour she
   taps «Каса». The page is reloaded, its launch kept in its address. Then
   a new launch from the bot.
3. **C1, the block.** At about 05:45 Тетяна closes SECOND's drawer with no
   network, counting 2 000. The owner blocks SECOND; her page is back on
   the network. After 06:00 by both clocks, the owner lets SECOND trade
   again, and Тетяна's app is opened there.
4. **C1, the evening.** Тетяна sells for 1 000 in cash and closes the
   drawer counting 3 000.

**Staged, and only so:** Оксана's launch dated 55 minutes back, signed with
the tests' bot token as the phones' driver signs every launch. The driver
is the 2026-12-04 `phones.mjs`, copied at the run's start into the work
directory with a launch's age (`launched`) and a page reload (`reload`).
The first count moved a business day back. The server's and the phones'
clocks ran as they are.

## What held

| Part | What was done | What held |
|---|---|---|
| Installed | Зоряна's first count, 500, a business day back; Тетяна's sale of 1 500 at 04:55:30 | SECOND's close № 1, an opening, on 17.12. The sale on the drawer's day 18.12. |
| C2, signed in | Оксана's app from a launch signed at 04:00:30, opened at 04:55:31 | `POST /auth/telegram` 200: her sections shown. |
| C2, past the hour | «Каса» at 05:01:33, the launch 61 minutes old | `GET /cash/drawer` 200, nothing refused: the session the launch gave goes on. |
| C2, reloaded | The page reloaded at 05:01:40, its launch kept in its address | The sign-in sent again with that launch: 401, `INVALID_INIT_DATA`; the API logged `identity.sign_in_refused`, `reason` `expired`, `counted` true. Her sections gone. The page: «Бірка · Вхід через Telegram · Відкрийте застосунок знову кнопкою в боті вашого магазину. · Спробувати ще раз». |
| C2, a new launch | Opened again from the bot | 200: signed in. |
| C1, kept | At 05:44:01 Тетяна closes the drawer with no network, 2 000 | «Підрахунок ще не підтверджено» on her page; the server holds only the opening. |
| C1, blocked | The owner blocks SECOND; her page back on the network | Her close sent once, refused (403); «Магазин заблоковано власником: операції в ньому зупинено.»; her phone keeps it. |
| C1, past 06:00 | At 06:02:00 SECOND trades again; her app opened there | Her close sent once, refused (422) as too late, 18 minutes after its count: nothing recorded. Her page: «Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття.», above «Каса відкрита · останнє закриття 18.12, 04:55 · Зоряна» and «Закрити касу». |
| The evening | A sale of 1 000 at 06:02:05; «Закрити касу», 3 000 | «Касу закрито · закриття 19.12 · Мало бути 3 000,00 грн · Порахували 3 000,00 грн · Збіглося до копійки», and «Не закрито: 18.12 — цей день увійшов у це закриття.» In the database: close № 2 of 19.12, expected 3 000, counted 3 000; no close of 18.12. The sales: 1 500 on 18.12, 1 000 on 19.12. |

The pages' consoles logged only the failures the run made: two loads with
no network, the block's 403s, the stale close's 422 and Оксана's refused
sign-in.

**The check that did not hold.** The script expected the session-ended
words, «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті.»,
after the reload. The app says them when a token it holds is refused. A
launch refused at the sign-in has no token yet, and the app answers it with
«Відкрийте застосунок знову кнопкою в боті вашого магазину.», for launch
data «taken for an hour only, or not signed by the shop's bot» (`App.tsx`,
redesign P1-3). That is what her page said, and the bot's button signed her
in. The run needed a real 06:00 and was not repeated; the script is kept as
it ran.

## What it shows

- **A blocked store's close kept across a real 06:00 is refused as too
  late, and the page says to close in the evening,** with the server's
  clock past 06:00 too. The evening's close takes the lost day in: it
  expects the first count's 500, the lost day's 1 500 and the new day's
  1 000, is the new day's, and names the lost day, «Не закрито: 18.12 —
  цей день увійшов у це закриття.»
- **A launch older than its hour gives no session,** but a session it gave
  within its hour goes on past it. A page reloaded later sends the old
  launch again and is refused; it asks to open the app from the bot, which
  signs in.

**Seen, not pressed.** «Спробувати ще раз» stays beside those words. It
sends the same launch again (`App.tsx`, `reread`), refused while it is past
its hour, and each refusal is counted for the watcher's «sign-ins failing»
(`SIGN_IN_FAILING`: refused for 10 minutes, 3 times, none succeeding since).
The words above it say what to do. Whether it stays is the owner's
question № 110 ([owner pack](redesign/2026-11-19-owner-pack.md)).

## Not rehearsed

- **Twelve hours:** the session was not left to run out; its end was
  rehearsed with a session of 180 s on 2026-12-04.
- **A phone in Telegram:** Chromium pages, as before; Telegram's own
  reload of a Mini App was not used.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
