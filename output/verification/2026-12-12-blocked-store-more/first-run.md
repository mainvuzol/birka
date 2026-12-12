> **The first run, kept as it ran.** It stopped on the script before any phone opened: it had the owner take goods into SECOND's own warehouse, which only someone of that store directly may («Private stock location requires a direct managing-store permission», 403, `PRIVATE_WAREHOUSE`). The blocked store's people's script had Ліна, a manager of SECOND, do it; the rerun does the same ([rehearsal.md](rehearsal.md)).

# Rehearsal: a blocked store, two more kinds — a return kept there, and a seller of both stores with a sale kept there

One server at main, `6b1642f`; started 2026-12-12 16:01:00 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `6b1642f`; goods in SECOND's own warehouse; Тетяна sells a Марсель 48 there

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

**Install step 3, the images, at `6b1642f`** — held (exit 0, 1.2 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `6b1642f`** — held (exit 0, 10.3 s)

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
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-web-1 Exited 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started 
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
6b1642f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `6b1642f`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.2 s)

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
2026-12-12 14:01:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=f57a5161-f58f-456c-82cd-b3fece85cc5b role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-1210a63502e6 Creating 
 Container birka-kept-check-api-run-1210a63502e6 Created 
2026-12-12 14:01:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=91eee6fa-9d65-4292-8ff0-48f514b94d5d role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-3c1e85474764 Creating 
 Container birka-kept-check-api-run-3c1e85474764 Created 
2026-12-12 14:01:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=78c6733d-cb37-4642-963e-b59cacfea7a6 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-4e62b69d2da7 Creating 
 Container birka-kept-check-api-run-4e62b69d2da7 Created 
2026-12-12 14:01:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=e41f149b-aff2-420e-9299-adc27312df4d role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-bf1d0c98ad10 Creating 
 Container birka-kept-check-api-run-bf1d0c98ad10 Created 
2026-12-12 14:01:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=497558b8-aeea-48ba-bba9-f41981344165 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-aafd10bd872c Creating 
 Container birka-kept-check-api-run-aafd10bd872c Created 
2026-12-12 14:01:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=c9e71180-4e19-4790-bba9-d19b2c6980e1 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-d1dc2e81e3ed Creating 
 Container birka-kept-check-api-run-d1dc2e81e3ed Created 
2026-12-12 14:01:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=78e35f5f-f13e-48b7-8793-19d860e614d3 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-871bc618e4e6 Creating 
 Container birka-kept-check-api-run-871bc618e4e6 Created 
2026-12-12 14:01:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=98d79e6b-c763-4609-b9d9-af1a7e8e803e role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
04e2d1c8-f4de-48eb-992e-17ca92caabbf
```

> **Finding:** the rehearsal stopped: RuntimeError('POST /api/v1/inventory/receipts: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"inventory:receive","store_id":"866fc73c-0464-4e64-8bea-91b31e81ba47","reason":"PRIVATE_WAREHOUSE","recorded":false}}')


**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-caddy-1 Stopped 
 Container birka-kept-check-caddy-1 Removing 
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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('POST /api/v1/inventory/receipts: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"inventory:receive","store_id":"866fc73c-0464-4e64-8bea-91b31e81ba47","reason":"PRIVATE_WAREHOUSE","recorded":false}}')
