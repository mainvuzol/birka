# The first install and a restore, on the refreshed images — 2026-12-22

Baseline: `3d4f0ee` (the libraries and images refreshed, merged as PR #324).
Status: both rehearsed end to end on a laptop, in Docker, with the runbooks
as they stand today. All 78 checks held, on the first run. No code, setting
or command had to change
([evidence](../../output/verification/2026-12-22-install-restore-new-images/rehearsal.md),
the script beside it).

## Why

The user chose it after PR #324. The first server will be installed from
these images, and the last whole install and restore was of 2026-12-03, on
the ones before. CI builds the new ones, checks the front door and drills one
night; it installs no shop and restores no lost server.

## How

The script of 2026-12-03, with its stand-ins and its limits
([report](install-restore-rehearsal-2026-12-03-report.md#how)): a clone for
GitHub's, `localhost` with Caddy's own certificate, a directory for the
owner's computer, the app used through its API, no Telegram. What changed:

- **Two networks,** as the compose file has had since 2026-12-14.
- **The dump never in `infra/backups/`:** restoring's step 3 sends it in one
  command, as a file only its reader may read. The script refuses to run if
  the runbook prints another line; the server has a home of its own.
- **A new question: is what runs what was refreshed?** Asked on both
  servers.

## What held

| Part | What held |
|---|---|
| What runs, on both servers | PostgreSQL 17.12 and Caddy 2.11.9 by the compose file's own digests; Python 3.12.16; the API's image and `ops`'s hold the lock's 43 packages, none more and none fewer; the night's `pg_dump` and `pg_restore` are 17.12 too |
| Install, steps 1–4 | built, migrated to `0041`, no drift, «birka_app: created»; healthy and ready through Caddy; every container held, both services as `birka_app` |
| Steps 6–7 | the owner, both stores' names and one changed; a seller refused before being added, then in `MAIN` alone; a lost phone signed out |
| Steps 8–8a | the first night and its drill; the owner's computer collects it; the app stopped for 6 minutes 40 seconds is an incident, closed within 20 seconds of its return |
| Step 9 | three files, a typed page, one file removed; a delivery and a sale refused while the list waits; the approval; a paper sale of the first days; a second list refused |
| Used, backed up, lost | four sales, three in parts; the night; then a sale and an erasure after it; the server destroyed with its volumes |
| Restoring, steps 1–8 | opened with the owner's key, its sum the drilled one's; the copy whole and its owner's alone (`600`); restored with no output; the night's stock, sales and debt back, what came after it not; no plaintext copy left; the customer past her term erased by the watcher, the other erased again by hand; the new server's first night collected |

## Not rehearsed

- **An update from the old images to these.** No server runs the old ones, so
  none will make it. The next monthly refresh will be the first a real server
  takes; PostgreSQL then starts on files an earlier 17 wrote.
- **What needs a real server, a real phone or Telegram:** as on 2026-12-03
  ([list](install-restore-rehearsal-2026-12-03-report.md#not-rehearsed)),
  and the release checklist's rows 16 to 21 and 24 to 26.
- **Building from nothing:** Docker's cache held the layers. That was
  rehearsed on 2026-12-04; CI built these images from nothing on #324.
