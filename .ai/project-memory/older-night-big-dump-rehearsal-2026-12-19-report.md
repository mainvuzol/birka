# A night older than the newest, restored from five years of data — rehearsed 2026-12-19

Baseline: `ab4d783` (main, PR #313).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 12:54 Kyiv.
All 7 checks held. The newest copy would not open, and the backup runbook
said nothing of that; it now does. The app's code is main's, unchanged.

Evidence: [rehearsal.md](../../output/verification/2026-12-19-older-night-big-dump/rehearsal.md),
its first lines of the copying SQL
([grow-head.sql](../../output/verification/2026-12-19-older-night-big-dump/grow-head.sql)),
and the script beside them.

## Why this was next

The restore rehearsal of 2026-10-09 left one item unrehearsed: «A copy
older than the newest night, and a dump with years of data». Every
restore since then restored one night of a small shop. Two update reports
also left «A migration on years of data»
([2026-12-03](update-goback-rehearsal-2026-12-03-report.md),
[update](update-rehearsal-report.md)). The user picked it on 2026-12-19 as
«Older night, big dump».

## How

The shop ran the release of 2026-10-16 (`7d6835db`, schema `0040`), as in
pair A of the same day. It was restored onto a new server at main
(`0041`), so step 5's migration ran on years of data.

1. **One day through the API.** Both stores sold 150 times each (300
   sales, cash and card). 20 of them were on credit, paid in part at once
   and paid off the same day. 10 were returned and put back on the rail.
   Before the sales, each model and size was delivered as many as the
   day would take. 15 s.
2. **Five years by copying (staging).** The day's rows were copied in the
   database for each of the 1 824 days before it. Every row got new ids,
   and its times and days moved back one day per copy, with the triggers
   off while copying. Each copy's deliveries put back what its sales took,
   so the stock and its ledger agree, as the nightly drill checks. Drawer
   closes, orders, stocktakes and suppliers' invoices were not in the day.
   **The size is this rehearsal's choice:** two stores, 150 sales a day
   each, five years. It is meant as an upper bound for such a shop, not
   the owner's figure; the runbooks give none.
3. **Two nights, as cron runs them.** Between them, a sale and Ліна made a
   seller of MAIN. After the second, another sale. The owner's computer
   collected both.
4. **The older night.** On the owner's computer, 4 KiB in the middle of the
   newest copy were zeroed, as a disk fault would (staging). Then
   restoring for real, steps 1 and 2 as printed. Steps 7 and 8's queries
   were read on the old database with each night's time.
5. **A new server at main**, the old one gone with its volumes. Steps 3–6
   as printed, with the older night.

One server, then a new one; compose project `birka-kept-check`, Caddy on
this Mac's loopback (58280/58643), the networks internal; test secrets.

## What held

| | |
|---|---|
| The shop on `7d6835db` | runs on `0040_warehouse_stocktake` |
| Five years | 547 500 sales over 1 824 days; 582 184 stock movements, 18 250 returns, 36 500 debts with 73 000 entries. The database 1.68 GiB, 2.7 GB on the disk. Copied in 0.7 min |
| Two nights | 0.5 min each, whole: `pg_dump`, `age`, the drill's restore (14.7 and 15.9 s) and its checks, ok. An archive of 169 MiB. No container killed for memory or restarted |
| The damaged copy | step 1 picks it (its drill held on the server). Step 2's `age` ends with `age: error: failed to decrypt and authenticate payload chunk`. The night before opens, its sum equal to its manifest's |
| Steps 7 and 8 with the older night's time | step 8 names Ліна's role, given between the nights; with the newest night's time it would not. Step 7 lists nothing: no customer erased on request |
| The new server | the copy `-rw-------`, no other plaintext copy. Step 3's build and database 7.4 s; **step 4's restore 23 s**; **step 5, `0040` → `0041` with the app's role, 1.9 s**; step 6 starts in 3 s. It holds 547 500 sales, neither the sale between the nights nor the one after; Ліна made again from step 8's list; the API runs `ab4d783` on `0041` |

Against the limits: the tools stop `pg_dump` and `pg_restore` at 2 h and
`age` at 30 min; the longest step here took 29 s. The database's container
has 1 GB and `ops` 512 MB; neither was killed.

Two more readings, once each:
- **The watcher's erasure.** Its first run after the copying erased
  29 200 debtors' names, before the first night: the debts paid off more
  than a year before, as the rule says (`KEPT_PAID_YEARS = 1`). In a shop
  that ran for years it erases them hour by hour; here a backlog was made
  at once.
- **A year's sales report** for both stores, the owner's: answered in
  0.6 s.

## What it shows

- **Restoring for real takes minutes at this size, not hours.** The
  restore itself took 23 s and the night's drill 15 s, as the policy's
  «the restore itself takes seconds» says. The backup runbook now gives
  the figure.
- **`0041` on years of data takes 2 s.** The bot's message during a long
  migration (pair 1 of the same day) has nothing to show at this size.
  A later migration that rewrites a big table would need its own reading.
- **The newest copy damaged on the owner's computer:** step 2 fails, and
  the runbook said nothing. It now says: take the night before whose
  drill says ok, and use its time in steps 7 and 8. What was done between
  the two nights is lost with the rest; step 8 lists the access given
  then.
- **The disk.** At this size the database is 2.7 GB on the disk, and the
  drill restores a copy beside it. A night is 169 MiB. The server keeps
  about ten nights, so about 1.7 GB. The owner's computer keeps three
  months, about 90 nights, so about 15 GB. These two are multiplication,
  not measured. The server runbook's 20 GB estimate for two shops holds
  room for it; the backup runbook now says how much the owner's computer
  needs.

## Not rehearsed

- **A hosting's disk and CPU:** a laptop, in Docker.
- **A real shop's years:** one day's pattern, copied; the same nine sizes
  of three models; no drawer closes, orders, stocktakes or invoices in the
  copied days. The year's report was read once, at that shape.
  Later that day the days held each store's close, an order each, two
  invoices and a stocktake, and the owner's screens drew within 0.3 s
  ([report](five-years-more-tables-rehearsal-2026-12-19-report.md)).
- **A copy damaged otherwise:** missing, opened with the wrong key, or
  damaged on the server.
  Missing and a lost key rehearsed later that day; the backup runbook's
  bullet on a missing copy was corrected
  ([report](copy-damaged-otherwise-rehearsal-2026-12-19-report.md)).
- **The owner's computer's room:** multiplied, not measured.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
