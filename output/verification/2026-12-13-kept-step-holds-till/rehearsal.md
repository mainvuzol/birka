# Rehearsal: an order's «Відправлено» kept on a seller's phone: the till and the drawer while it waits

One server at main, `1a8a2bb`; started 2026-12-13 02:50:50 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; the owner's order at MAIN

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.9 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.4 s)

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
2026-12-13 00:51:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=75fa4d68-f42a-491c-bcf8-e3b5eea61b21 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-87ca19c3e450 Creating 
 Container birka-kept-check-api-run-87ca19c3e450 Created 
2026-12-13 00:51:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=0f299fec-ee15-4c48-81ad-e34df5c84514 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-3983d5c4543c Creating 
 Container birka-kept-check-api-run-3983d5c4543c Created 
2026-12-13 00:51:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=c6e74d70-3e7a-48b7-99a2-bb48b30bb6cd role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-053ce0746833 Creating 
 Container birka-kept-check-api-run-053ce0746833 Created 
2026-12-13 00:51:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=e5c74d2d-ee37-4631-b968-2ea5c0263993 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-20390f5bb439 Creating 
 Container birka-kept-check-api-run-20390f5bb439 Created 
2026-12-13 00:51:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=3f35416c-a842-4270-9a54-30c9c7f6dd4a role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-43366053ed48 Creating 
 Container birka-kept-check-api-run-43366053ed48 Created 
2026-12-13 00:51:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=5b9a175c-4f9c-47a8-90fd-3bf1a6a01f32 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-f476f7606859 Creating 
 Container birka-kept-check-api-run-f476f7606859 Created 
2026-12-13 00:51:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=f705d32e-1e15-4b44-81ca-e6bb80aa7d96 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-d7914a20da46 Creating 
 Container birka-kept-check-api-run-d7914a20da46 Created 
2026-12-13 00:51:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=c5cc7e74-9ccc-4b45-a8f8-230cc4feacdb role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
c2030a1f-28a7-413d-9f1d-e588f13d8ca8
```

**The order, as made** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '461d015a-84e8-4b02-84be-e17f66eb7e26';
SQL
```

```
READY_TO_DISPATCH
```

- held: the order at MAIN waits to be sent: READY_TO_DISPATCH

# Part 2. Ніна: the order's card, «Відправити», «Відправлено» with no network

**The order while her step waits** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '461d015a-84e8-4b02-84be-e17f66eb7e26';
SQL
```

```
READY_TO_DISPATCH
```

Ніна's sections before: ['Продаж', 'Замовлення', 'Каса', 'Ще']

While it waits: ['Продаж (недоступно)', 'Замовлення (недоступно)', 'Каса (недоступно)', 'Ще']

Her page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Продаж Замовлення Каса Ще ← До замовлень Лоран бежевий бежевий · M Магазин на Ринку · Ніна · замовлено 13.12 · № 461d015a Ще не підтверджено Операцію «Відправлено» ще не підтверджено Лоран бежевий бежевий · M · Нова пошта — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 02:51. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевіряємо кожні 20 с Перевірити результат замовлення До відправлення 13.12 Відправлено Прибув на пошту Клієнт забрав У ПОСИЛЦІ Лоран `

The order on the server: READY_TO_DISPATCH

- held: kept, never sent: «Операцію «Відправлено» ще не підтверджено» on her page; the order unsent

- held: while it waits, «Продаж», «Замовлення» and «Каса» are unavailable on her phone, as the code reads: ['Продаж (недоступно)', 'Замовлення (недоступно)', 'Каса (недоступно)', 'Ще']

# Part 3. Ніна's page back on the network

Ніна's page left open, back on the network: ['POST /api/v1/orders/461d015a-84e8-4b02-84be-e17f66eb7e26/dispatch 200']; it says ['- heading "Лоран бежевий бежевий · M" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

**The order after her page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '461d015a-84e8-4b02-84be-e17f66eb7e26';
SQL
```

```
DISPATCHED
```

Ніна's sections after: ['Продаж', 'Замовлення', 'Каса', 'Ще']

- held: the step sent once by itself, the order «Відправлено» (DISPATCHED); her phone keeps nothing of it: ['POST /api/v1/orders/461d015a-84e8-4b02-84be-e17f66eb7e26/dispatch 200']

- held: her sections free again: ['Продаж', 'Замовлення', 'Каса', 'Ще']

The pages' console errors: {'nina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-caddy-1 Stopped 
 Container birka-kept-check-caddy-1 Removing 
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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
