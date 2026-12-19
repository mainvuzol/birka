# The first install built from nothing, rehearsed — 2026-12-04

Baseline: `68312e02` (the second-store rehearsal, merged as PR #266).
Status: rehearsed on a laptop. Install steps 2-4 ran as written, step 1 by
its stand-in (a clone of this checkout), on a Docker engine that had never
pulled or built anything. Every pinned base came from
Docker Hub by its digest, every library from PyPI and npm by its lock's
hash, and PostgreSQL and Caddy by their digests. The app started healthy and
ready. The release of 2026-10-16 then built on the same engine with its own
locks. Every check held (10 of 10), in one run. Nothing needed fixing; the
runbook now says the pins were rehearsed from nothing.

Evidence: [the run](../../output/verification/2026-12-04-build-from-nothing/rehearsal.md),
with each build's and pull's whole output, the check of each pin's
platforms, and the script beside it.
Branch: `docs/three-rehearsals-1204`.

## Why this was next

The user chose it on 2026-12-04, the third of three rehearsals in a row.
Every install, update and restore rehearsal so far built from Docker's cache
on this Mac, each build in seconds; the latest install and update reports
(2026-12-03) listed the build from nothing as not rehearsed. A new server has nothing cached. The runbook
and the risk register say that a build needs Docker Hub to still serve the
pinned digests, and that going back to an older commit needs its pins too
([runbook](server-runbook.md), "What the server is built from"; [known
risks](known-risks.md)).

## How

One script (`rehearse_build_from_nothing.py`, beside the evidence). It takes
the log and the server's shell from the install rehearsal's script of
2026-12-03.

**The new server** is `docker:29-dind`, pinned by its digest, run as a
container of the rehearsal's Compose project in this Mac's Docker. It holds
a Docker engine of its own, Docker 29.10.1 with Compose v5.8.0, whose store
starts empty: no image, no build cache (checked before step 2). The clone
of this checkout is mounted at `/srv/birka`. The server's packages, git,
curl and openssl, were added with `apk`. Every command of steps 2-4 ran in
that engine, from `/srv/birka/infra`, in `sh -e`. The Mac's own images were
not used for steps 2-4 (the owner's key aside, below), and none was pruned.

**Stand-ins:**
- **The code:** a clone of this checkout for the clone from GitHub; git
  told the mount is safe (`safe.directory`), as the owner of `/srv/birka`
  needs no telling.
- **The machine:** arm64 (Apple silicon), where a rented server is likely
  amd64. Each pinned index was read from Docker Hub too, manifests only: each
  offers both (`amd64-check.txt`).
- **The network:** inside the server, the compose network is internal and
  Caddy alone listens, on the server's own loopback, as in every rehearsal.
  The builds and pulls reach the internet, as a server's do. `curl -k` for
  Caddy's own certificate; the tests' fake bot token.
- **The owner's key:** made with `age-keygen` from the Mac's kept `ops`
  image, standing for the owner's computer.

Removed afterwards: the server with its engine's volume and everything in
it, the dind image (pulled for this run), and the run's files and secrets.
The Mac's images were then exactly as before (checked).

## What held

| Step | What was done | Time | What held |
|---|---|---|---|
| The new server | Its own Docker; git, curl, openssl | — | No image, no build cache. |
| 2 | `.env` from the example; the secrets made on the server with `openssl rand` | — | As written. |
| 3 | `docker compose build` (web, api, backup-watch) | 26.6 s | Each base pulled by its pinned digest and unpacked: `python:3.12.14-slim`, `node:24-alpine`, `alpine:3.22`. Node's largest layer, 56.6 MB, took 6.1 s. The API's 43 libraries downloaded and installed with `--require-hashes`; `pip check`: «No broken requirements found.» `npm ci` added 147 packages; Vite built the bundle. |
| 3 | `docker compose --profile ops build ops` | 11.2 s | The shared base reused from the build just before. apt gave `postgresql-client-17` 17.12 (from the PostgreSQL project's repository) and `age` 1.2.1, as the runbook says: not pinned. |
| 3 | `docker compose up -d --wait db` | 15.5 s | PostgreSQL pulled by its pinned digest. |
| 3 | `alembic upgrade head`, `alembic check`, `scripts.app_role` | 2.2 s | «No new upgrade operations detected.»; «birka_app: created». |
| 4 | `docker compose up -d` | 4.2 s | Caddy pulled by its pinned digest. |
| 4 | The health and readiness checks | 2.2 s | Healthy, `production`, ready. The API connects as `birka_app`, no superuser, and runs `68312e02`. |
| What it holds | `docker images --digests` | — | PostgreSQL and Caddy by their pinned digests; the four built images. |
| Going back's build | `7d6835db` (main on 2026-10-16) checked out and built on the same server, both commands | 26.4 s | Its Dockerfiles and pins are main's; its locks are older. Its own 43 libraries installed by hash and its 146 packages by `npm ci`. Reused: only the base images already pulled and the working directory; its backup image took its API build's base from just before, and ran apt again. |

**About a minute** from an empty engine to a ready app, on a laptop's
connection: 26.6 + 11.2 + 15.5 + 2.2 + 4.2 s, before the readiness check.

## Findings

None. What the runbook says of the build held from nothing:
- the server needs nothing new;
- `docker compose up -d` pulls each missing image by its digest;
- `docker compose build` builds from the pinned bases, each library only if
  its file matches the lock's hash;
- going back to an earlier commit builds its own locks: tried for
  `7d6835db`. Its pins are today's, already pulled; the pins have not
  moved since they were set on 2026-10-10 (`519b2649`), so no commit yet
  asks for an older digest.

As of 2026-12-04, Docker Hub serves every pinned digest, each index with
amd64 and arm64.

**Noticed, not changed:** the backup image's PostgreSQL client is 17.12,
newer than the server's 17.11 (the version the compose file's comment gives
for the pinned image); its library, `libpq5`, came as 19.0 from the same
repository. `pg_dump` dumps a server of its own
major version or older, so a newer minor release is as usual. It is what
the runbook's "Not pinned" says, and it moves with each build of the
backup image.

## Not rehearsed

- **amd64:** the build ran on arm64. The amd64 manifests were read, not
  pulled or built.
  Rehearsed on 2026-12-04, every image built `linux/amd64` under emulation
  ([report](amd64-build-rehearsal-2026-12-04-report.md)); a real amd64
  server not.
- **A rented server's own:** its network and its distance to Docker Hub,
  PyPI and npm; `sudo`; Docker installed by its package manager; a
  `/srv/birka` cloned from GitHub.
- **Docker Hub's pull limit** for an anonymous server: five pulls by the
  server here (three bases, PostgreSQL, Caddy), and the stand-in's own
  Docker image pulled by the Mac.
  Counted on 2026-12-04: eight anonymous pulls against 100 an hour, the
  limit not reached ([report](amd64-build-rehearsal-2026-12-04-report.md)).
- **An older commit's own digests:** none exists yet (above); going back
  to a commit from before the pins, which names images by tag, was not
  tried.
- **A pin gone from Docker Hub:** not simulated. The runbook's answer stays
  as it is (move the pin, as "Moving a pin" says).
- **The image prune** after an update.
  Rehearsed on 2026-12-04, on a Docker engine of its own: it deleted nothing
  ([report](amd64-build-rehearsal-2026-12-04-report.md)).

## CI

Only documents changed, and the script and the logs beside their evidence:
no code, script or test of the app.
