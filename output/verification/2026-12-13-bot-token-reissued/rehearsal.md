# Rehearsal: the bot's token reissued on a running server

One server at main, `1a8a2bb`; started 2026-12-13 02:10:59 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets; both bot tokens the tests' fake ones; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Ганна Платна's debt; Оксана takes 100 on her page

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.4 s)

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

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.3 s)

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
1a8a2bb
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1a8a2bb`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.0 s)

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
2026-12-13 00:11:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=36f3c34f-a391-4748-ac65-fd54f88c56ac role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-43f23c16a59b Creating 
 Container birka-kept-check-api-run-43f23c16a59b Created 
2026-12-13 00:11:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=0ac1423a-ad86-4804-9976-fdec5ecc2a25 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-7db3afb4a808 Creating 
 Container birka-kept-check-api-run-7db3afb4a808 Created 
2026-12-13 00:11:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=7e48fecd-8e39-4c3d-ac65-05661138d36a role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-ce899f14fe04 Creating 
 Container birka-kept-check-api-run-ce899f14fe04 Created 
2026-12-13 00:11:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=cfac425f-ab95-4edb-98e0-89ae1eeb725d role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-6b344ed9dccf Creating 
 Container birka-kept-check-api-run-6b344ed9dccf Created 
2026-12-13 00:11:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=a0708dc3-27b8-43fd-a9b2-2e44af4bc507 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e5c8e4f90d76 Creating 
 Container birka-kept-check-api-run-e5c8e4f90d76 Created 
2026-12-13 00:11:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=32aa7e32-091c-4544-9af7-14d1d1928eaf role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-877ec48e1ef2 Creating 
 Container birka-kept-check-api-run-877ec48e1ef2 Created 
2026-12-13 00:11:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=996c89e6-06ab-4ef7-969d-61b4399bb6ab role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-8b88de09ec9e Creating 
 Container birka-kept-check-api-run-8b88de09ec9e Created 
2026-12-13 00:11:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=5ec31de4-e7c3-445a-86cb-72832cb714bd role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
d432ad68-4b0f-49e4-a9b3-b15e5563607a
```

- held: Оксана takes 100 on her page: recorded once; Ганна Платна owes 1400.00

# Part 2. The token reissued: `.env`'s `BIRKA_TELEGRAM_BOT_TOKEN` replaced, `docker compose up -d`

**The API's container before** — ran (exit 0, 0.1 s)

```sh
docker compose ps --format '{{.Name}} {{.CreatedAt}}' api
```

```
birka-kept-check-api-1 2026-12-13 02:11:09 +0200 EET
```

`.env`: `BIRKA_TELEGRAM_BOT_TOKEN` set to the new (fake) token, as @BotFather would give it.

**The containers started again with the new `.env`** — held (exit 0, 3.4 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
Container birka-kept-check-caddy-1 Running 
 Container birka-kept-check-db-1 Running 
 Container birka-kept-check-api-1 Recreate 
 Container birka-kept-check-backup-watch-1 Recreate 
 Container birka-kept-check-backup-watch-1 Recreated 
 Container birka-kept-check-api-1 Recreated 
 Container birka-kept-check-web-1 Starting 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The API's container after** — ran (exit 0, 0.1 s)

```sh
docker compose ps --format '{{.Name}} {{.CreatedAt}}' api
```

```
birka-kept-check-api-1 2026-12-13 02:11:25 +0200 EET
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
1a8a2bb
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API's container made anew with the new token (`birka-kept-check-api-1 2026-12-13 02:11:09 +0200 EET` → `birka-kept-check-api-1 2026-12-13 02:11:25 +0200 EET`)

# Part 3. Оксана's page left open takes 200 more; the owner's session made before reads

It asked ['GET /api/v1/stock-locations 200', 'GET /api/v1/credits/customers 200', 'GET /api/v1/catalog/stock-options 200', 'POST /api/v1/credits/21b193ce-718b-4949-849d-218eee46aa1b/payments 201', 'GET /api/v1/credits/customers 200', 'GET /api/v1/credits/customers 200']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 200,00 грн Внесок 200,00 грн прийнято готівкою. Залишок боргу 1 200,00 грн. Лоран шоколад шоколад × 1 Залишок боргу 1 200,00 грн Усього винні магазину «Магазин на Ринку» 1 200,00 грн Відкрити борг До боргів`

- held: her page signed in before keeps working: 200 recorded once, no sign-in asked; the owner's session made before reads: Ганна Платна owes 1200.00

# Part 4. Signing in after the reissue: with data signed by the old token, then by the new one

Signed with the old token: 401, {'code': 'INVALID_INIT_DATA', 'message': 'Telegram init data could not be verified'}

Signed with the new token: 200

Оксана's app opened again from the bot, the phones' server signing with the new token: it asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/catalog/stock-options 200']; it says `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S 6 M 8 L 6 XL 12 Лоран шоколад шоколад M 12 L 21 Марсель чорний чорний 48 4 50 4 52 4 Кошик порожній — знайдіть модель угорі.`

- held: the old token's data refused (401, `INVALID_INIT_DATA`); the new token's signs in (200); Оксана's app opened again signs in and shows the till

The page's console errors: []

**Removed** — ran (exit 0, 1.1 s)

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
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
