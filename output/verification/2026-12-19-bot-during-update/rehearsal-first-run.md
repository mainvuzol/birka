# Rehearsal: the bot during an update, and a stocktake's message waiting while the old code runs

From `7d6835db` (main on 2026-10-16, `0040_warehouse_stocktake`) to main at `ab4d783` (`0041_first_days_mark`); started 2026-12-19 12:22:44 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643, every other network internal; test secrets, the tests' fake bot token; Telegram a stand-in on the compose network (`api.telegram.org`, the rehearsal's own authority); the administrator `700000498`, a test id.

# Part 1. The shop on `7d6835db`; the administrator's id; the stand-in Telegram

**Install step 2: .env from the example** — held (exit 0, 0.0 s)

```sh
cp .env.example .env && chmod 600 .env
```

```

```

**POSTGRES_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.0 s)

```sh
openssl rand -base64 32
```

```
(not logged)
```

**BIRKA_APP_DB_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.0 s)

```sh
openssl rand -base64 32
```

```
(not logged)
```

**BIRKA_SESSION_SECRET: `openssl rand -base64 48`** — held (exit 0, 0.0 s)

```sh
openssl rand -base64 48
```

```
(not logged)
```

**Install step 3, the images, at `7d6835db`** — held (exit 0, 8.9 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.6s done
#16 DONE 0.6s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `7d6835db`** — held (exit 0, 12.7 s)

```sh
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58643 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.6 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" --with-child-warehouse
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER --name "Оксана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000406 --store MAIN --role SELLER --name "Дарина"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 --store MAIN --role SELLER --name "Ніна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000431 --store MAIN --role SELLER --name "Віра"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 --store MAIN --role MANAGER --name "Лариса"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000435 --store MAIN --role MANAGER --name "Олена"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000436 --store MAIN --role MANAGER --name "Богдана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000433 --store SECOND --role SELLER --name "Тетяна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000437 --store SECOND --role SELLER --name "Зоряна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000434 --store MAIN --role SELLER --name "Марко"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000434 --store SECOND --role SELLER

```

```
2026-12-19 10:23:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=8b0b1ac6-f1dc-451c-af83-ac688ed320e3 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b1e84c6f26e1 Creating 
 Container birka-kept-check-api-run-b1e84c6f26e1 Created 
2026-12-19 10:23:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=7c064c98-4c7a-4107-ba54-60968f3da488 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-23aa3278ea4b Creating 
 Container birka-kept-check-api-run-23aa3278ea4b Created 
2026-12-19 10:23:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=a96a5af3-4e7c-4cb7-8121-5cc595bf98ee role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-7af490d3eac5 Creating 
 Container birka-kept-check-api-run-7af490d3eac5 Created 
2026-12-19 10:23:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=fb96538f-e5b1-4150-b597-444cb0eabd94 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-d47e71e3158e Creating 
 Container birka-kept-check-api-run-d47e71e3158e Created 
2026-12-19 10:23:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=86f10cab-4fb6-4951-a340-e0bc28538ed4 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-53352d009900 Creating 
 Container birka-kept-check-api-run-53352d009900 Created 
2026-12-19 10:23:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=677d0afc-1534-4a40-a878-622bb6dc2453 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-a55f03d1e5e9 Creating 
 Container birka-kept-check-api-run-a55f03d1e5e9 Created 
2026-12-19 10:23:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=c6cc7bae-ad04-4f72-a974-9d97d67fcf02 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-eec80ab92270 Creating 
 Container birka-kept-check-api-run-eec80ab92270 Created 
2026-12-19 10:23:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=10a4756a-2b7f-490a-b50c-71bcf9457f86 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
328c04e8-15ac-4e04-9bb9-63598a1e5b7d
```

**Step 8a: the administrator's id in `.env`, the watcher started again; the stand-in up** — held (exit 0, 1.3 s)

```sh
docker compose up -d
docker compose --profile telegram up -d telegram
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-web-1 Exited 
 Container birka-kept-check-telegram-1 Creating 
 Container birka-kept-check-telegram-1 Created 
 Container birka-kept-check-telegram-1 Starting 
 Container birka-kept-check-telegram-1 Started 
{"status":"ready"}
```

**The watcher's start** — ran (exit 0, 0.1 s)

```sh
docker compose logs backup-watch | grep 'backup_watch.started' | tail -1
```

```
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 1, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-19T10:23:21.507561Z"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
7d6835d
0040_warehouse_stocktake.py
0040_warehouse_stocktake
```

- held: `7d6835db` runs; its watcher knows one administrator

# Part 2 (U1). «A new version», its migration line left out, as if it failed and the rest was pasted anyway

The block as printed, its lines: 10; left out here: `docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here: see below` and the prune.

**The block's first three lines: the backup, the new release checked out** — held (exit 0, 3.2 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka checkout ab4d783   # if this fails, stop here
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-89b8cd526309 Creating 
 Container birka-kept-check-ops-run-89b8cd526309 Created 
{"started_at": "2026-12-19T10:23:42.470992+00:00", "ok": true, "problems": [], "archive": "birka-20261219T102342Z.dump.age", "bytes": 370683, "rows": 196, "drill": {"ok": true, "restore_seconds": 0.19, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T10:23:42.986661+00:00"}
Previous HEAD position was 7d6835d feat(till): the counter's work in one row with «Ще» for the rest, a header of one line, and the till's reminder to type the paper once the server is back (#93)
HEAD is now at ab4d783 docs(release): every phone opened before going back whole, and the old database gone with a sale kept by a person given a role after the night; owner question № 110; stale «Not rehearsed» bullets pointed (#313)
```

Staging: the rehearsal's override for main; the stand-in Telegram joined to its network again.

**The stand-in Telegram, on this release's network (staging)** — held (exit 0, 3.3 s)

```sh
docker compose --profile telegram up -d telegram
```

```
Network birka-kept-check_edge Creating 
 Network birka-kept-check_edge Created 
 Container birka-kept-check-telegram-1 Recreate 
 Container birka-kept-check-telegram-1 Recreated 
 Container birka-kept-check-telegram-1 Starting 
 Container birka-kept-check-telegram-1 Started
```

**The rest of the block but its migration: the build, the rights, `up -d`** — DID NOT HOLD (exit 1, 6.6 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
```

```
  File "/usr/local/lib/python3.12/asyncio/base_events.py", line 905, in getaddrinfo
    return await self.run_in_executor(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/concurrent/futures/thread.py", line 59, in run
    result = self.fn(*self.args, **self.kwargs)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/socket.py", line 978, in getaddrinfo
    for res in _socket.getaddrinfo(host, port, family, type, proto, flags):
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
socket.gaierror: [Errno -3] Temporary failure in name resolution
```

> **Finding:** the rehearsal stopped: RuntimeError('The rest of the block but its migration: the build, the rights, `up -d` exited 1')


**Removed** — ran (exit 0, 3.5 s)

```sh
docker compose --profile ops --profile telegram down -v --remove-orphans
```

```
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Container birka-kept-check-telegram-1 Stopped 
 Container birka-kept-check-telegram-1 Removing 
 Container birka-kept-check-telegram-1 Removed 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('The rest of the block but its migration: the build, the rights, `up -d` exited 1')
