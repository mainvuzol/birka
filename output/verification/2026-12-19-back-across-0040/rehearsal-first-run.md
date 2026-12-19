# Rehearsal: going back by the code alone across `0040` with a stocktake under way

Main at `d9877b7` (`0041_first_days_mark`), back to `50dbac4d` (main on 2026-10-10, `0038_customer_erasure`) and forward again; started 2026-12-19 13:49:00 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643, every other network internal; test secrets, the tests' fake bot token; Telegram a stand-in on the compose network (`api.telegram.org`, the rehearsal's own authority). The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

# Part 1. Installed at main, `d9877b7`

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

**Install step 3, the images, at `d9877b7`** — held (exit 0, 8.7 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.0s done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `d9877b7`** — held (exit 0, 10.7 s)

```sh
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Container birka-kept-check-db-1 Healthy 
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
{"status":"ready"}
```

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.1 s)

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
2026-12-19 11:49:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=ceb3c623-fadc-46c4-a3c9-a88cf10a8206 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b5dccff42a4d Creating 
 Container birka-kept-check-api-run-b5dccff42a4d Created 
2026-12-19 11:49:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=0e013784-a3f1-4061-9ed5-0f0e40d7d37d role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-8dcc94010981 Creating 
 Container birka-kept-check-api-run-8dcc94010981 Created 
2026-12-19 11:49:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=7a55ce46-c3bd-4597-a71d-13f58d2b0842 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-23562f6e53c9 Creating 
 Container birka-kept-check-api-run-23562f6e53c9 Created 
2026-12-19 11:49:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=d9109157-0f6c-4d62-a7f8-e8cf02749bfd role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-09630a7d6d85 Creating 
 Container birka-kept-check-api-run-09630a7d6d85 Created 
2026-12-19 11:49:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=ce589288-c8aa-4d1c-8fdd-3f38c0778248 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-03edfaa683d7 Creating 
 Container birka-kept-check-api-run-03edfaa683d7 Created 
2026-12-19 11:49:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=481198b1-3f68-4fbd-a461-c4d4e656a62d role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-30acdf4eedbc Creating 
 Container birka-kept-check-api-run-30acdf4eedbc Created 
2026-12-19 11:49:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=39c811aa-4cd1-4e33-9989-70458fe89953 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-e3b0f42cf8ab Creating 
 Container birka-kept-check-api-run-e3b0f42cf8ab Created 
2026-12-19 11:49:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=2dbf5ce1-dd39-4562-a00b-8236a44bb88b role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
6bb68ed1-cdad-4168-8f3c-d20d30f11cdf
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
d9877b7
0041_first_days_mark.py
0041_first_days_mark
```

- held: main runs on `0041_first_days_mark`

# Part 2. Telegram does not answer (staging: the stand-in never started). Олена finishes a stocktake of «Спільний склад»; Лариса begins the next on her phone and counts, the answer lost

**Олена's stocktake: the owner's message of it, 2.5 minutes on** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT m.status, m.attempts, m.sent_at IS NOT NULL, u.telegram_user_id
FROM stocktake_message m JOIN app_user u ON u.id = m.user_id;
SQL
```

```
PENDING|2|f|700000401
```

**The watcher meanwhile** — ran (exit 0, 0.1 s)

```sh
docker compose logs --since 4m backup-watch | grep -iE 'stocktake|telegram|send' | tail -6
```

```

```

- held: the stocktake finished (shortage 1); its message to the owner waits: `PENDING|2|f|700000401`

**What the server holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'stocktakes', count(*) FROM stocktake
UNION ALL SELECT 'open', count(*) FROM stocktake WHERE finished_at IS NULL
UNION ALL SELECT 'counts', count(*) FROM stocktake_count
UNION ALL SELECT 'messages', count(*) FROM stocktake_message;
SQL
```

```
stocktakes|2
open|1
counts|2
messages|1
```

Лариса's page: it says ['- status "Сервер не відповідає":', '- heading "Інвентаризація · «Спільний склад»" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]']

- held: Лариса's count of Лоран бежевий M, 7, recorded, its answer lost: her page keeps ['stocktake-count-pending'], left open, off the network; the server: {'stocktakes': 2, 'open': 1, 'counts': 2, 'messages': 1}

# Part 3. Going back by the code alone (server runbook, «Going back», 1) to `50dbac4d`, across `0041`, `0040` and `0039`

**The older commit checked out** — held (exit 0, 1.0 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-back-across-0040-1219/server/srv/birka checkout 50dbac4d
```

```
Previous HEAD position was d9877b7 docs(release): the bot during an update, and an update from before 2026-12-14 moving its database first; an older night restored from five years of data; an order's step, «Розмін» and an invoice's payment kept, each phone opened before going back (#314)
HEAD is now at 50dbac4 feat(credits): a closed store's debts are found only by the customer's whole phone, only while owed, and read whole only by the network's owner and managers (#84)
```

Staging: the rehearsal's override for a release before 2026-12-14 (one network).

**Built, started, ready** — held (exit 0, 14.3 s)

```sh
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-back-across-0040-1219/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58643 
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
50dbac4
0038_customer_erasure.py
0041_first_days_mark
```

**What `backup-watch` runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T backup-watch printenv BIRKA_RELEASE
```

```
50dbac4
```

**What the old code finds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'stocktakes', count(*) FROM stocktake
UNION ALL SELECT 'open', count(*) FROM stocktake WHERE finished_at IS NULL
UNION ALL SELECT 'counts', count(*) FROM stocktake_count
UNION ALL SELECT 'messages', count(*) FROM stocktake_message;
SQL
```

```
stocktakes|2
open|1
counts|2
messages|1
```

- held: the old code runs (`50dbac4`, its watcher `50dbac4`) on `0041_first_days_mark`, the stocktake's three tables left as they were: {'stocktakes': 2, 'open': 1, 'counts': 2, 'messages': 1}

**Telegram answers again: the stand-in started, on the old release's network** — held (exit 0, 0.2 s)

```sh
docker compose --profile telegram up -d telegram
```

```
Container birka-kept-check-telegram-1 Creating 
 Container birka-kept-check-telegram-1 Created 
 Container birka-kept-check-telegram-1 Starting 
 Container birka-kept-check-telegram-1 Started
```

Лариса's page left open, back on the network: it asked ['GET /api/v1/stocktakes/03d79586-8e14-4628-afe2-97e676bef221 404', 'GET /api/v1/stocktakes/03d79586-8e14-4628-afe2-97e676bef221/positions 404', 'POST /api/v1/stocktakes/03d79586-8e14-4628-afe2-97e676bef221/counts 404', 'GET /api/v1/ready 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/catalog/sizes 200', 'GET /api/v1/cash/drawer 200']; it says ['- heading "Інвентаризація · «Спільний склад»" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться."', '- alert:']; keeps ['stocktake-count-pending']

**The server, her page back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'stocktakes', count(*) FROM stocktake
UNION ALL SELECT 'open', count(*) FROM stocktake WHERE finished_at IS NULL
UNION ALL SELECT 'counts', count(*) FROM stocktake_count
UNION ALL SELECT 'messages', count(*) FROM stocktake_message;
SQL
```

```
stocktakes|2
open|1
counts|2
messages|1
```

- held: her count resent to the old server is refused (['POST /api/v1/stocktakes/03d79586-8e14-4628-afe2-97e676bef221/counts 404']); her page keeps it; nothing recorded

**The message, the old watcher running 4 minutes with Telegram answering** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT m.status, m.attempts, m.sent_at IS NOT NULL, u.telegram_user_id
FROM stocktake_message m JOIN app_user u ON u.id = m.user_id;
SQL
```

```
PENDING|2|f|700000401
```

**The old watcher meanwhile** — ran (exit 0, 0.1 s)

```sh
docker compose logs --since 5m backup-watch | tail -6
```

```
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-19T11:52:21.200443Z"}
backup-watch-1  | {"logger": "__main__", "error": "ClientConnectorError: Cannot connect to host api:8000 ssl:default [Connect call failed ('172.20.0.2', 8000)]", "event": "backup_watch.api_unanswered", "level": "warning", "timestamp": "2026-12-19T11:52:21.229191Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-19T11:52:21.266082Z"}
backup-watch-1  | {"logger": "__main__", "queued": 1, "sent": 0, "event": "backup_watch.told", "level": "info", "timestamp": "2026-12-19T11:52:21.530709Z"}
```

The stand-in's calls: []

- held: the old code leaves the message: 4 minutes with Telegram answering, not sent, its row as it was (`PENDING|2|f|700000401`)

# Part 4. Forward again from `50dbac4d`: «A new version» with the line before its migration for a release before 2026-12-14 (its prune left out)

**The block's first three lines: the backup, main checked out** — held (exit 0, 3.1 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-back-across-0040-1219/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-back-across-0040-1219/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-back-across-0040-1219/server/srv/birka checkout d9877b7   # if this fails, stop here
```

```
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-7801d85b0a8f Creating 
 Container birka-kept-check-ops-run-7801d85b0a8f Created 
{"started_at": "2026-12-19T11:56:24.390645+00:00", "ok": true, "problems": [], "archive": "birka-20261219T115624Z.dump.age", "bytes": 374752, "rows": 206, "drill": {"ok": true, "restore_seconds": 0.199, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T11:56:24.893754+00:00"}
Previous HEAD position was 50dbac4 feat(credits): a closed store's debts are found only by the customer's whole phone, only while owed, and read whole only by the network's owner and managers (#84)
HEAD is now at d9877b7 docs(release): the bot during an update, and an update from before 2026-12-14 moving its database first; an older night restored from five years of data; an order's step, «Розмін» and an invoice's payment kept, each phone opened before going back (#314)
```

Staging: the rehearsal's override for main; the stand-in Telegram joined to its network again.

**The stand-in Telegram, on this release's network (staging)** — held (exit 0, 3.3 s)

```sh
docker compose --profile telegram up -d telegram
```

```
Container birka-kept-check-telegram-1 Recreate 
 Container birka-kept-check-telegram-1 Recreated 
 Container birka-kept-check-telegram-1 Starting 
 Container birka-kept-check-telegram-1 Started
```

**The rest of the block, the database moved before its migration** — held (exit 0, 12.5 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-back-across-0040-1219/server/srv/birka/infra
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-back-across-0040-1219/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d --wait db   # the database on this release's network; the running app loses it until up -d
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here: see below
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready   # 502 while the API starts
```

```
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
d9877b7
0041_first_days_mark.py
0041_first_days_mark
```

- held: main runs again on `0041_first_days_mark`, nothing to migrate

**The message, main running** — held (exit 0, 0.4 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT m.status, m.attempts, m.sent_at IS NOT NULL, u.telegram_user_id
FROM stocktake_message m JOIN app_user u ON u.id = m.user_id;
SQL
```

```
SENT|3|t|700000401
```

The stand-in's messages of the stocktake: to 700000401, 0.2 min on, silent true: «Інвентаризація: склад «Спільний склад», магазин «Магазин на Ринку».
Пораховано позицій: 1. Не перевірено: 8 — їхні залишки не змінювались.
Нестача: 1 од. (позицій: 1).
Початок: Олена, 19.12 13:49. Завершення: Олена, 19.12 13:49.»

- DID NOT HOLD: main sends the message once, silent, to the owner: `SENT|3|t|700000401`

> **Finding:** main sends the message once, silent, to the owner: `SENT|3|t|700000401`


Лариса's page left open, main answering: settled by itself False; it asked []; it says ['- heading "Інвентаризація · «Спільний склад»" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться."', '- alert:']

Лариса's app opened again from the bot: settled True; it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/stocktakes/03d79586-8e14-4628-afe2-97e676bef221/counts 201']; it says ['- heading "Інвентаризація" [level=1]', '- status:', '- heading "Підрахунок записано один раз" [level=3]', '- heading "Триває з 13:52 · Лариса" [level=2]', '- heading "Попередні" [level=2]']

**What the server holds, upgraded again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'stocktakes', count(*) FROM stocktake
UNION ALL SELECT 'open', count(*) FROM stocktake WHERE finished_at IS NULL
UNION ALL SELECT 'counts', count(*) FROM stocktake_count
UNION ALL SELECT 'messages', count(*) FROM stocktake_message;
SQL
```

```
stocktakes|2
open|1
counts|2
messages|1
```

- held: after the upgrade her count is answered as recorded, once (when the app was opened again); her phone keeps nothing; the server: {'stocktakes': 2, 'open': 1, 'counts': 2, 'messages': 1}

Every call the stand-in recorded: [('sendMessage', '700000401'), ('sendMessage', '700000401'), ('sendMessage', '700000401')]

The page's console errors: ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()']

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
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- main sends the message once, silent, to the owner: `SENT|3|t|700000401`
