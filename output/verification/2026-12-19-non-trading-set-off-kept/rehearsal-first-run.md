# Rehearsal: a set-off and a write-off kept on the owner's phone for a store that does not trade

One server at main, `6976f6b`; started 2026-12-19 16:26:29 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `6976f6b`; SECOND returns a coat to «Зоря» and owes «Зоря» and «Фортуна» an invoice each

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

**Install step 3, the images, at `6976f6b`** — held (exit 0, 1.4 s)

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

**Install step 4 and 8's directory, at `6976f6b`** — held (exit 0, 10.4 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.7 s)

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
2026-12-19 14:26:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=788771d9-22f4-4d9d-bc8e-2ef974ec0c0f role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-1979e6495bbe Creating 
 Container birka-kept-check-api-run-1979e6495bbe Created 
2026-12-19 14:26:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=99561830-bdbd-4324-b914-69384dee91ef role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-32afaa3d5c60 Creating 
 Container birka-kept-check-api-run-32afaa3d5c60 Created 
2026-12-19 14:26:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=666fe0cd-922f-4fb2-9cb1-82f41c0d56e0 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-5dffc824ecf2 Creating 
 Container birka-kept-check-api-run-5dffc824ecf2 Created 
2026-12-19 14:26:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=ace6bb5a-cd6f-4f8f-a153-3c9fddcc7c07 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-334ad67c7dcf Creating 
 Container birka-kept-check-api-run-334ad67c7dcf Created 
2026-12-19 14:26:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=a5b6a269-447c-47c8-9751-94521d4bcaa2 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-698cca8a9a3d Creating 
 Container birka-kept-check-api-run-698cca8a9a3d Created 
2026-12-19 14:26:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=9d0fe2c0-46af-4f62-a138-f50c99cd8ef4 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-0d59f3adfd94 Creating 
 Container birka-kept-check-api-run-0d59f3adfd94 Created 
2026-12-19 14:26:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=f1183bd2-7bef-4f7a-80c5-c467cd82dc7a role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-f51e90e61cad Creating 
 Container birka-kept-check-api-run-f51e90e61cad Created 
2026-12-19 14:26:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=dfb0e869-9765-46c4-ba2b-be116ff4ca95 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
67c9100d-73a7-46d2-9bdb-dd92ffbc585a
```

> **Finding:** the rehearsal stopped: RuntimeError('POST /api/v1/inventory/receipts: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"inventory:receive","store_id":"9afd916f-0013-4f81-bd8c-28dc5b01d924","reason":"PRIVATE_WAREHOUSE","recorded":false}}')


**Removed** — ran (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-caddy-1 Removed 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-web-1 Stopping 
 Container birka-kept-check-web-1 Stopped 
 Container birka-kept-check-web-1 Removing 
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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('POST /api/v1/inventory/receipts: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"inventory:receive","store_id":"9afd916f-0013-4f81-bd8c-28dc5b01d924","reason":"PRIVATE_WAREHOUSE","recorded":false}}')
