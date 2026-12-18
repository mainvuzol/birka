# Rehearsal: a sale at MAIN and a return taken at SECOND, of days before the stores' first counts, each fixed by its store's manager on «Інший день»

One server at main, `1aa95ba`; started 2026-12-18 00:34:00 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1aa95ba`; Ліна, SECOND's manager; before any count, Оксана's sale of 1 200 marked «Картка», and a sale of 900 taken back at SECOND, the refund marked «Картка»; then each store's first count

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

**Install step 3, the images, at `1aa95ba`** — held (exit 0, 7.6 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.1s done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `1aa95ba`** — held (exit 0, 10.6 s)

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

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
1aa95ba
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1aa95ba`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.0 s)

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
2026-12-17 22:34:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=b29b7a40-d619-4b4b-a262-8904fa445cb0 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-42c0e02ee8d8 Creating 
 Container birka-kept-check-api-run-42c0e02ee8d8 Created 
2026-12-17 22:34:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=2330ec12-628a-471d-bbbd-51fe6cfd3dde role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-8ebfb88f8397 Creating 
 Container birka-kept-check-api-run-8ebfb88f8397 Created 
2026-12-17 22:34:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=7e121c20-4534-4010-91de-7f10b0e0f84c role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-7e1c286355ab Creating 
 Container birka-kept-check-api-run-7e1c286355ab Created 
2026-12-17 22:34:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=fcdd3083-2767-4822-bacf-a0eb160c4df7 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-0c01bb9696d9 Creating 
 Container birka-kept-check-api-run-0c01bb9696d9 Created 
2026-12-17 22:34:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=65fb7b7c-42e1-43fb-bb07-dd6b1412534f role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e9a6236f7364 Creating 
 Container birka-kept-check-api-run-e9a6236f7364 Created 
2026-12-17 22:34:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=b5c05c3d-7e65-454f-9cd2-6756dc20fd09 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-33308896dfa8 Creating 
 Container birka-kept-check-api-run-33308896dfa8 Created 
2026-12-17 22:34:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=7c174571-1b97-4b3b-b919-9e95681e712c role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-eeba55aad527 Creating 
 Container birka-kept-check-api-run-eeba55aad527 Created 
2026-12-17 22:34:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=196e048b-4c21-42cd-aeb7-37d5f50db089 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-40921dfaf932 Creating 
 Container birka-kept-check-api-run-40921dfaf932 Created 
2026-12-17 22:34:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=05199c5e-8886-43d7-9b22-ec5478817eca role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
a4701e3a-1552-49f8-9053-0591f091b9f9
```

> **Finding:** the rehearsal stopped: RuntimeError('POST /api/v1/sales/6b5fe28f-24b7-48f7-bd8d-c78e8f2456da/refunds: 422 {"code":"VALIDATION_ERROR","message":"Intact goods go back to the warehouse they were sold from","details":{"reason":"SOLD_FROM","sale_item_id":"78ca52de-e3d5-45be-b153-f2686cbd3a54","sold_from_location_id":"a09b2a71-675c-46d7-830e-b5f92a12f2a1","recorded":false}}')


**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-caddy-1 Removed 
 Container birka-kept-check-web-1 Stopping 
 Container birka-kept-check-api-1 Stopping 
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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('POST /api/v1/sales/6b5fe28f-24b7-48f7-bd8d-c78e8f2456da/refunds: 422 {"code":"VALIDATION_ERROR","message":"Intact goods go back to the warehouse they were sold from","details":{"reason":"SOLD_FROM","sale_item_id":"78ca52de-e3d5-45be-b153-f2686cbd3a54","sold_from_location_id":"a09b2a71-675c-46d7-830e-b5f92a12f2a1","recorded":false}}')
