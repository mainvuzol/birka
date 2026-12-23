# The app as an iPhone runs it, on older phones and on a weak line — 2026-12-23

Four points the user picked: run the journeys in Safari's engine, serve older
phones, measure the opening on slow internet, and make Escape work in every
sheet. No server code, migration, right or rule of the shops changes.

## What was wrong, and is fixed

| Found | Where it showed | Now |
|---|---|---|
| Safari names a request's own timeout «AbortError», not «TimeoutError». The app went by the name | On every iPhone: a stock list that took over 60 s said «Невідомо, чи збережено список…» instead of «Сервер ще не відповів…», and the server was counted as gone | Asked of the timer itself, whatever the browser calls it (`shared/api.ts`) |
| Safari gives a tapped button no cursor, so a closing sheet had nowhere to put it back | On an iPhone and in Telegram on a Mac: VoiceOver lost its place after every sheet | The last button tapped is remembered (`shared/cursor.ts`); every sheet goes back to it |
| Escape was heard only while the cursor stood in the sheet | On a computer: nothing happened once the field was shut, for example after a lost answer, and Tab began from the page's start | Heard wherever the cursor is, by the top sheet alone; a shut field leaves the cursor on the sheet (`shared/Sheet.tsx`) |
| `AbortSignal.timeout` is missing before iOS 16 and Chrome 103 | iPhone 6s, 7 and the first SE: no request ever left the phone | The same by hand where it is missing (`shared/timeout.ts`) |
| The bundle was built for iOS 16.4 and Chrome 111 | Phones between the two saw «Застосунок не завантажився» and the server blamed | Built for iOS 15.4 and Chrome 93; an older one is told what to update, and the app does not half-open there (`src/start.js`) |
| The words «Сервер не відповідає. Продавайте на папері…» came after 8 s by the clock | On a weak line, the server well and the app on its way | At once when a file failed, or after 20 s with nothing coming; «Завантажуємо застосунок…» from the third second |
| The styles held everything drawn until they came | A blank screen for the first seconds of a slow open | They hold nothing; the app puts them on before it draws itself, and never opens without them |

## The opening, measured

The built app in Chromium, its processor slowed four times, five lines as
Chrome's own tools imitate them. Seconds until the app is drawn, nothing kept
on the phone:

| Line | Before | After | The server blamed before | The server blamed after |
|---|---|---|---|---|
| 4G, 9 Mbit/s | 0.5 | 0.5 | no | no |
| 3G, 1.6 Mbit/s | 2.2 | 1.8 | no | no |
| Weak 3G, 400 kbit/s | 8.0 | 6.6 | no | no |
| EDGE, 200 kbit/s | 15.4 | 12.5 | from 13 s | no |
| EDGE, 120 kbit/s | 25.3 | 20.5 | from 16 s | no |

The first open brings 280 kB instead of 351: the image packs each script and
style by Brotli once (`frontend/scripts/pack.mjs`), and Caddy sends that to a
phone that takes it, gzip to the rest. A later open takes under a second on
every line, as before: the phone keeps the files.

## The journeys in Safari's engine

Playwright's WebKit 26.6 with an iPhone 15's profile
(`BIRKA_E2E_ENGINE=webkit`); the browser is kept beside the other one in the
runtime folder, nothing installed on the computer.

- 1 385 journeys run once on the code before the fixes, in two halves at the
  same time on one database: 1 345 passed, 40 did not.
- Of the 40: the two faults above; what the test tool cannot do there (the
  mouse's wheel, reading the clipboard, Safari's own Tab, which passes
  buttons by); a phone 659 px high, where the day's tag is folded by design;
  the font's name written without quotes; and state the halves left each
  other. The journeys that took Chrome's ways for every phone's were
  corrected; no rule of theirs was loosened.
- Run again after the fixes: see «Checks».

In iOS 27's own Safari, on a simulator, with one file of the app held back
for 12 s at a time: «Завантажуємо застосунок…» stands while the styles or the
code are awaited, and the app then opens whole. A too old phone's words fit.

CI has one part more, «end to end as an iPhone»: seven files where the engine
proved to differ. Its web server job now asks for the packed files and
compares them with the plain ones.

## Checks

- Eight new journeys (`e2e/start.spec.ts`), 1 407 in all. Each fix was taken
  out in turn and its journey failed without it.
- Safari's engine, after the fixes: CI's seven files, 100 journeys; and every
  journey that had failed, run again. One still fails, `backups.spec.ts:93`:
  it counts the nights kept by the test database, which has more of them
  after a second seed. The other journeys were not all run a second time.
- Chrome's engine: the files that touch a sheet, the opening, an outage or
  the cash screens, about 1 170 journeys, all pass. Six of
  them only on fresh data or one at a time: they share one test database. CI
  runs all 1 407.
- Two of the tests' own races, there before this work, showed on a busy
  machine and are closed: a tap on «Гроші» sent as its rows moved
  (`fixtures.ts`), and a cash count that opened before the menu was looked
  for (`cash-kept.spec.ts`). No rule of either journey changed.
- 2 195 backend unit tests, types, lint, the image's build and Caddy's
  answers on Docker: a script comes as 156 kB of Brotli or as gzip, and is
  the same file unpacked.

## Not covered

- A real phone in Telegram, iPhone or Android: [the phone
  card](phone-test-card-uk.md).
- A real iOS 15 or an old WebView. There is none here: the missing features
  were taken out of new engines, and the build was told the old versions.
- A line under about 110 kbit/s: nothing may finish within 20 s, and the
  server's words still come while the app is on its way. It opens after them.
- CI's WebKit is Linux's. If a tapped button takes the cursor there, only the
  journeys that tap as Safari does watch for that fault.

## For the owner

Three short texts, as built, wait for her reading: [owner
pack](redesign/2026-11-19-owner-pack.md) № 116.

Evidence: [`output/verification/2026-12-23-iphone-slow-line/`](../../output/verification/2026-12-23-iphone-slow-line/README.md).
