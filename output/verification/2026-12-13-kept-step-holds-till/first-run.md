> **First run, kept as it was.** One miss of the script, not of the app: it expected the order's step to be answered 201, but a step is answered 200 (as the kept-work runs of 2026-12-07 and the blocked order step of 2026-12-12 read it). The step was sent once and the order went «Відправлено»; everything else held. The second run is `rehearsal.md`.

# Rehearsal: an order's «Відправлено» kept on a seller's phone: the till and the drawer while it waits

One server at main, `1a8a2bb`; started 2026-12-13 02:49:54 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.4 s)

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
2026-12-13 00:50:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=23d2535c-8a2f-4b47-a429-0a0d7c6a817d role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-3fedf3e9ee55 Creating 
 Container birka-kept-check-api-run-3fedf3e9ee55 Created 
2026-12-13 00:50:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=2691a097-19fb-424b-b779-19ecd3552c10 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-e5732f13913d Creating 
 Container birka-kept-check-api-run-e5732f13913d Created 
2026-12-13 00:50:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=9fa37d59-1a00-4287-9da1-3b5a97d75d78 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-0621b660c5d1 Creating 
 Container birka-kept-check-api-run-0621b660c5d1 Created 
2026-12-13 00:50:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=fca3a445-70df-4fde-98c9-dc866ec8a28b role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-cb2a1cc2433f Creating 
 Container birka-kept-check-api-run-cb2a1cc2433f Created 
2026-12-13 00:50:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=39cb2c3e-c5ba-4151-8737-ce8c9cfbad20 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-21775e32a323 Creating 
 Container birka-kept-check-api-run-21775e32a323 Created 
2026-12-13 00:50:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=e80eb1fa-86b0-448a-a188-235b8faa04ad role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-55766acf2f36 Creating 
 Container birka-kept-check-api-run-55766acf2f36 Created 
2026-12-13 00:50:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=3bc2a0b9-a960-45b7-aef9-172314aea9ff role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-eade29443afc Creating 
 Container birka-kept-check-api-run-eade29443afc Created 
2026-12-13 00:50:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=f3d05293-2b3e-40b9-a119-24d94a8c7215 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
1dd8b963-7193-4f00-87f0-43d35b544dec
```

**The order, as made** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '41e1f856-2ef6-48ea-944c-ed00a53d6209';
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
SELECT status FROM customer_order WHERE id = '41e1f856-2ef6-48ea-944c-ed00a53d6209';
SQL
```

```
READY_TO_DISPATCH
```

Ніна's sections before: ['Продаж', 'Замовлення', 'Каса', 'Ще']

While it waits: ['Продаж (недоступно)', 'Замовлення (недоступно)', 'Каса (недоступно)', 'Ще']

Her page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Продаж Замовлення Каса Ще ← До замовлень Лоран бежевий бежевий · M Магазин на Ринку · Ніна · замовлено 13.12 · № 41e1f856 Ще не підтверджено Операцію «Відправлено» ще не підтверджено Лоран бежевий бежевий · M · Нова пошта — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 02:50. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевіряємо кожні 20 с Перевірити результат замовлення До відправлення 13.12 Відправлено Прибув на пошту Клієнт забрав У ПОСИЛЦІ Лоран `

The order on the server: READY_TO_DISPATCH

- held: kept, never sent: «Операцію «Відправлено» ще не підтверджено» on her page; the order unsent

- held: while it waits, «Продаж», «Замовлення» and «Каса» are unavailable on her phone, as the code reads: ['Продаж (недоступно)', 'Замовлення (недоступно)', 'Каса (недоступно)', 'Ще']

# Part 3. Ніна's page back on the network

Ніна's page left open, back on the network: ['POST /api/v1/orders/41e1f856-2ef6-48ea-944c-ed00a53d6209/dispatch 200']; it says ['- heading "Лоран бежевий бежевий · M" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

**The order after her page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '41e1f856-2ef6-48ea-944c-ed00a53d6209';
SQL
```

```
DISPATCHED
```

Ніна's sections after: ['Продаж', 'Замовлення', 'Каса', 'Ще']

- DID NOT HOLD: the step sent once by itself, the order «Відправлено» (DISPATCHED); her phone keeps nothing of it: ['POST /api/v1/orders/41e1f856-2ef6-48ea-944c-ed00a53d6209/dispatch 200']

> **Finding:** the step sent once by itself, the order «Відправлено» (DISPATCHED); her phone keeps nothing of it: ['POST /api/v1/orders/41e1f856-2ef6-48ea-944c-ed00a53d6209/dispatch 200']


- held: her sections free again: ['Продаж', 'Замовлення', 'Каса', 'Ще']

The pages' console errors: {'nina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

**Removed** — ran (exit 0, 1.1 s)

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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the step sent once by itself, the order «Відправлено» (DISPATCHED); her phone keeps nothing of it: ['POST /api/v1/orders/41e1f856-2ef6-48ea-944c-ed00a53d6209/dispatch 200']
