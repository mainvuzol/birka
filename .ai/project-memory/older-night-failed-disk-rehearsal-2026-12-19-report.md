# An older night restored onto newer code, and a failed disk that leaves the database restarting — rehearsed 2026-12-19

Baseline: `de9f78c` (main, PR #311), from `7d6835db` (main on 2026-10-16).
Status: rehearsed on a laptop, in Docker, through the API and the
runbooks' commands, past midnight on 2026-12-19. All 21 checks of the
third run held. The first run marked three as not held, each asking the
wrong thing, and the second misread one line (below). The app's code is
main's, unchanged. Nothing in the app needed fixing. One runbook row did
not name what was seen (below): the server runbook now does.

Evidence: [the run](../../output/verification/2026-12-19-older-night-failed-disk/rehearsal.md),
[the first run](../../output/verification/2026-12-19-older-night-failed-disk/first-run.md),
[the second](../../output/verification/2026-12-19-older-night-failed-disk/second-run.md)
and the script beside them.

## Why this was next

After PR #311 the user asked for the next pairs. A sweep of the reports'
«Not rehearsed» lists found these two untried:
- **An older night onto newer code**, where the backup runbook's step 5
  migrates. Step 3 allows the code at the release the shop ran «or a newer
  one: step 5 brings the copy up to it». Every restore so far was of a
  night taken by the code it went back to
  ([report](install-restore-rehearsal-2026-12-03-report.md), «Not
  rehearsed»: «An older or a larger copy»).
- **A failed disk that leaves the database's container restarting** over a
  broken data directory. On 2026-12-07 the container went with its volume
  ([report](restore-gaps-rehearsal-2026-12-07-report.md), «Not
  rehearsed»).

The user picked the pair as «A» on 2026-12-19.

## How

One compose project, `birka-kept-check`, Caddy on this Mac's loopback
(58280/58643), with no way out of the compose networks but that. Test
secrets were made for the run and kept out of the log. The owner's
computer is a folder of the work directory, with the owner's age key.

1. **The shop on `7d6835db`,** schema `0040_warehouse_stocktake`,
   installed by the server runbook's steps at that commit. Through the API:
   Марта Давня buys on credit, 2 000 with 500 paid now, and pays 300; a
   coat is sold for 1 850 and returned. A night runs, and the owner's
   computer collects it.
2. **The server lost** (`down -v`). A new one is cloned at main, `de9f78c`,
   and given the old server's `.env`, as the password manager would give
   it. Restoring for real, steps 1–6, from that night: the copy sent to
   `~/birka.dump` by the one command; step 4 into an empty database; step
   5's `alembic upgrade head` and `scripts.app_role`; step 6. Then
   `alembic check`, a payment of 200 and a sale on main, the copy deleted,
   and step 9: `--status`, a night, `--status`, the owner's computer
   collects.
3. **The disk fails.** After 100 more paid and another sale, the database
   is stopped, as a reboot stops it, and the first 8 KB of its
   `global/pg_control` are overwritten with zeros by a throwaway container
   with no network. The database is started again. The administrator's
   checks of «When the server does not answer», 1–4, and the table's
   `docker compose ps db`, the database's log, the disk and
   `docker volume ls`; seven minutes later, the watcher's log.
4. **Going back whole on the same server,** by the server runbook's block,
   from the owner's newest night. Its first line is run once as printed, to
   see what it does here. Then the block in its three parts without that
   line, as the «database lost» variant says, with a read of the database
   tried at its first `# here`. Then the shop's rows, every service, the
   copy deleted, the watcher, and step 9.

## What held

| Part | What was done | What held |
|---|---|---|
| The old shop | `7d6835db` installed; the credit sale, the payment, a sale and its return; the night | The API ran `7d6835d` on `0040_warehouse_stocktake`. Марта owes 1 200; 2 sales, 1 return, 2 debt entries. The owner's computer holds the night, its manifest `alembic_revision` `0040_warehouse_stocktake`, its drill ok. |
| Step 3 | main's code; the old `.env` | Main's example has one key the old `.env` lacks, `BIRKA_EDGE_SUBNET`. Missing, it takes the compose file's default, `172.30.53.0/24`: the server came up. |
| Steps 1–2 | The night opened with the owner's key | Its SHA-256 equals the manifest's. `~/birka.dump` is `-rw-------`, the owner's file byte for byte; no other plaintext copy on the server. |
| Step 4 | Restored into the empty database | The schema is the night's, `0040_warehouse_stocktake`. |
| Step 5 | `alembic upgrade head`, `scripts.app_role` | «Running upgrade 0040_warehouse_stocktake -> 0041_first_days_mark». `alembic check`: no difference from main's models. |
| Step 6 | `up -d` | `de9f78c` runs on `0041_first_days_mark`. Марта owes 1 200, as before; no row of the three tables marked as of the first days, as `0041` adds them. |
| main on the migrated data | 200 paid; a sale | Марта owes 1 000; 3 sales, 1 return, 3 debt entries. |
| Step 9 | `--status`; a night; `--status`; collected | `NOT_SET_UP` before the night: the restored database holds no night of its own. The night's drill ok (archive, restore, migration, rows, triggers, locale, cyrillic, ledger); its manifest `0041_first_days_mark`; `--status` exit 0. |
| The disk fails | `pg_control` zeroed; the database started | `docker compose ps` and `ps db` list `db` as `Restarting (1)`, the API `healthy`. Readiness from outside: `not_ready`, `database`. The API's log: `database.unreachable`. The database's: «FATAL: database files are incompatible with server». The disk has room; `birka-kept-check_db_data` is still in `docker volume ls`. |
| The watcher | Seven minutes on | `backup_watch.server_trouble`, `NOT_ANSWERING`, `START`, at 00:24:37 UTC: five minutes after its first failed look, begun at 00:19:37 as the database was being stopped. For a database that does not answer behind an API that does, its words are «База даних не відповідає.» (`backups/incidents.py`). Then `telegram_unreachable` each minute: no Telegram is reachable here. |
| The block's first line | `docker compose --profile ops run --rm ops`, as printed | Refused at once: «dependency failed to start: container … db … is unhealthy», exit 1. Nothing new in `backups/`; `last-run.json` still the earlier night's, ok. |
| The block, without it | Its three parts | At its first `# here` the database cannot be read: nothing to list, as the variant says. `rm -sf db`, the volume removed, restored from `~/birka.dump`, `scripts.app_role`, `up -d`, readiness `ready`. |
| Gone back | Read through the API and the database | `de9f78c` on `0041_first_days_mark`. Марта owes 1 000: the 100 and the sale after the night are lost with the disk. Every service up. |
| Step 9 | `--status`; the first night here; `--status` | `NOT_SET_UP` before a night runs, as the variant says; the night's drill ok; then `OK`. |

**The runs' misses.** The first run marked three checks as not held, and
all three asked the wrong thing:
- the release, compared with the commit's eight characters where the API
  prints seven (`7d6835d`);
- the night's schema, read from a manifest key `migration`, where the key
  is `alembic_revision`; twice, once for each night.

The script was fixed and run again: all 20 checks held. One line it
wrote, not a check, read `docker compose ps` by its NAME column, not its
SERVICE, and said `ps` had no `db` line, where the output above it showed
`db … Restarting (1)`. That line was made a check, and the third run held
it with the rest. The first two runs are kept beside it.

## What it shows

- **An older night goes onto newer code by the runbook as written:** step
  3's newer code, step 4 into an empty database, step 5's migration, and
  main writes on what it migrated. The `.env` of the older release serves
  main as it is.
- **A database restarting over a broken data directory** is told apart by
  `docker compose ps`'s `Restarting` and the database's own `FATAL` line,
  with its volume still listed. The same going back holds: the block's
  `rm -sf db` and `docker volume rm` remove the broken data.
- **The block's first line is to be left out here too,** for another
  reason than on 2026-12-07: here `ops` is refused at once and writes
  nothing, where with the volume gone it would make and back up an empty
  database.

## Changed

- **Server runbook, the table under 8a**, the row «the database does not
  answer»: it named only the case of 2026-12-07 (no `db` line, no volume).
  It now also names `db` `Restarting` with a `FATAL` line about its files,
  the volume still listed: the data is broken, the same going back.
- **Server runbook, going back, «The database lost on the same server»:**
  the signs of a broken data directory, and what the left-out first line
  does there; rehearsed 2026-12-19.
- **Backup runbook, step 3:** the newer code rehearsed, with this report.

## Not rehearsed

- **The bot's message to the owner, «База даних не відповідає.»:** nothing
  here reaches Telegram. With the database silent the watcher keeps its
  message in memory (`scripts/backup_watch.py`); here it tried each
  minute, and after the block stopped and started it, tried no more. An
  API that does not answer opened and closed its incident on 2026-12-03
  ([report](install-restore-rehearsal-2026-12-03-report.md), 8a.3), with
  no Telegram either.
- **Other ways a disk fails:** one file zeroed. A disk that answers slowly,
  or goes read-only, was not staged.
- **Pages:** the phones were the API through Caddy.
- **A real server:** release checklist, row 20.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
