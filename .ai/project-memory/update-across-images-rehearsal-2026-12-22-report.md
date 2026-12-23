# An update that moves PostgreSQL and Caddy, and back — 2026-12-22

Baseline: `5a07375` (main, PR #325), updated to from `ae19a2e`, the last
commit before the images were refreshed (PR #324). Status: rehearsed on a
laptop, in Docker, with the runbook's own commands. All 86 checks held: 44
for [the update and the way back](../../output/verification/2026-12-22-update-across-images/update.md),
20 for [what can go wrong in it](../../output/verification/2026-12-22-update-across-images/trouble.md),
22 for [the block as the runbook has it since](../../output/verification/2026-12-22-update-across-images/fetch-first.md).
No code changed. The runbook changed in three places, below.

## Why

The user chose it after PR #325. The install and restore of the same day
([report](install-restore-rehearsal-2026-12-22-report.md#not-rehearsed)) ran
on the new images only and named this as not rehearsed. Every monthly refresh
will be such an update: PostgreSQL and Caddy start from other images, over
the files the older ones wrote.

## What moved

| | `ae19a2e` | `5a07375` |
|---|---|---|
| PostgreSQL | 17.11 | 17.12 |
| Caddy | 2.11.6 | 2.11.9 |
| Python under the API | 3.12.14 | 3.12.16 |
| The schema | `0041` | `0041` |
| ICU's sorting rules in PostgreSQL's image | 153.136.48 | 153.136.48 |

As on a server, each release's images were not on the machine before it
asked for them, and the old ones were gone before the way back
(`docker image prune`).

## What held

| Part | What held |
|---|---|
| The update block, whole | the night's backup first; both images fetched at its `up -d`; the shops away 8.0 s; PostgreSQL started on files closed properly, with no recovery; stock, sales, the debt and the catalogue's order as they were; every btree index agrees with its table (`pg_amcheck`), and the GIN one finds what the table holds; Caddy kept its certificate; the next night good, its drill too |
| Back, by code alone | the old images fetched again; away 8.7 s; 17.11 reads what 17.12 wrote, the sale made on the new version included |
| And forward again | away 8.0 s, nothing lost; the night after it good |
| An image that cannot be fetched | the block stops at `up -d`; no container is touched, the old version sells on and answers without a break; with Docker Hub back, the block runs again from its start |
| The sorting rules moved under the database | PostgreSQL warns, the app does not: `/ready` stays 200; the indexes built again and the version refreshed, every index holds |

The shops were away longer twice: 12.6 s in the second run's update and
18.7 s in the third's, on the same commands and the same laptop. The runbook
promises no figure.

## What the runbook lacked

1. **The images were fetched last.** `up -d` asked for them after the
   migration had run. In a release with a migration, an image Docker Hub does
   not give would leave the old version selling on the new schema until it
   does. `docker compose pull db caddy` is now the first thing after the
   checkout, before the build and the migration, and on every way back. Run
   so: with Docker Hub not answering, the block stops there, nothing built,
   no migration run, the shops selling on; with it back, the update and the
   way back by code hold as before. Of the runbook's other two ways back,
   which have the same line, neither was run with it.
2. **Nobody is told when the sorting rules move.** 29 indexes are built by
   the rules of the ICU library in PostgreSQL's image. A test now fails in CI
   when an image brings others (`tests/integration/test_sorting_rules.py`:
   it passes on both images above, and fails when the version differs), the
   update asks the database, and [the remedy](server-runbook.md#when-the-databases-sorting-rules-move)
   is written down.
3. **PostgreSQL's own notes** on what to build again after a minor release
   are now read before its image is moved. 17.12's ask nothing of Birka.

## The server check

`infra/check-server.sh`, new, answers what the runbook's «What it needs» and
step 2 ask for, before anything is built. It only reads, and prints no
secret. 41 tests run it against a pretend server. It was also run on Debian
in a container, Docker's answers pretended: it named the missing `curl`,
a port taken by another program, a settings file others could read and every
empty setting.

## Not rehearsed

- ~~**A real move of the sorting rules.** Only the version in the catalogue was
  changed; the rules were the same, so no index was wrong and no two rows
  became one.~~ Rehearsed on 2026-12-23, from ICU 74.1 to 78.3
  ([report](harder-updates-rehearsal-2026-12-23-report.md)). New rules never
  make two rows one, as it turned out; a wrong index lets one be written twice.
- **A migration in the same update.** Neither release has one after the
  other. Updates across migrations were rehearsed on their own
  ([2026-12-03](update-goback-rehearsal-2026-12-03-report.md),
  [2026-12-23](harder-updates-rehearsal-2026-12-23-report.md)).
- **PostgreSQL 18.** Its files are another format; that is a move of its own,
  not a refresh.
- **The check on a real server:** `timedatectl`, `systemd` and the hosting's
  network were pretended in the tests. The release checklist's row 16 is
  where it first meets one.
