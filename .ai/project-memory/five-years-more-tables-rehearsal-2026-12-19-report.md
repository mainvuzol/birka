# Five years with the drawers' closes, orders, invoices and stocktakes, and the owner's screens on them — rehearsed 2026-12-19

Baseline: `d9877b7` (main, PR #314).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 15:12 Kyiv.
All 4 checks held on the second run. The first run's one miss was the
rehearsal's own arithmetic: each order collected is a sale of its own, so
the years hold 302 sales a day, not 300. That run's figures were the same
as the second's. The app's code is main's, unchanged; no document needed a
fix.

Evidence: [the second run](../../output/verification/2026-12-19-five-years-more-tables/rehearsal.md),
[the first](../../output/verification/2026-12-19-five-years-more-tables/rehearsal-first-run.md),
the copying SQL's first lines (`grow-head.sql`) and the script beside them.

## Why this was next

Earlier the same day five years of two stores were restored onto a new
server ([report](older-night-big-dump-rehearsal-2026-12-19-report.md)).
Its «Not rehearsed» said the copied days held no drawer closes, orders,
stocktakes or invoices, and that the year's report was read once, through
the API. The owner's screens had not been opened on years of data. The
user picked it on 2026-12-19 as «Five years, more tables».

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's phone: a headless Chromium page, a Pixel 7's screen in Kyiv's
time.

1. **One day through the API**, as on the earlier run: both stores selling
   150 times each, 20 debts paid the same day, 10 returns. Beside it, the
   evening: an order at each store, sent, arrived and collected for cash;
   two invoices of 4 000 from «Зоря», each paid; a stocktake of «Спільний
   склад» with every position counted as it stood; at each store an
   expense of 150, the day's cash taken by the owner («Власнику»), and the
   drawer's close.
2. **The years (staging):** the day's rows copied for each of the 1 824
   days before it, as on the earlier run, under new ids, times and days
   moved back a day per copy. So that the copies agree with each other:
   - the stores' first counts were moved to the day before (a close is
     once a business day), then before the five years;
   - each evening the owner took the day's cash, so every close found the
     float of 1 000 it started from. The sum taken was read from the
     database as the close counts it; the day's two closes then showed no
     difference, which checked it;
   - the closes' numbers, and the drawer periods every sale, payment,
     return and movement is stamped with, run on one a day.

   The size is this rehearsal's choice, an upper bound for a shop of two
   stores, not the owner's figure.
3. **The night on it**, as cron runs it, collected by the owner's
   computer.
4. **The owner's screens on her page**, each timed from the tap until its
   heading showed, nothing on it said «Завантажуємо…», and a second passed
   with no answer after its last read. «Сьогодні» from the store's door,
   then «Гроші», «Каса · …», «Закриття · …», «Накладні магазину …» and
   «Звіт про продажі» from «Гроші», «Покупці» from «Ще», «Замовлення», and
   «Сьогодні» again. A few reads through the API beside them.

## What held

| Part | What held |
|---|---|
| The day | Its 300 sales and the evening's work. The day's closes: `1000.00` counted, `1000.00` expected, no difference, at both stores. The day took 22 s through the API. |
| The years | 551 150 sales over 1 825 days, 3 652 closes (1 826 a store, numbered 1 to 1 826, none with a difference), 3 650 orders, 3 650 invoices with 3 650 payments, 1 825 stocktakes with 16 425 counts, 589 484 stock movements. The database 1.76 GiB, 2.8 GB on disk; copied in 0.7 minutes. |
| The night | 0.5 minutes whole; the archive 176 MiB; the drill's restore 17.2 s, its checks ok; no container killed for memory. |
| The screens | Each drawn, nothing refused or failed, no error in the console. |

| The owner's screen | Drawn in |
|---|---|
| «Сьогодні», the store's door tapped | 0.3 s |
| «Гроші» | 0.2 s |
| «Каса · …», the first store listed | 0.2 s |
| «Закриття · …», the same | 0.1 s |
| «Накладні магазину …» | 0.2 s |
| «Звіт про продажі» (it opens on today) | 0.2 s |
| «Покупці» | 0.2 s |
| «Замовлення» | 0.2 s |
| «Сьогодні», again | at once, read from what the page held |

| Through the API | Answered |
|---|---|
| The sales report for a year, both stores | 200 in 0.38 s (0.6 s on the earlier run) |
| The sales report for five years | 422: the report takes at most 366 days (`MAX_DAYS`) |
| MAIN's closes, the first page | 200 in 0.01 s |
| MAIN's debts' summary | 200 in 0.00 s |

## What it shows

- **The owner's screens do not grow with the years.** Each reads a page,
  a day or a period, not the years behind it: «Закриття» its newest page,
  «Звіт про продажі» today, «Сьогодні» what is open now. On five years of
  two stores each drew within 0.3 s on this laptop. The longest the report
  can be asked for, a year, took 0.38 s through the API.
- **The night does not grow much with these tables.** On the earlier run's
  five years, without them, the database was 1.68 GiB, the archive 169 MiB,
  the night half a minute and the drill's restore 14.7 and 15.9 s. With them: 1.76
  GiB, 176 MiB, half a minute, 17 s.
- **Five years of closes, orders, invoices and stocktakes copy cleanly.**
  Nothing in the schema refused them once the numbers ran on. The backup
  runbook's figure for the owner's computer (about 15 GB for three months
  of nights at this size) stands; with these tables a night is 4% larger.

## Not rehearsed

- **The report's period chosen on the screen:** it opens on today; a year
  was read through the API only.
  Chosen on the screen later that day: a year, «Показати», drawn in 0.5 s
  ([report](longer-reads-five-years-rehearsal-2026-12-19-report.md)).
- **«Інвентаризація»'s list of 1 825 stocktakes, and a debt's history over
  years:** not opened.
  Both rehearsed later that day: with names erased as a server erases
  them, every reading within 4.4 s; before the erasure a page of customers
  failed with the server's error
  ([report](longer-reads-five-years-rehearsal-2026-12-19-report.md)).
- **A real shop's mix:** one day's pattern, copied, as before; the same
  nine sizes of three models.
- **A phone in Telegram, or on a mobile network:** a Chromium page on this
  Mac, the server on the same machine. The times are the app's and the
  server's, not a network's.
- **A hosting's disk and CPU:** a laptop, in Docker.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
