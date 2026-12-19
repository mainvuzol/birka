# Rehearsal: the bot during an update, and a stocktake's message waiting while the old code runs

From `7d6835db` (main on 2026-10-16, `0040_warehouse_stocktake`) to main at `ab4d783` (`0041_first_days_mark`); started 2026-12-19 12:27:01 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643, every other network internal; test secrets, the tests' fake bot token; Telegram a stand-in on the compose network (`api.telegram.org`, the rehearsal's own authority); the administrator `700000498`, a test id.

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

**Install step 3, the images, at `7d6835db`** — held (exit 0, 2.3 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.3s done
#16 DONE 0.4s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `7d6835db`** — held (exit 0, 10.5 s)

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
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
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
2026-12-19 10:27:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=6c43d0db-3d05-4f9f-811d-96ebc8ce7064 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-d7cfaa7aa15a Creating 
 Container birka-kept-check-api-run-d7cfaa7aa15a Created 
2026-12-19 10:27:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=87080031-2e59-44af-9800-66eea6dc348b role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-3d2dbd6c0b00 Creating 
 Container birka-kept-check-api-run-3d2dbd6c0b00 Created 
2026-12-19 10:27:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=ddd2393a-cfbe-4ec5-9ab0-f01f930ca6f5 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-7164bff32026 Creating 
 Container birka-kept-check-api-run-7164bff32026 Created 
2026-12-19 10:27:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=47236921-cca2-45d0-80d2-9ea7c88a4ae4 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-e7460b001c79 Creating 
 Container birka-kept-check-api-run-e7460b001c79 Created 
2026-12-19 10:27:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=7f95d6ec-bd0e-4d88-b970-0fc9f317b5f3 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e1be8cca226e Creating 
 Container birka-kept-check-api-run-e1be8cca226e Created 
2026-12-19 10:27:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=c3f192df-24ba-441a-bf11-e97ae51433a5 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-7d23b70e35ab Creating 
 Container birka-kept-check-api-run-7d23b70e35ab Created 
2026-12-19 10:27:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=ad57b80c-3295-4ca3-90af-5583ae459cf0 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-e52e03f0949f Creating 
 Container birka-kept-check-api-run-e52e03f0949f Created 
2026-12-19 10:27:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=48f433b1-7a08-4933-9c33-ec7ece71dab7 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
559b9e96-7b8a-4ef6-85eb-8385d5c58b0a
```

**Step 8a: the administrator's id in `.env`, the watcher started again; the stand-in up** — held (exit 0, 1.2 s)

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

**The watcher's start** — ran (exit 0, 0.2 s)

```sh
docker compose logs backup-watch | grep 'backup_watch.started' | tail -1
```

```
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 1, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-19T10:27:29.245955Z"}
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

# Part 2 (U1). «A new version» pasted whole, as into a terminal: each line runs whatever the one before did

The block as printed: 10 lines; its prune is not run here.

**The block's first three lines: the backup, the new release checked out** — held (exit 0, 3.0 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka checkout ab4d783   # if this fails, stop here
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-2bc689b8a93c Creating 
 Container birka-kept-check-ops-run-2bc689b8a93c Created 
{"started_at": "2026-12-19T10:27:50.395968+00:00", "ok": true, "problems": [], "archive": "birka-20261219T102750Z.dump.age", "bytes": 370666, "rows": 196, "drill": {"ok": true, "restore_seconds": 0.186, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T10:27:50.889324+00:00"}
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

**Pasted, line 5** — ran (exit 0, 1.3 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
docker compose build && docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.0s done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

**Pasted, line 6** — ran (exit 1, 0.8 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here: see below
```

```
    result = self.fn(*self.args, **self.kwargs)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/socket.py", line 978, in getaddrinfo
    for res in _socket.getaddrinfo(host, port, family, type, proto, flags):
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
socket.gaierror: [Errno -3] Temporary failure in name resolution
```

**Pasted, line 7** — ran (exit 1, 0.6 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
```

```
    result = self.fn(*self.args, **self.kwargs)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/socket.py", line 978, in getaddrinfo
    for res in _socket.getaddrinfo(host, port, family, type, proto, flags):
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
socket.gaierror: [Errno -3] Temporary failure in name resolution
```

**Pasted, line 8** — ran (exit 0, 6.9 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
docker compose up -d
```

```
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started
```

**Pasted, line 9: readiness (three tries here, not thirty)** — ran (exit 0, 6.2 s)

```sh
curl -kfsS --retry 3 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready && echo "exit 0" || echo "exit $?"
```

```
curl: (56) The requested URL returned error: 502
curl: (56) The requested URL returned error: 503
curl: (56) The requested URL returned error: 503
curl: (56) Invalid status line
exit 56
```

- held: the migration and the rights fail, neither reaching the database (`Temporary failure in name resolution`), exits {5: 1, 6: 1}; the build and `up -d` hold

**Readiness from outside** — ran (exit 0, 0.0 s)

```sh
curl -ksS https://localhost:58643/api/v1/ready; echo
```

```
{"status":"not_ready","reason":"schema"}
```

Meanwhile, the owner: `GET /api/v1/me` 200; a sale 503 `{"code": "SERVER_UNAVAILABLE", "message": "Сервер тимчасово недоступний.", "details": {"reason": "SCHEMA"}}`

The stand-in's messages since `up -d`: to 700000401, 0.0 min on, silent true: «✅ Резервна копія знову працює: копію зроблено й перевірено відновленням.»; to 700000401, 5.0 min on, silent false: «⚠️ База не оновлена до цієї версії застосунку: міграцію не виконано. Продавці продають на папері.»; to 700000498, 5.0 min on, silent false: «⚠️ База не оновлена до цієї версії застосунку: міграцію не виконано. Продавці продають на папері.»

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.3 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
ab4d783
0041_first_days_mark.py
0040_warehouse_stocktake
```

- held: main runs on `0040_warehouse_stocktake`: the block's readiness line fails (exit 56), readiness says `schema`; the owner and the administrator each told once, 5.0 minutes after `up -d`: to 700000401, 5.0 min on, silent false: «⚠️ База не оновлена до цієї версії застосунку: міграцію не виконано. Продавці продають на папері.»; to 700000498, 5.0 min on, silent false: «⚠️ База не оновлена до цієї версії застосунку: міграцію не виконано. Продавці продають на папері.»

**The watcher's lines** — ran (exit 0, 0.1 s)

```sh
docker compose logs --since 15m backup-watch | grep -E 'server_trouble|incident|telegram' | tail -8
```

```
backup-watch-1  | {"logger": "__main__", "kind": "NOT_ANSWERING", "moment": "START", "event": "backup_watch.server_trouble", "level": "warning", "timestamp": "2026-12-19T10:33:06.603201Z"}
```

The administrator reads the error, and the runbook's paragraph for a release before 2026-12-14: the database moved, then the block again from the migration.

**The paragraph's line, then the block from its migration** — held (exit 0, 2.8 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
docker compose up -d --wait db   # the database on this release's network; the running app loses it until up -d
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here: see below
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready   # 502 while the API starts
```

```
 Container birka-kept-check-db-1 Running 
 Container birka-kept-check-api-1 Running 
 Container birka-kept-check-backup-watch-1 Running 
 Container birka-kept-check-web-1 Starting 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-web-1 Exited 
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.3 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
ab4d783
0041_first_days_mark.py
0041_first_days_mark
```

- held: main runs on `0041_first_days_mark`; each told again once: to 700000401, 0.9 min on, silent false: «✅ Сервер знову відповідає: продажі з паперу можна вносити. Тривало 6 хв.»; to 700000498, 0.9 min on, silent false: «✅ Сервер знову відповідає: продажі з паперу можна вносити. Тривало 6 хв.»

# Part 3 (U2). On main, Лариса finishes a stocktake while Telegram does not answer; the server goes back by the code alone

**Telegram stops answering: the stand-in stopped** — held (exit 0, 3.2 s)

```sh
docker compose --profile telegram stop telegram
```

```
Container birka-kept-check-telegram-1 Stopping 
 Container birka-kept-check-telegram-1 Stopped
```

**The owner's message of it, 2.5 minutes on** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status, attempts, left(coalesce(last_error, ''), 80), u.telegram_user_id
FROM stocktake_message m JOIN app_user u ON u.id = m.user_id;
SQL
```

```
PENDING|2|TelegramNetworkError: HTTP Client says - ClientConnectorDNSError: Cannot connect|700000401
```

**The watcher meanwhile** — ran (exit 0, 0.1 s)

```sh
docker compose logs --since 4m backup-watch | grep -iE 'stocktake|telegram|unsent|send' | tail -6
```

```

```

- held: the stocktake finished (shortage 1); its message to the owner waits: `PENDING|2|TelegramNetworkError: HTTP Client says - ClientConnectorDNSError: Cannot connect|700000401`

Going back by the code alone (server runbook, «Going back», 1): the previous commit checked out, exported, built, `up -d`, readiness.

**The previous commit checked out** — held (exit 0, 1.8 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka checkout 7d6835db
```

```
Previous HEAD position was ab4d783 docs(release): every phone opened before going back whole, and the old database gone with a sale kept by a person given a role after the night; owner question № 110; stale «Not rehearsed» bullets pointed (#313)
HEAD is now at 7d6835d feat(till): the counter's work in one row with «Ще» for the rest, a header of one line, and the till's reminder to type the paper once the server is back (#93)
```

Staging: the rehearsal's override for the old release (the stand-in stays stopped).

**Built, started, ready** — held (exit 0, 11.4 s)

```sh
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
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
7d6835d
0040_warehouse_stocktake.py
0041_first_days_mark
```

**What `backup-watch` runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T backup-watch printenv BIRKA_RELEASE
```

```
7d6835d
```

**The message, the old watcher running** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM stocktake_message;
SQL
```

```
PENDING
```

**Telegram answers again: the stand-in started, on the old release's network** — held (exit 0, 0.2 s)

```sh
docker compose --profile telegram up -d telegram
```

```
Container birka-kept-check-telegram-1 Recreate 
 Container birka-kept-check-telegram-1 Recreated 
 Container birka-kept-check-telegram-1 Starting 
 Container birka-kept-check-telegram-1 Started
```

**The message, Telegram answering** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status, attempts, sent_at IS NOT NULL FROM stocktake_message;
SQL
```

```
SENT|4|t
```

The stand-in's messages of the stocktake: to 700000401, 0.5 min on, silent true: «Інвентаризація: склад «Спільний склад», магазин «Магазин на Ринку».
Пораховано позицій: 1. Не перевірено: 8 — їхні залишки не змінювались.
Нестача: 1 од. (позицій: 1).
Початок: Лариса, 19.12 12:34. Завершення: Лариса, 19.12 12:34.»

- held: the old code (`7d6835d` on `0041`, its watcher `7d6835d`) sends the message main wrote, once, to the owner, once Telegram answers: `SENT|4|t`

# Part 4. Forward again from `7d6835db`: «A new version» with the paragraph's line before its migration (its prune left out)

**The block's first three lines** — held (exit 0, 3.1 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka checkout ab4d783   # if this fails, stop here
```

```
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-f7a78b5fe787 Creating 
 Container birka-kept-check-ops-run-f7a78b5fe787 Created 
{"started_at": "2026-12-19T10:39:14.199824+00:00", "ok": true, "problems": [], "archive": "birka-20261219T103914Z.dump.age", "bytes": 374637, "rows": 206, "drill": {"ok": true, "restore_seconds": 0.21, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T10:39:14.697334+00:00"}
Previous HEAD position was 7d6835d feat(till): the counter's work in one row with «Ще» for the rest, a header of one line, and the till's reminder to type the paper once the server is back (#93)
HEAD is now at ab4d783 docs(release): every phone opened before going back whole, and the old database gone with a sale kept by a person given a role after the night; owner question № 110; stale «Not rehearsed» bullets pointed (#313)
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

**The rest of the block, the database moved before its migration** — held (exit 0, 13.8 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka/infra
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-bot-during-update-1219/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d --wait db   # the database on this release's network; the running app loses it until up -d
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here: see below
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready   # 502 while the API starts
```

```
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-web-1 Exited 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58643 
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.4 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
ab4d783
0041_first_days_mark.py
0041_first_days_mark
```

- held: main again on `0041_first_days_mark`, the block 14 s; in the 7 minutes after it the bot said nothing (none), and the stocktake's message was not sent again

Every call the stand-in recorded: [('sendMessage', '700000401'), ('sendMessage', '700000401'), ('sendMessage', '700000401'), ('sendMessage', '700000498'), ('sendMessage', '700000401'), ('sendMessage', '700000498'), ('sendMessage', '700000401')]

**Removed** — ran (exit 0, 3.6 s)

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
