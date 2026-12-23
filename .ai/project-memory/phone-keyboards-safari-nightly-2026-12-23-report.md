# Telegram's buttons and the keyboard on a phone, Safari every night — 2026-12-23

Four points the user picked: look at the screens with a phone's keyboard up,
run every journey in Safari's engine each night, bring the owner's day sooner
on a weak line, tidy CI's journeys. No server code, migration, right or rule
of the shops changes.

## Nothing Telegram says on a phone reached the app

Found on the way, and the most important thing here. Telegram talks to a Mini
App in two ways: its web version sends the page messages; on an iPhone, on
Android and on a computer the application calls the page by name
(`window.TelegramGameProxy.receiveEvent`, `window.Telegram.WebView
.receiveEvent`, read in Telegram's own sources). The SDK makes those names
only when it is told to (`defineEventHandlers`), and the app never told it.
The journeys play the web version, so all of them passed.

So in Telegram on a phone the app would have heard nothing: not a press of
Telegram's big button — in 26 of the app's files a screen gives it its main action,
«Так, закрити» of the till among them — nor «Назад», nor the change of
theme or height, nor the answer to Telegram's own question before an order is
cancelled.

Now `connectTelegram()` makes the names first (`frontend/src/shared/
telegram.ts`). Two journeys call the page as an iPhone and as Android do:
its height, «Назад» out of the count, «Так, закрити» by the big button. Both
fail without the line.

**Not seen on a real phone in Telegram:** part 5 of the [real-phone
card](phone-test-card-uk.md), new.

## The keyboard

Two stand-ins for Telegram's window were written from its sources and given
the app: one on iOS in the simulator (iPhone 17 and the small iPhone SE), one
on Android 17's own web view in the emulator — the app's first run on Android
itself. Both open the phone's real keyboard. Telegram cuts the page by it and,
on an iPhone, scrolls until the field stands just above it.

Then every journey with stand-in data ran in Chrome with such a keyboard
raised at each text field, 331 px left of the page as on an iPhone SE, and
what could be seen was written down
([every field](../../output/verification/2026-12-23-phone-keyboards/fields.txt)).
Of the 27 fields measured before the change 18 were covered, or left a search
under 100 px for what it found. After it, 95 were measured and none is
covered; three more, an invoice's reasons, were looked at by hand.

| Found | Now |
|---|---|
| A search stood just above the keyboard and what it found lay under it: 63 px left on «Продаж», 44 on «Моделі», 68 on «Прийшов товар». A seller typed «лор» and saw nothing | The search goes to the top of the page, 271 px left for what is found |
| In a sheet the field could stay under its own button, or below the screen: «Чому списуємо», «Скасувати накладну», «Нова модель», the supplier's name, the customer's name and phone | The sheet's inside scrolls to the field, its label and ring whole |
| On a short page a search has nowhere to scroll until its answers come, and they came under the keyboard | It is lifted again as they make the page longer |
| Telegram scrolled the page behind an open sheet, and it stayed there | The page is put back where it was |
| Telegram calls the height over the keyboard steady, so the sheet and the result's screen shrank by it, and the day's tag folded | The steady height is kept as it was before the keyboard |

One rule for every field, in one place (`frontend/src/shared/keyboard.ts`):
as the keyboard comes, or the cursor goes to another field, what is typed is
brought in sight, once more half a second later, after Telegram's own scroll,
and a search again as its answers come — never against a finger that has
scrolled since. The menu goes by the same
place.

## The owner's day

The user was told that the figures of «Сьогодні» take 3–5 s to arrive on a
slow line for an owner of five stores. **That was wrong, and most of it was
the measuring:** the stand-in spoke HTTP/1.1, where Caddy speaks HTTP/2, and
Chrome's throttling bills every small answer as a whole packet. On a line
slowed byte by byte the same 38 requests, 12 kB, take 0.5–1.9 s. Asking for
several stores at once on the server would have saved a part of that, for
seven changed endpoints. It was not done.

The day is of every store, whichever is chosen, so it is read while «Де ви
сьогодні?» stands (`frontend/src/today/DayAhead.ts`): the same requests, none
asked twice. Seconds from the tap on the store to the last figure
([figures](../../output/verification/2026-12-23-phone-keyboards/day.txt)):

| Line | Before | Now, two seconds at the door | Now, 0.7 s at the door |
|---|---|---|---|
| 1.6 Mbit/s | 0.5 | 0 | 0 |
| 400 kbit/s | 1.3 | 0 | 0.1 |
| 200 kbit/s | 1.6 | 0 | 0.7 |
| 120 kbit/s | 1.9 | 0 | 0.9 |

A seller has no such day and asks nothing more.

## CI

- **Every journey in Safari's engine each night** at 03:30 Kyiv time
  (`.github/workflows/nightly-safari.yml`), in eight parts, on main. A failed
  journey is run up to twice more: only one that fails three times fails the
  night, and one that passed again is listed as flaky. GitHub mails a failed
  night to whoever last changed its schedule. A pull request that changes the
  night runs it, so this one does. The job itself is now one file for both
  (`.github/workflows/e2e.yml`).
- **Main was red after #329**, its pull request green: one journey in the
  iPhone's part tapped a list's «⋯» in the instant the banner «Сервер не
  відповідає» went and the page moved up by it. The journey waits for that
  now; the app is as it was.
- **The warning «Duplicate Queries found»** came from four files' stand-in
  data, which gave two stores one and the same close. Each store has its own
  now, and the warning is gone from their 69 journeys.
- **The parts are even again:** about 13 minutes each where they took from 12
  to over 15, by weights read out of five runs' logs
  ([how](ci-parallel-report.md)). Each part now ends its log with its files'
  seconds, for the next time.

- **A journey could hang after it had passed,** in Safari's engine about one
  time in ten: a read the page had let go is never answered there. The shared
  setup waits five seconds for such, not for ever; 48 runs of 48 pass. Twenty
  places in the journeys had the same endless wait of their own, and one hung
  on the pull request's first run: all go by the shared one now (`unrouted` in
  `e2e/fixtures.ts`). An endless wait also hid whatever else had failed.
- **The first run on GitHub found four more,** all in the journeys, each made
  to happen here first and gone after:
  - the design journey refused the lists only once the store was open, when the
    owner's day, now read at the door, could be there already;
  - four journeys of «Ще надсилаємо…» let the clock run on between the press
    and their own count to 2.9 s, so a slow machine passed 3 s. The clock
    stands still from the press now;
  - «Повернути» was tapped sooner than the 0.7 s in which it lets a tap go, on
    purpose, as a double tap's second half. The journey goes past that now;
  - the sum of 120 000 grn was measured in the machine's own wide face when the
    shipped one came late. It is measured in the shipped one now.

## Checks

- **Every journey in Safari's engine, once, on #329's code:** 1 386 passed,
  21 did not. Of these 20 pass alone or on a fresh database (the halves ran
  at once, on one database, on a busy laptop); the last, `backups`, counts
  the stand's own older nights. No fault of the app was among them.
- **Every text field with a keyboard up,** stand-in journeys and those that
  write to the database: see the table above. The survey holds a journey
  still while it measures, and eight journeys failed by that or by a crowded
  database; all eight pass without it.
- **Changed files, after the last change:** `cash-close`, `cash-correct`,
  `cash-history`, `cash-polish`, `till-search`, `till-tray`, `today` 146
  passed in each engine; `openings-file` 19 in each, on fresh data;
  `models` 42 in each; `catalog` and `suppliers` 63 in Chrome's; `stores`
  14 in each.
- **After the first run's fixes,** every file they touched, on fresh data: in
  Chrome's engine `outage` 222, `credits-debt`, `design-system`,
  `telegram-rules` and `first-sign-in` 121, `goods-places`, `model`,
  `supplier-invoices` and `till-first-days` 66, `stocktake` and `catalog` 57,
  `today` 45, `openings-file` 19; in Safari's `credits-debt` and
  `design-system` 98, `today` 45, `openings-file` 19. All passed.
- **Four new journeys,** 1 411 in all. Eleven faults put in on purpose, each
  caught.
- Backend unit tests 2 197 passed; ESLint, TypeScript, Ruff, mypy, the
  architecture contracts and the build clean.

## Not done

- Nobody has seen this in Telegram on a real phone.
- With the shipped face missing or late, a debt of 120 000 grn on a 360 px
  phone breaks inside its kopecks: «120 000,0» and «0 грн» under it. Nothing is
  cut off, and it was so before this change; the owner's day already keeps its
  kopecks whole. Left as it is until the user decides.
- The whole set was not run again on this branch; CI does that.
