# The first install built for amd64, an update with its prune, and going back after it — rehearsed 2026-12-04

Baseline: `385188b4` (the three rehearsals, merged as PR #267).
Status: rehearsed end to end on a laptop, on a Docker engine of its own
with nothing pulled or built, every image `linux/amd64` under emulation.
The first install from nothing; going back by the code alone to the
release of 2026-10-16 (`7d6835db`); an update to main with its block whole,
its last line (the prune) run for the first time; then, after the backup the
update took, a lost phone signed out, a seller taken out and a store
blocked; going back whole on the same server; and forward again. Every
command held, and so did every check of the third run (21 of 21).

Two changes to the runbooks came from it:
- **Restoring for real has a new step 8**, for the access changed since
  the night restored. The restore brought back all three changes, as its
  night held them, and nothing on a screen said so.
- **The update's `git fetch` line says to stop when it fails.** The first
  run showed that the block goes on without it.

Evidence: [the third run](../../output/verification/2026-12-04-amd64-build/rehearsal.md),
the [first](../../output/verification/2026-12-04-amd64-build/first-run.md)
and [second](../../output/verification/2026-12-04-amd64-build/second-run.md)
runs, and the script beside them. Branch: `docs/screens-goback-amd64-1204`.

## Why this was next

The user chose it on 2026-12-04, after PR #267, with the second store's
screens and going back the other ways. The build-from-nothing rehearsal of
2026-12-04 ([report](build-from-nothing-rehearsal-2026-12-04-report.md))
built on this Mac's own architecture, arm64. Its "Not rehearsed" listed:
- amd64, which a rented server most likely is;
- Docker Hub's pull limit for an anonymous server;
- the image prune after an update.

Every rehearsal before left the update's last line out: on this Mac it
would delete other projects' images. And the going-back rehearsal of the
same day ([report](going-back-pages-rehearsal-2026-12-04-report.md)) read
in the code that a whole restore brings back the sign-ins and the access
of its backup, which nobody had tried.

## How

One script (`rehearse_amd64_build.py`, beside the evidence). It takes the
fresh server and the pins from the build-from-nothing script, and the log,
the phones' sign-ins and the backups' collection from the install
rehearsal's script of 2026-12-03. Each runbook block runs whole, in
`/bin/sh -e`, from the server's `infra/`.

**The server** is `docker:29-dind`, pinned by its digest, run as a container
of the Compose project `birka-edge-check` in this Mac's Docker. Inside it,
Docker 29.10.1 with Compose v5.8.0, its own image store (`overlayfs`,
containerd's), nothing pulled and no build cache.
`DOCKER_DEFAULT_PLATFORM=linux/amd64` makes every pull, build and run
amd64; this arm64 Mac runs them under emulation. This Mac's own images are
not pruned or changed: there were 12 before and the same 12 after. Its
`ops` image stands for `age` on the owner's computer, as in the rehearsals
before.

**Stand-ins:**
- **The code:** a clone of this checkout stands for the clone from GitHub,
  mounted at `/srv/birka`. Its origin is this checkout's history, mounted
  read-only at `/srv/origin.git`, for the update's `git fetch`.
- **Caddy** listens inside the engine, which publishes its ports on this
  Mac's loopback only (58080/58443); `curl -k`.
- **Secrets and people:** the tests' fake bot token, and secrets made for
  the run and kept out of the log. The owner, and Оксана and Дарина as
  sellers of `MAIN`.
- **No `chown` of `backups/`:** Docker Desktop's file sharing needs none.
- **A store blocked through the API**, with what «Магазини» sends
  (`POST /stores/{id}/state`).

**Docker Hub's count** is read before and after each part. The script asks
for an anonymous token for `ratelimitpreview/test` and makes a HEAD request
for its manifest, which does not count as a pull. The address itself is
not logged.

**Three runs, and one stopped by hand:**
1. **The first run** stopped at the update. The clone's origin was this
   checkout's path on the Mac, which the engine cannot see, so the
   update's `git fetch` failed. The block went on: the checkout was
   skipped, the old code built again, and `alembic upgrade head` stopped
   it, because the database was ahead of that code. The runbook's fix is
   below.
2. **A run stopped by hand** in its first part, the origin now inside the
   engine: to add the store's block after the backup, and a query that
   names the store. Nothing of it was kept.
3. **The second run:** every command held. The one check that failed was
   the script's own expectation that the prune would delete the images the
   update left behind: there were none (below).
4. **The third run:** every check held.

The second and third runs took about 5 minutes each; the first stopped
after about 4. Removed afterwards: the engine with its volume and
everything in it, the dind image (not here before), the run's files and
secrets.

## What held

| Part | What was done | What held |
|---|---|---|
| The install from nothing, amd64 | Steps 2-4 as written, each command alone; the owner and two sellers (steps 6-7); the owner adds a model | Every image built is `linux/amd64`. The API and PostgreSQL run as `x86_64`. PostgreSQL and Caddy are held by their pinned digests. `alembic check` finds nothing. Healthy and ready. The owner signs in through Caddy (200) and adds a model (201). Under emulation: `docker compose build` 30 s, the `ops` image 52 s, the database up 21 s, the migration and the role 5 s, `up -d` 6 s: about 2 minutes of commands in all. |
| Back by the code alone | To `7d6835db`, built with its own locks | The API runs it on `0041`, which the code alone leaves (85 s). |
| A new version, the block whole | `7d6835db` → main, the update's block with its last line | The backup first, then the build, the migration, the role, ready (15.5 s). The API runs main on `0041`. **The prune deleted nothing:** the rebuilt images replaced the old ones and left none dangling (7 images before, 7 after, none dangling), and the build cache, none of it 30 days old, stayed (55 entries, 1.29 GB). PostgreSQL and Caddy, in use, stay. |
| After the backup | Оксана's phone lost: `scripts.people sign-out`; Дарина taken out of `MAIN`, the last store Дарина had; the owner blocks «Магазин у ТЦ» | The lost phone's token is refused (401); Дарина cannot sign in (401); the store is blocked. |
| Going back whole, after the prune | The backup the update took: collected by the owner's computer, opened with the owner's key, its SHA-256 checked. Before the database goes, the proposed query. Then the runbook's block, on the same server | The query lists the three changes, the store by its name. The block held (18.8 s): **the previous release built again from the build cache the prune kept**, each of its 8 `RUN` steps cached. The API runs `7d6835db` on the backup's `0041`. **The restore brought back the backup's access:** the lost phone's token works again (200), Дарина signs in again (200), «Магазин у ТЦ» trades again. |
| Made again | The sign-out and the removal with `scripts.people`, the block through «Магазини»'s request | The lost phone is refused, Дарина is out, the store is blocked. |
| Forward again | The update's block whole, its prune again | The API runs main (14.9 s). Nothing dangling. |

**Docker Hub's count**, as this address was told on 2026-12-04: a limit of
100 anonymous pulls an hour (`100;w=3600`).

| Part | Pulls counted |
|---|---|
| This Mac pulls the dind image (a stand-in only); the engine runs the pinned Alpine | 3 |
| The install from nothing: three bases, PostgreSQL, Caddy | 5 |
| The release of 2026-10-16 built | 0: its pins are main's |
| The update and its prune | 0 |
| Going back whole after the prune | 0 |
| Forward again | 0 |

## Findings

**The update's block goes on after a failed `git fetch`.** In the first run
the fetch could not reach its origin, a mistake of the stand-in. `fetch &&
checkout` skipped the checkout, and the lines after it built the code
already there. Only the migration stopped it, because the database was
ahead of that code. On a server whose code and database are one release,
nothing would stop it: the running release is built again, `/api/v1/ready`
answers as before, and the update looks done. The readiness check does not
name the release. **Fixed:** the line now says `# if this fails, stop here`,
and a paragraph under the block says why and what to do. The same holds
for any line pasted after one that failed; the runbook already says so for
the migration.

**A whole restore brings back the access of its night.** A sign-out raises
a number kept with the person (`app_user.session_epoch`); removals, roles
and store states are rows. After going back whole, a lost phone signed out
since works again for as long as its session lasts (12 hours from its
sign-in), a seller taken out since signs in again, and a store blocked
since trades again. The runbook said nothing of it. **Fixed:**
- restoring for real has a step 8, beside the erased customers' step 7.
  Its query lists the changes from the audit log while the old database
  can be read, the store by its name. The changes are made again on the
  owner's word, a sign-out first;
- going back whole on the same server points to it;
- the risk register says so, under "People".

The query was run as written; "made again" was done with the people's
commands and «Магазини»'s request.

**The prune finds nothing to delete on Docker 29's image store.** The
rebuilt images replace the old ones, and the old layers stay in the build
cache, which `--filter until=720h` keeps for 30 days. That is what made
going back fast: the previous release built again in seconds, pulling
nothing. The runbook's line stays as it is: on an engine with the older
image store it deletes the untagged images, and the build cache goes after
30 days on either. The runbook now says what it does here.

## Not rehearsed

- **A real amd64 server:** the timings are emulation's on an arm64 laptop,
  not a server's. Both are hard to compare.
- **A rented server's own:** its network, its Docker installed by its
  package manager, `sudo` and `chown 10001 backups`, a clone from GitHub.
- **An engine with the older image store** (`overlay2`), where the prune
  deletes the images an update leaves untagged.
- **A build cache older than 30 days**, which the prune deletes: going back
  to a release built before then fetches its bases again.
- **A disk running short:** `docker builder prune -f` without its filter
  would free the cache that going back uses. It was not run.
- **A sign-in at Docker Hub:** every pull here was anonymous.
- **Erasures on request and access changed together** in one restore: this
  one had no erasure since its night.
  Rehearsed on 2026-12-05
  ([report](restore-erasures-access-rehearsal-2026-12-05-report.md)).
- **Telegram:** the phones signed in through the API with launch data
  signed by the tests' fake bot token.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
