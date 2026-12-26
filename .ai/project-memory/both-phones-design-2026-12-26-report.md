# Both phones and the design — 2026-12-26

The user's pick after #332: walk every section on an iPhone and an Android
phone, check the design, fix what is found. No migration, right or rule of
the shops changes.

## The walk

Two iPhones' simulators (iPhone 17 and the small iPhone SE, both iOS 27.0)
and an Android 17 emulator (web view 149) at a Pixel 9's size and at
360×640, each in a stand-in for Telegram's window
([what was pressed and measured](../../output/verification/2026-12-26-both-phones-design/README.md)).
The built app was sent with the production server's headers.

| Who | Where | Screens |
|---|---|---|
| The owner, light | iPhone 17, iPhone SE, Android, Android at 360 px | 36 each |
| The owner, dark | iPhone 17, Android | 36 each |
| A seller with one store | iPhone 17 light and iPhone SE dark, the keyboard up in fields; Android light | 8 each |
| The owner, the phone on its side | Android | 9 |

The owner's 36 are the door, «Сьогодні», the till with its basket, a cash
sale, a sale in parts, a return, a deposit, «Замовлення» with a new order
and its card, «Гроші» with the report, the closes and «Каса», and every row
of «Ще» with the form behind it. A cash sale, a sale in parts and a new
order were recorded through each phone's own engine, in both themes.

On every screen: nothing past the screen's edge, nothing wider than the
screen, no text cut by a fault, the display face drawn, the theme Telegram
named. Three things measured are the design's own, not faults: the tray's
one line over a new order ends in an ellipsis under 411 px; «,00» of a
large sum is 11 px under 390 px; the switches are drawn 38 px high in a
track of 44, and the tap reaches the track's edge.

On its side the app holds too. In Telegram 8.0 and later it asks Telegram
to keep the screen upright while a basket is open.

## Found and fixed

| What | Before | Now |
|---|---|---|
| An Android phone whose web view is older than 105 — the app is built for 93 and later | Four layouts were lost: such a web view drops a whole rule found by `:has()`. «Покупці» rows without initials, list rows with them, a store's cell in «Гроші» without a second line, and the supplier's sheet were drawn by the wrong rule | Each by a class. A journey reads the built styles and fails on `:has()` and nine more things newer than the oldest phone served |
| A cold open on a slow line | The page stood white, without a word, until its first small script came: the page waited for it | The paper and «Завантажуємо застосунок…» never wait for it. The script stands after the page's words, the app's own files after it, asked for from the head as before |
| Telegram dark on a light phone, or the other way round, before the app's code is here | The page stood in the phone's scheme, then turned | In Telegram's, by the launch's background and Telegram's own rule for a dark colour, as the app goes by later |
| A customer's phone number, which calls | 19 px high under the finger, on both phones | 44 |
| «Попередні» stocktakes, more than twenty | «+ ще 17» where seventeen more were read and others were not | «Показати ще» while older ones are unread; the number only when it is all of them |
| A drawer operation kept while its person lost «Каса» | «Видачу ще не підтверджено», without a sum: nothing told which one | «Видача 150,00 грн · Витрати.» before the rest, from what the phone kept |

**My own first rewrite was wrong, and the phones caught it.** The supplier's
list also opens in place inside «Як надійшов», and that sheet stood at one
height only by the old `:has()` rule. Given a class on the list's own sheet
alone, «Як надійшов» was 706 px with suppliers and 734 with none found. Now
the list itself asks whichever sheet it stands in: 734 and 734 on Android,
696 of 756 on the iPhone. No journey covered that sheet; one does now.

The design check read everything changed in the app since 2026-11-28, by
code ([its task list](redesign/2026-12-26-redesign-tz-audit-since-1128.md)):
no P0, no P1, five P2. Four are in the table above. The fifth is left, below.

## Left as it is

- **The ways under «Постачальникам» and «Накладні» are hidden while the
  list is read** (the check's P2-2). That was done on 2026-12-25 so they do
  not jump by up to a thousand px. Where else they should stand is the
  user's choice; nothing was changed.
- **The phone's larger text does not enlarge the app.** On the iPhone, at
  the largest step, the page's root stayed 16 px and the screens as they
  were. Telegram for Android pins a Mini App's text at 100 % in its own
  code. Sizes are the design's.
- **On an engine without `inert`** (Android web view before 102, iOS 15.4)
  a keyboard's Tab or a screen reader can reach the screen behind a sheet.
  A finger cannot: the scrim covers it, and the app's tap rule refuses what
  stands behind.

## What the stand taught

- **It must send files as the production server does.** With a preview
  server's headers the iPhone fetched the display font twice and drew the
  system's face. With production's, the shipped face is drawn on a cold
  open, on repeats, and with the files 300 ms and 1.5 s late.
- **Telegram's own main button is not drawn by a stand-in.** The forms'
  main actions were pressed by Telegram's event.
- **Until the page's small script is here, the page is in the phone's
  scheme.** The server's policy lets no script stand in the page itself, so
  Telegram's theme is known one small file later, not at once.

## Checks

- **The walks:** 267 screens measured on the phones, 15 of them gone
  over again after the fixes; nothing past the edge on any.
- **Journeys of what was touched,** on a fresh seed, Chrome's engine:
  356 passed (start, the server's policy, the pages that stand still,
  «Покупці» and debts, «Гроші», suppliers and their invoices, a delivery,
  the design system, «Брак», a kept drawer operation), then 17 of the
  stocktake and 45 of an operation kept by someone who lost the right. 418
  in all, none failed.
- **Six new journeys:** the page's script still on its way; a dark Telegram
  on a light phone and the other way round; no theme outside Telegram; the
  built styles read for what the oldest phone cannot; the supplier's list
  in place in «Як надійшов». Three journeys say more than before: the
  customer's phone under a finger, «Показати ще» over unread stocktakes,
  the kept operation's own line.
- **Nine mutants, each caught:** the script back in the head; the theme not
  read; the theme read without Telegram's data; a `:has()` rule back; the
  page ignoring the dark theme; the list not asking its sheet; the phone
  link as it was; «+ ще N» over unread ones; the plate without its line.
- **Types, lint, the build:** clean. The formatter: clean on every changed
  file it kept clean before.
- **The server's unit tests that read the repository's files** (the
  secrets scan with the new files in a temporary index, the guides' words):
  47 and 85 passed.
- **Not run locally:** the whole set of journeys, Safari's engine, the
  server's own tests beyond those above — nothing of the server changed. CI
  runs them.

## Not done

- **A real phone in Telegram.** Everything here is a stand-in for
  Telegram's window: its keyboard handling on Android, its main button and
  its header are Telegram's own.
- **An old engine itself.** No image of an old iOS or Android was
  downloaded: several GB onto a work Mac. That an old web view drops a
  `:has()` rule is the engines' documented behaviour, not something seen
  here.
- **The whole run of journeys.** Only those of what was touched ran
  locally; CI runs all.
