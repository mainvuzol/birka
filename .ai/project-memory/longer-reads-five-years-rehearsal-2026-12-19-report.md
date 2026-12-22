# The owner's longer reads on five years — rehearsed 2026-12-19

Baseline: `6976f6b` (main, PR #315).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 16:22 Kyiv.
All 4 checks held on the second run.

The first run, kept beside it, read the years before the watcher had
erased the names of debts paid more than a year before. A server does that
every hour (ADR-0015), so its five years of named debts are a state no
server reaches. On it «Покупці› Сплачені» failed: the server's own error
after 14 s, and the phone, at 20 s, said the server does not answer and to
sell on paper. The second run read that page once in the same state, with
the API's log, and then had the watcher erase as it does.

The app's code is main's, unchanged. One fault in it is named below, and
not changed here.

Evidence: [the run](../../output/verification/2026-12-19-longer-reads-five-years/rehearsal.md),
[the first](../../output/verification/2026-12-19-longer-reads-five-years/rehearsal-first-run.md),
and the script beside them.

## Why this was next

Five years with more tables was rehearsed earlier the same day
([report](five-years-more-tables-rehearsal-2026-12-19-report.md)). Its «Not
rehearsed» named:
- the report's period chosen on the screen;
- «Інвентаризація» with its 1 825 stocktakes;
- a debt's history over years.

The user picked them on 2026-12-19 as «Longer reads on 5 years».

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
phone: a headless Chromium page, a Pixel 7's screen in Kyiv's time.

The years were made as that rehearsal made them (staging): one day through
the API, copied for the 1 824 days before it. Both stores sold 150 times a
day each, with the evening's closes, orders, invoices and a stocktake: 551
150 sales, 1 825 stocktakes, 1.76 GiB. Each day 10 debtors at each store
bought on credit and paid, the same 10 every day. So each had 1 825 paid
debts over the years, and 365 in the last year. That is the rehearsal's
choice, an upper bound, not a shop's figure.

Each screen was timed from the tap until it was drawn:
- its heading or list shown;
- no «Завантажуємо…» or «Рахуємо…» on it;
- no request of the page's still open;
- a second with no answer after the last.

The phone gives up on a read after 20 s (`api.ts`). The same reads were
timed through the API, with their sizes.

1. **Before the erasure**, MAIN's «Сплачені» read through the API once, and
   the API's log.
2. **The watcher started again.** Its erasure runs at once, as it does
   every hour.
3. **The owner's page:**
   - «Звіт про продажі»;
   - «Інші дні» with a year's days, «Показати»; then its «Моделі» and
     «Продажі й повернення»;
   - «Ще» › «Інвентаризація»;
   - «Ще» › «Покупці», «Сплачені», the first customer's card, one of their
     debts.

## What held

| Reading | On the phone | Through the API |
|---|---|---|
| «Звіт про продажі», today | 0.2 s | |
| A year chosen on the screen, «19.12.2025 – 19.12» | 0.5 s | 0.61 s |
| Its «Моделі» | 0.4 s | 0.22 s (MAIN) |
| Its «Продажі й повернення» | 0.2 s | |
| «Інвентаризація» of «Спільний склад», 1 825 stocktakes | 0.2 s | 0.01 s |
| «Покупці» | 0.2 s | |
| «Сплачені», 20 customers at each store | 4.4 s | 2.97 s, 3.7 MiB (MAIN) |
| A customer's card, 365 debts | 0.4 s | 0.29 s, 0.4 MiB |
| One of their debts | at once, from what the card read | |

The erasure erased 14 600 debts' customers at each store, every debt paid
more than a year before. 10 customers stayed named at each, with 365 debts
each.

Before the erasure, the first run and the second:

| Reading | First run | Second run |
|---|---|---|
| «Сплачені» on the phone | not drawn: both stores' reads given up at 20 s; «Сервер не відповідає. Продавайте на папері: …», and «Сервер не відповідає.» with «Спробувати ще раз» in each store's block | — |
| MAIN's «Сплачені» through the API | `500` in 13.96 s | `500` in 19.24 s |

The API's log said why:
`asyncpg … InterfaceError: the number of query arguments cannot exceed 32767`.

## What it shows

- **On five years, with names erased as a server erases them, every
  reading drew within 4.4 s.** The year chosen on the screen, its models
  and its entries all drew under half a second. «Сплачені» was the
  slowest: 20 customers a store, each with a debt a day for a year.
- **«Інвентаризація» reads the 20 newest stocktakes, whatever their
  number.** The screen shows 3, then «+ ще 17». The older ones are not
  reached from it (`stocktake/service.py`, `of_warehouse`, `limit=20`; the
  screen's `HISTORY = 3`, read from the code). That was as built; since
  2026-12-22 «Показати ще» reads the older ones, 20 at a time
  ([report](older-stocktakes-2026-12-22-report.md)).
- **A page of customers whose debts hold more than 32 767 payments
  together fails with the server's error.** `GET /credits/customers` looks
  up every payment's way in one query, one argument per payment
  (`api/v1/credits.py`, `_ways`; `cash/current.py`, `entry_methods`). Here
  it was MAIN's 10 customers with 1 825 paid debts each. A page holds up
  to 20 customers, so a shop reaches it only with years of named debts: the
  watcher stopped for years, or a customer under one phone with several
  debts a day. Not changed here: a fix of its own, to look them up in
  parts. Fixed later by PR #317 (2026-12-20).
- **A read past 20 s reads to the phone as an outage.** The page said
  «Сервер не відповідає. Продавайте на папері…» while the server was up,
  busy with that read. That is the phone's rule as built (`api.ts`: the
  20 s timeout is noted as no answer). Each debt on the page costs the
  server a few queries of its own (`credit/service.py`, `view`), so the
  page's time grows with its debts: 3 s at 3 650.
  Rehearsed again on 2026-12-20, after PR #317: the same page before the
  erasure took 17 s at main and 3 s with a fix that reads a page's debts
  in a few queries ([report](written-off-over-years-rehearsal-2026-12-20-report.md)).

## Not rehearsed

- **«+ ще 17» and «Показати ще»** on these screens: not pressed.
  Pressed on 2026-12-20: «+ ще 17» unfolded at once; «Показати ще» on
  «Списані» to its end and 26 pages of «Сплачені», each press 0.2 s at
  most. Through the API a page of customers past its 10 000th row was
  refused (`422`); the cap was raised to 100 000 the same day ([report](show-more-five-years-rehearsal-2026-12-20-report.md)).
- **«Списані» over years:** a written-off debt keeps its customer 3
  years. The rehearsal wrote none off.
  Rehearsed on 2026-12-20: erased past 3 years with its reason, kept
  within ([report](written-off-over-years-rehearsal-2026-12-20-report.md)).
- **A real shop's mix:** one day's pattern, copied, the same debtors every
  day.
- **A phone in Telegram, or on a mobile network; a hosting's disk and
  CPU:** a Chromium page and a laptop.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
