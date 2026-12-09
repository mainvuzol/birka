# Rehearsal: an order's step, a delivery, a stock correction, a return to a supplier and the drawer's first count kept on phones while the server goes back; a store archived with goods of its own and an open order

From `7d6835db` (main on 2026-10-16, schema `0040_warehouse_stocktake`) to main at `115c4055` (`0041_first_days_mark`) and back; started 2026-12-07 22:57:59 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone rehearsal, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. `7d6835db` installed and used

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

**Install step 3, the images, at `7d6835db`** — held (exit 0, 2.0 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.3s done
#16 DONE 0.3s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `7d6835db`** — held (exit 0, 10.4 s)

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
7d6835db
0040_warehouse_stocktake.py
0040_warehouse_stocktake
```

- held: the API runs `7d6835db`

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
2026-12-07 20:58:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=413e04cb-a8fd-4d30-9448-45072fded163 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-a7313d487383 Creating 
 Container birka-kept-check-api-run-a7313d487383 Created 
2026-12-07 20:58:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=f4569a85-36bf-4985-a879-dcf05bf49329 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-2b82295ac2db Creating 
 Container birka-kept-check-api-run-2b82295ac2db Created 
2026-12-07 20:58:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=9ed6f5db-2eee-4dda-bdc3-047666ba63d8 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-388da71a096c Creating 
 Container birka-kept-check-api-run-388da71a096c Created 
2026-12-07 20:58:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=77c918ee-6b49-4a6e-a0a9-ed4b3431962a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-451ed5c0ba0e Creating 
 Container birka-kept-check-api-run-451ed5c0ba0e Created 
2026-12-07 20:58:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=224d7c7a-498f-4654-8ecf-4c7620c3c066 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-4bd43ff0bd06 Creating 
 Container birka-kept-check-api-run-4bd43ff0bd06 Created 
2026-12-07 20:58:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=a2990650-e569-4776-aadf-6eaa6aea492f role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-6855a0c3bb9a Creating 
 Container birka-kept-check-api-run-6855a0c3bb9a Created 
2026-12-07 20:58:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=9c2bf7cb-7dca-45da-9507-f6b1f584ec07 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-5c3ba1d41977 Creating 
 Container birka-kept-check-api-run-5c3ba1d41977 Created 
2026-12-07 20:58:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=d7303f2b-1f12-4651-bf15-5c8173cb2a5a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
641de602-e2c3-456b-a4dc-676c3957b229
```

**What the server holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|9
adjustments|0
supplier_returns|0
dispatched|0
orders|2
closes|0
suppliers|1
sales|0
```

Used at `7d6835db`, through the API: three models; deliveries into «Спільний склад»; the supplier «Беларді»; two orders of MAIN by «Нова пошта», Марсель 48 (A) and 50 (B), both READY_TO_DISPATCH. State: {'receipts': 9, 'adjustments': 0, 'supplier_returns': 0, 'dispatched': 0, 'orders': 2, 'closes': 0, 'suppliers': 1, 'sales': 0}

# Part 2. A new version, `7d6835db` → `115c4055`; the pages opened

**A new version (server runbook), the block whole** — held (exit 0, 10.3 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka checkout 115c4055
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-web-1 Starting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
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
115c4055
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `115c4055` on schema `0041_first_days_mark`

Оксана, Дарина, Лариса, Олена and Ніна opened the app: the new page, `/assets/index-Dz3mSGVS.js`.

# Part 3. Going back, 2: the downgrade, with five operations kept

**What the server holds before anything is kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|9
adjustments|0
supplier_returns|0
dispatched|0
orders|2
closes|0
suppliers|1
sales|0
```

- held: with no network, Оксана's phone keeps a delivery it never sent (Лоран шоколад L, 2): «Приймання ще не підтверджено»

- held: Дарина's «Відправлено» of order B (the list's first row) recorded, its answer lost (200); the phone keeps it, then loses its network: ['- status "Сервер не відповідає":', '- heading "Марсель чорний чорний · 50" [level=1]', '- heading "Операцію «Відправлено» ще не підтверджено" [level=3]']

- held: with no network, Лариса's phone keeps a correction it never sent (Лоран бежевий M, «Втрачено», −1): «Коригування ще не підтверджено»

- held: Олена's return to «Беларді» (Лоран бежевий S, 1) recorded, its answer lost (201); the phone keeps it, then loses its network: ['- status "Сервер не відповідає":', '- heading "Повернути постачальнику" [level=1]', '- heading "Повернення постачальнику ще не підтверджено" [level=3]']

- held: with no network, Ніна's phone keeps MAIN's first count (500) it never sent, made 22:58:42: «Підрахунок ще не підтверджено»

**What the server holds with the five kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|9
adjustments|0
supplier_returns|1
dispatched|1
orders|2
closes|0
suppliers|1
sales|0
```

- held: the server has the dispatch and the return to the supplier, not the delivery, the correction nor the count

**Going back, 2 (server runbook), the block whole** — held (exit 0, 10.1 s)

```sh
docker compose --profile ops run --rm ops       # a backup first
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0040_warehouse_stocktake   # if this refuses, stop here
git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka checkout 7d6835db
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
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

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
7d6835db
0040_warehouse_stocktake.py
0040_warehouse_stocktake
```

- held: its first line took a backup; the old code runs (`7d6835db`) on schema `0040_warehouse_stocktake`

**What the server holds on the old code** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|9
adjustments|0
supplier_returns|1
dispatched|1
orders|2
closes|0
suppliers|1
sales|0
```

- held: nothing lost by the downgrade

Оксана's page left open, back on the network: ['POST /api/v1/inventory/receipts 201']; it says ['- heading "Прийшов товар" [level=1]', '- status:', '- heading "Приймання записано один раз" [level=3]']; keeps []

Дарина's page left open, back on the network: ['POST /api/v1/orders/91fe5e8a-33ef-41d1-8e93-e15649fe51b8/dispatch 200']; it says ['- heading "Марсель чорний чорний · 50" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

Лариса's page left open, back on the network: ['POST /api/v1/inventory/adjustments 201']; it says ['- heading "Лоран бежевий бежевий" [level=1]', '- status:', '- heading "Коригування записано один раз" [level=3]', '- alert:']; keeps []

Олена's page back on the network sent nothing by itself; «Перевірити результат повернення» pressed, as its words ask.

Олена's page left open, back on the network: ['POST /api/v1/supplier-returns 201']; it says ['- heading "Постачальникам" [level=1]', '- status:', '- heading "Повернення постачальнику записано один раз" [level=3]']; keeps []

Ніна's page left open, back on the network: ['POST /api/v1/cash/closes 201']; it says ['- heading "Перший підрахунок записано" [level=1]', '- status: Підрахунок записано один раз.']; keeps []

Ніна's count went back on the network at 22:59:53, 71 s after «Так, закрити».

**What the server holds after the five came back** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|10
adjustments|1
supplier_returns|1
dispatched|1
orders|2
closes|1
suppliers|1
sales|0
```

**MAIN's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM cash_close c JOIN store s ON s.id = c.store_id WHERE s.code = 'MAIN';
SQL
```

```
1
```

On the old code: {'receipts': 10, 'adjustments': 1, 'supplier_returns': 1, 'dispatched': 1, 'orders': 2, 'closes': 1, 'suppliers': 1, 'sales': 0} (before the resends: {'receipts': 9, 'adjustments': 0, 'supplier_returns': 1, 'dispatched': 1, 'orders': 2, 'closes': 0, 'suppliers': 1, 'sales': 0}); MAIN's closes: 1.

- held: the pages left open resend all five to the old code: the delivery and the correction recorded; the dispatch and the return answered as recorded and not again (order B dispatched once, Лоран бежевий S 5 of 6)

Still kept: [].

- held: Оксана, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

- held: Дарина, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

- held: Лариса, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

- held: Олена, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

- held: Ніна, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

# Part 4. Forward again, `7d6835db` → `115c4055`

**Forward again: a new version, the block whole** — held (exit 0, 9.1 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka checkout 115c4055
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-web-1 Starting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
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
115c4055
0041_first_days_mark.py
0041_first_days_mark
```

- held: the update's first line took a backup (['birka-20261207T205957Z']); the API runs `115c4055` on `0041_first_days_mark`

**What the backup holds, read just after the update** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|10
adjustments|1
supplier_returns|1
dispatched|1
orders|2
closes|1
suppliers|1
sales|0
```

Оксана, Дарина, Ніна, Віра, Лариса, Олена, Богдана and Тетяна open the app: the new page.

# Part 5. Going back, 3: everything, from the backup the update took, with kept work

After the backup, through the API: a new model, Бернар сірий 46 and 48, three of each delivered; a new supplier «Фортуна»; order C of MAIN by «Нова пошта», Лоран шоколад L.

- DID NOT HOLD: kept on the phones, of what the backup holds: Дарина's «Відправлено» of order A recorded, its answer lost; Оксана's delivery of Марсель 50 never sent; Лариса's correction of Лоран шоколад M recorded, its answer lost; Олена's return of Лоран бежевий L to «Беларді» never sent; Тетяна's first count of SECOND (300) recorded, its answer lost. Of what was made after it: Віра's «Відправлено» of order C never sent; Ніна's delivery of Бернар 48 recorded, its answer lost; Богдана's return of Бернар 46 to «Фортуна» recorded, its answer lost: [('Дарина', ['pending']), ('Оксана', ['receipt-pending']), ('Лариса', ['adjustment-pending']), ('Олена', ['supplier-return-pending']), ('Тетяна', []), ('Віра', ['pending']), ('Ніна', ['receipt-pending']), ('Богдана', ['supplier-return-pending'])]

> **Finding:** kept on the phones, of what the backup holds: Дарина's «Відправлено» of order A recorded, its answer lost; Оксана's delivery of Марсель 50 never sent; Лариса's correction of Лоран шоколад M recorded, its answer lost; Олена's return of Лоран бежевий L to «Беларді» never sent; Тетяна's first count of SECOND (300) recorded, its answer lost. Of what was made after it: Віра's «Відправлено» of order C never sent; Ніна's delivery of Бернар 48 recorded, its answer lost; Богдана's return of Бернар 46 to «Фортуна» recorded, its answer lost: [('Дарина', ['pending']), ('Оксана', ['receipt-pending']), ('Лариса', ['adjustment-pending']), ('Олена', ['supplier-return-pending']), ('Тетяна', []), ('Віра', ['pending']), ('Ніна', ['receipt-pending']), ('Богдана', ['supplier-return-pending'])]


**What the server being left holds** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|13
adjustments|2
supplier_returns|2
dispatched|2
orders|3
closes|2
suppliers|2
sales|0
```

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-rest-1207/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
3 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds the backup the update took: birka-20261207T205957Z

- held: restoring for real's steps 1-2: opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back, 3, on the same server (server runbook), the block** — held (exit 0, 16.0 s)

```sh
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka checkout 7d6835db   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
docker compose rm -sf db && docker volume rm birka-kept-check_db_data   # birka_db_data on a server
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-web-1 Starting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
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
7d6835db
0040_warehouse_stocktake.py
0040_warehouse_stocktake
```

- held: the API runs `7d6835db` on schema `0040_warehouse_stocktake`

**What the server holds restored** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|10
adjustments|1
supplier_returns|1
dispatched|1
orders|2
closes|1
suppliers|1
sales|0
```

- held: the backup's: lost since it, {'receipts': 3, 'adjustments': 1, 'supplier_returns': 1, 'dispatched': 1, 'orders': 1, 'closes': 1, 'suppliers': 1, 'sales': 0}

**Order C, «Фортуна», Бернар: made after the backup** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM customer_order WHERE id = '41233c80-1de1-479c-984b-5450e9ff2c76'), (SELECT count(*) FROM supplier WHERE id = 'ac439c0b-f391-4a71-a144-dbc8072f6331'), (SELECT count(*) FROM product_variant WHERE id = 'fd29a997-2841-46a1-8fd2-da68b3f63709');
SQL
```

```
0|0|0
```

- held: what was made after the backup is gone: order C, «Фортуна», Бернар (0|0|0)

Дарина's page left open, back on the network: ['POST /api/v1/orders/ec90ffad-fb2d-49e5-8660-23a0e2d33281/dispatch 200']; it says ['- heading "Марсель чорний чорний · 48" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

Оксана's page left open, back on the network: ['POST /api/v1/inventory/receipts 201']; it says ['- heading "Прийшов товар" [level=1]', '- status:', '- heading "Приймання записано один раз" [level=3]']; keeps []

Лариса's page left open, back on the network: ['POST /api/v1/inventory/adjustments 201']; it says ['- heading "Лоран шоколад шоколад" [level=1]', '- status:', '- heading "Коригування записано один раз" [level=3]', '- alert:']; keeps []

Олена's page back on the network sent nothing by itself; «Перевірити результат повернення» pressed, as its words ask.

Олена's page left open, back on the network: ['POST /api/v1/supplier-returns 201']; it says ['- heading "Постачальникам" [level=1]', '- status:', '- heading "Повернення постачальнику записано один раз" [level=3]']; keeps []

Тетяна's page left open, back on the network: []; it says ['- heading "Перший підрахунок записано" [level=1]', '- status: Підрахунок записано один раз.']; keeps []

Віра's page left open, back on the network: ['POST /api/v1/orders/41233c80-1de1-479c-984b-5450e9ff2c76/dispatch 404']; it says ['- heading "Лоран шоколад шоколад · L" [level=1]', '- heading "Операцію «Відправлено» ще не підтверджено" [level=3]', '- alert: "Операцію «Відправлено» ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться."', '- alert:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps ['pending']

Ніна's page left open, back on the network: ['POST /api/v1/inventory/receipts 404']; it says ['- alert: Приймання не записано. Не вдалося виконати операцію. Спробуйте ще раз.', '- heading "Прийшов товар" [level=1]', '- alert:', '- heading "У поставці" [level=2]']; keeps []

Богдана's page back on the network sent nothing by itself; «Перевірити результат повернення» pressed, as its words ask.

Богдана's page left open, back on the network: ['POST /api/v1/supplier-returns 404']; it says ['- heading "Повернути постачальнику" [level=1]', '- heading "Повернення постачальнику ще не підтверджено" [level=3]', '- alert: "Повернення постачальнику ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться."', '- status: За «Бернар» на складі «Спільний склад» вільного товару немає.', '- heading "У поверненні" [level=2]']; keeps ['supplier-return-pending']

Тетяна's count went back on the network at about 23:03:09, 171 s or more after «Так, закрити».

**What the server holds after the phones came back** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|11
adjustments|2
supplier_returns|2
dispatched|2
orders|2
closes|1
suppliers|1
sales|0
```

**SECOND's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM cash_close c JOIN store s ON s.id = c.store_id WHERE s.code = 'SECOND';
SQL
```

```
0
```

Restored and resent: {'receipts': 11, 'adjustments': 2, 'supplier_returns': 2, 'dispatched': 2, 'orders': 2, 'closes': 1, 'suppliers': 1, 'sales': 0} (restored: {'receipts': 10, 'adjustments': 1, 'supplier_returns': 1, 'dispatched': 1, 'orders': 2, 'closes': 1, 'suppliers': 1, 'sales': 0}); SECOND's closes: 0; order A DISPATCHED.

- held: of what the backup holds: Дарина's «Відправлено» of order A recorded again, the restore having taken it; Оксана's delivery recorded; Лариса's correction recorded again; Олена's return recorded

Of what the backup holds, still kept: [].

Still kept after coming back: ['Богдана', 'Віра'].

Віра presses «Перевірити результат замовлення» three times: ['POST /api/v1/orders/41233c80-1de1-479c-984b-5450e9ff2c76/dispatch 404'] → «- heading "Лоран шоколад шоколад · L" [level=1] | - heading "Операцію «Відправлено» ще не підтверджено" [level=3] | - alert: "Операцію «Відправлено» ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться." | - alert: | - heading "У посилці" [level=3] | - heading "Доставка" [level=3]»; ['POST /api/v1/orders/41233c80-1de1-479c-984b-5450e9ff2c76/dispatch 404'] → «- heading "Лоран шоколад шоколад · L" [level=1] | - heading "Операцію «Відправлено» ще не підтверджено" [level=3] | - alert: "Операцію «Відправлено» ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - alert: | - heading "У посилці" [level=3] | - heading "Доставка" [level=3]»; ['POST /api/v1/orders/41233c80-1de1-479c-984b-5450e9ff2c76/dispatch 404'] → «- heading "Лоран шоколад шоколад · L" [level=1] | - heading "Операцію «Відправлено» ще не підтверджено" [level=3] | - alert: "Операцію «Відправлено» ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - alert: | - heading "У посилці" [level=3] | - heading "Доставка" [level=3]»

Віра, reopened from the bot: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/orders/41233c80-1de1-479c-984b-5450e9ff2c76/dispatch 404']; it says «- heading "Магазин на Ринку · Віра" [level=1] | - heading "Незавершена операція" [level=3] | - alert: Не вдалося виконати операцію. Спробуйте ще раз. | - heading "Замовлення магазину" [level=2]»; the menu is there; keeps ['pending']

Богдана presses «Перевірити результат повернення» three times: ['POST /api/v1/supplier-returns 404'] → «- heading "Повернути постачальнику" [level=1] | - heading "Повернення постачальнику ще не підтверджено" [level=3] | - alert: "Повернення постачальнику ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться." | - status: За «Бернар» на складі «Спільний склад» вільного товару немає. | - heading "У поверненні" [level=2]»; ['POST /api/v1/supplier-returns 404'] → «- heading "Повернути постачальнику" [level=1] | - heading "Повернення постачальнику ще не підтверджено" [level=3] | - alert: "Повернення постачальнику ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - status: За «Бернар» на складі «Спільний склад» вільного товару немає. | - heading "У поверненні" [level=2]»; ['POST /api/v1/supplier-returns 404'] → «- heading "Повернути постачальнику" [level=1] | - heading "Повернення постачальнику ще не підтверджено" [level=3] | - alert: "Повернення постачальнику ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - status: За «Бернар» на складі «Спільний склад» вільного товару немає. | - heading "У поверненні" [level=2]»

Богдана, reopened from the bot: ['POST /api/v1/auth/telegram 200']; it says «- heading "Магазин на Ринку · Богдана" [level=1] | - heading "Постачальникам" [level=2] | - heading "Незавершене повернення" [level=3] | - heading "Позичене й під реалізацію" [level=3]»; the menu is there; keeps ['supplier-return-pending']

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Part 6. Fixed forward; what is still kept, resent to main

**Fixed forward: a new version, the block whole** — held (exit 0, 9.5 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka checkout 115c4055
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-rest-1207/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-kept-check-web-1 Starting 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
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
115c4055
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `115c4055` on `0041_first_days_mark`

Віра, reopened on main: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/orders/41233c80-1de1-479c-984b-5450e9ff2c76/dispatch 404']; it says ['- heading "Замовлення" [level=1]', '- heading "Операцію «Відправлено» ще не підтверджено" [level=3]', '- alert: "Операцію «Відправлено» ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."']; keeps ['pending']

Віра presses «Перевірити результат замовлення»: [(['POST /api/v1/orders/41233c80-1de1-479c-984b-5450e9ff2c76/dispatch 404'], '- heading "Замовлення" [level=1] | - heading "Операцію «Відправлено» ще не підтверджено" [level=3] | - alert: "Операцію «Відправлено» ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."')]

Богдана, reopened on main: ['POST /api/v1/auth/telegram 200']; it says ['- heading "Постачальникам" [level=1]', '- heading "Повернення постачальнику ще не підтверджено" [level=3]']; keeps ['supplier-return-pending']

Богдана presses «Перевірити результат повернення»: [(['POST /api/v1/supplier-returns 404'], '- alert: Не вдалося виконати операцію. Спробуйте ще раз. | - heading "Постачальникам" [level=1]')]

Still kept on main: ['Віра'].

# Part 7. «Магазин у ТЦ» archived with goods of its own and an open order

Through the API: one Марсель 52 delivered into «Власний склад другого магазину» by Тетяна, a seller of SECOND; order D of SECOND by «Нова пошта», Марсель 48 from «Спільний склад», READY_TO_DISPATCH.

- held: the owner archives SECOND on «Магазини»: refused, its own warehouse and the open order named: ` Її бачите ви й менеджери мережі, не продавці. - alert: - paragraph: "Закрити в архів можна лише порожній магазин. Спершу продайте, перемістіть чи спишіть те, що лишилось, і завершіть замовлення:" - list "Що лишилось у магазині": - listitem: Власний склад «Власний склад другого магазину» · 1 шт. - listitem: Відкриті замовлення · 1 - button "Так, закрити в архів «Магазин у ТЦ»" - button "Скасувати"`

- held: Зоряна sells the last coat of «Власний склад другого магазину» (Марсель 52, 2 600): recorded, its answer lost (201); the phone keeps it, then loses its network

- held: with no network, Марко's phone keeps order D's cancel, never sent: ['- status "Сервер не відповідає":', '- heading "Марсель чорний чорний · 48" [level=1]', '- heading "Операцію «Скасувати замовлення» ще не підтверджено" [level=3]']

- held: archived again: refused for the open order alone, the warehouse empty since the sale the phone keeps: `чина - textbox "Причина": "Репетиція: магазин закрито" - paragraph: Її бачите ви й менеджери мережі, не продавці. - alert: - paragraph: "Закрити в архів можна лише порожній магазин. Спершу продайте, перемістіть чи спишіть те, що лишилось, і завершіть замовлення:" - list "Що лишилось у магазині": - listitem: Відкриті замовлення · 1 - button "Так, закрити в архів «Магазин у ТЦ»" - button "Скасувати"`

Марко's page left open, back on the network: ['POST /api/v1/orders/e0f7e9da-878e-4e68-ae63-bdc8c33e86de/cancel 200']; it says ['- heading "Марсель чорний чорний · 48" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

- held: Марко's phone back on the network: the cancel recorded, nothing kept

- held: with no network, Марко's phone keeps a delivery into «Власний склад другого магазину» (Марсель 50), never sent

**What the server holds before the archive** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|12
adjustments|2
supplier_returns|2
dispatched|3
orders|3
closes|1
suppliers|1
sales|1
```

- held: the order cancelled, the warehouse empty: the owner archives SECOND

Зоряна's page left open, back on the network: ['POST /api/v1/sales 403']; it says ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: "Магазин закрито, він в архіві: операції в ньому не проводяться."', '- alert:', '- alert:']; keeps ['sale-pending']

Марко's page left open, back on the network: ['POST /api/v1/inventory/receipts 403']; it says ['- heading "Прийшов товар" [level=1]', '- heading "Приймання ще не підтверджено" [level=3]', '- alert: "Магазин закрито, він в архіві: операції в ньому не проводяться."', '- alert:', '- heading "У поставці" [level=2]']; keeps ['receipt-pending']

**What the server holds after the archive** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|12
adjustments|2
supplier_returns|2
dispatched|3
orders|3
closes|1
suppliers|1
sales|1
```

- held: the store archived: both resends refused, nothing recorded; both phones keep theirs

Зоряна, reopened from the bot: ['POST /api/v1/auth/telegram 200']; it says ['- heading "Магазин закрито, в архіві з 07.12.2026" [level=1]', '- status: Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.']; the menu is not; keeps ['sale-pending']

- held: the owner opens SECOND again

- held: Зоряна, reopened in SECOND: settled once (['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales 201']); ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']

- held: Марко, reopened in SECOND: settled once (['POST /api/v1/auth/telegram 200', 'POST /api/v1/inventory/receipts 201']); ['- heading "Прийшов товар" [level=1]', '- status:', '- heading "Приймання записано один раз" [level=3]']

**What the server holds after both settled** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|13
adjustments|2
supplier_returns|2
dispatched|3
orders|3
closes|1
suppliers|1
sales|1
```

- held: Зоряна's sale answered as recorded, not again; Марко's delivery recorded once: «Власний склад другого магазину» holds Марсель 50 again, in a store that trades

The pages' console errors: {'oksana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'daryna': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'nina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()'], 'vira': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()'], 'larysa': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 422 ()', 'Failed to load resource: the server responded with a status of 422 ()', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 422 ()', 'Failed to load resource: the server responded with a status of 422 ()'], 'olena': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'bohdana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()'], 'owner': ['Failed to load resource: the server responded with a status of 422 ()', 'Failed to load resource: the server responded with a status of 422 ()'], 'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'zoriana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'marko': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()']}

**Removed, with this project's own images** — ran (exit 0, 1.1 s)

```sh
docker compose --profile ops down -v --remove-orphans --rmi local
```

```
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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Image birka-kept-check-web:latest Removing 
 Image birka-kept-check-backup-watch:latest Removing 
 Image birka-kept-check-ops:latest Removing 
 Image birka-kept-check-api:latest Removing 
 Image birka-kept-check-web:latest Removed 
 Image birka-kept-check-ops:latest Removed 
 Network birka-kept-check_edge Removed 
 Image birka-kept-check-api:latest Removed 
 Image birka-kept-check-backup-watch:latest Removed
```

## Findings

- kept on the phones, of what the backup holds: Дарина's «Відправлено» of order A recorded, its answer lost; Оксана's delivery of Марсель 50 never sent; Лариса's correction of Лоран шоколад M recorded, its answer lost; Олена's return of Лоран бежевий L to «Беларді» never sent; Тетяна's first count of SECOND (300) recorded, its answer lost. Of what was made after it: Віра's «Відправлено» of order C never sent; Ніна's delivery of Бернар 48 recorded, its answer lost; Богдана's return of Бернар 46 to «Фортуна» recorded, its answer lost: [('Дарина', ['pending']), ('Оксана', ['receipt-pending']), ('Лариса', ['adjustment-pending']), ('Олена', ['supplier-return-pending']), ('Тетяна', []), ('Віра', ['pending']), ('Ніна', ['receipt-pending']), ('Богдана', ['supplier-return-pending'])]
