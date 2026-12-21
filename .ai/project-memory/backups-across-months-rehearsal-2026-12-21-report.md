# Backups across months, by the clock — rehearsed 2026-12-21

Baseline: `58d08e3` (main, PR #322).
Status: rehearsed on a laptop, in Docker, on 2026-12-21 from 00:31 Kyiv.
All 3 checks held on the first run.

The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-21-backups-across-months/rehearsal.md)
and the script beside it.

## Why this was next

The owner's keeping (2026-09-30, [business rules](business-rules.md)):
- every night for 7 days;
- each month's first night for 3 months;
- since PR #316, a month's copy is its first night that was encrypted and
  proven.

Every rehearsal of it so far moved nights back by renaming their files,
with the server's clock on today. The two-keys report listed «Months of
real time» as not rehearsed
([report](two-keys-failed-month-rehearsal-2026-12-20-report.md)). The user
picked «Backups across months» on 2026-12-21.

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets.

The first night ran on today's clock: 20 December, 22:31 UTC, which is 21
December in Kyiv. Every later night ran under a clock of its own:
- libfaketime (`FAKETIME=@<time>`), in a layer over this stand's ops image
  for the rehearsal alone;
- so its name, manifest, record and keeping all read that time, as a night
  run then would;
- the database, the API and the watcher kept today's clock.

A probe in the same image read `2027-01-30T01:00:00.005804+00:00` for
`FAKETIME=@2027-01-30 01:00:00`.

The nights, at 01:00 UTC:
- **M1:** 30 and 31 January, 1 and 2 February, then 10 February 2027.
- **M2:** derived from the first night by the script's copy of
  `months_before`, forward. December's copy turns 3 months old on 20 March
  at 22:31 UTC. So 19 March (the day before), 21 March (the day after),
  then 2 May.

## What held

| Night | Read again | Deleted | Expected |
|---|---|---|---|
| 30 Jan | 1 | nothing | nothing: December's first night is December's copy |
| 31 Jan | 2 | nothing | nothing |
| 1 Feb | 3 | nothing | nothing |
| 2 Feb | 4 | nothing | nothing |
| 10 Feb | 5 | 31 Jan, 2 Feb | 31 Jan and 2 Feb; 30 Jan stays as January's, 1 Feb as February's |
| 19 Mar | 4 | 10 Feb | 10 Feb; December's copy stays, its 3 months not over |
| 21 Mar | 4 | December's copy | December's copy, its 3 months over by 1 day |
| 2 May | 4 | 30 Jan, 1 Feb, 21 Mar | January's and February's, past their 3 months; 21 Mar, past 7 days and not March's first |

Every night exited 0 with no problems. Each re-read every earlier night
still kept and found nothing wrong. Each wrote its row in `backup_run`:
started and finished both on its own clock.

Left on 2 May: 19 March (March's copy) and 2 May.

The 3 checks:

| Check | Held |
|---|---|
| The API runs `58d08e3`; the first night, today, held; a night's clock reads the time it is given | yes |
| **M1.** Across a month's end nothing left while every night was within 7 days. On 10 February, 31 January and 2 February left; 30 January stayed as January's copy, 1 February as February's, the first night as December's | yes |
| **M2.** December's copy was kept the day before its 3 months were over and deleted the day after. On 2 May January's and February's left, by the clock alone; March's first stayed | yes |

The watcher, on today's clock, read the nights of 2027 as `OK`.

## What it shows

- **The keeping works by the clock, not only by file names.** A month's
  copy is its month's first night by the night's own time. It is deleted
  by the first night after its 3 months, with nothing else done.
- **The month is UTC's.** The first night was taken on 21 December in
  Kyiv, 20 December in UTC, and kept as December's. A night between 00:00
  and 02:00 or 03:00 Kyiv on the 1st belongs to the month before by UTC.
  With cron at 03:15 Kyiv (01:15 UTC in winter, 00:15 in summer) a night
  is always on its own day in both, so this does not move a month's copy.
- **A gap of weeks is not a problem for the keeping.** Nothing ran from 21
  December to 30 January. The first night after kept December's copy.

## Not rehearsed

- **The server's clock moved:** each night had its own clock; the database,
  the API and the watcher stayed on today's. So the watcher read nights of
  2027 as fresh, which a real server never sees.
- **The owner's computer across months:** its collector deletes its own
  nights older than 3 months by file name (rehearsed 2026-10-09 and
  2026-12-19, by renaming).
- **Months of real nights:** each night here is one database of a few
  hundred rows.

## CI

For the rehearsal, documents and the script beside its evidence: no code
of the app.
