> **First run, kept as it ran.** It stopped before the night, on the script: it read order E's status through the owner, and the owner may not read an order with a line from SECOND's own warehouse (403 `PRIVATE_WAREHOUSE`, as she may not take goods into it). The order had been made and sent. The rerun reads its status from the database. Nothing in the app was at fault.

# Rehearsal: two more leftovers kept across going back whole — an order's return from two warehouses, and an invoice with a part paid at once on a supplier made since

One server at main, `8ed6994`; started 2026-12-12 18:44:47 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `8ed6994`, and used; order E of SECOND from two warehouses, sent; «Зоря»; a night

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

**Install step 3, the images, at `8ed6994`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `8ed6994`** — held (exit 0, 10.3 s)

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
8ed6994
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `8ed6994`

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
2026-12-12 16:45:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=b123eb1b-0a93-416d-9592-6297a7ce20bc role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-33bec34a775f Creating 
 Container birka-kept-check-api-run-33bec34a775f Created 
2026-12-12 16:45:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=cdf07632-6480-4c8d-8783-b7bcd5bbfe93 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-4b1d3de8ce5c Creating 
 Container birka-kept-check-api-run-4b1d3de8ce5c Created 
2026-12-12 16:45:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=29240e34-be75-4c08-8613-8d11bcbeff7f role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-4ffdfd3b8b11 Creating 
 Container birka-kept-check-api-run-4ffdfd3b8b11 Created 
2026-12-12 16:45:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=11b8a718-a15b-492e-876c-c73d048534ca role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-39cc2c7bb259 Creating 
 Container birka-kept-check-api-run-39cc2c7bb259 Created 
2026-12-12 16:45:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=9828e157-42a1-4fd9-bfa9-c87e6fedee2a role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-0f23f07376dd Creating 
 Container birka-kept-check-api-run-0f23f07376dd Created 
2026-12-12 16:45:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=06a45f1c-fda0-4e12-a9bb-c9d2df0f8251 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-68a257e97697 Creating 
 Container birka-kept-check-api-run-68a257e97697 Created 
2026-12-12 16:45:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=98dedeb8-6dba-46cc-933c-0ad184a1bb2d role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-d47422802864 Creating 
 Container birka-kept-check-api-run-d47422802864 Created 
2026-12-12 16:45:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=0a6f1d02-92ea-4e80-9473-63dd08453824 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
0ac94fd6-5654-4927-bedf-4ed835e00c67
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-be85d99d2007 Creating 
 Container birka-kept-check-api-run-be85d99d2007 Created 
2026-12-12 16:45:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=259a06df-68e1-4fd8-8395-d2b7dcaba9e0 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 50 into «Власний склад другого магазину», makes order E of SECOND, a Марсель 48 from «Спільний склад» and a Марсель 50 from «Власний склад другого магазину», and sends it; the owner adds «Зоря» to MAIN.

**The night (cron's command, by hand)** — held (exit 0, 2.6 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-1f565898f010 Creating 
 Container birka-kept-check-ops-run-1f565898f010 Created 
{"started_at": "2026-12-12T16:45:12.778989+00:00", "ok": true, "problems": [], "archive": "birka-20261212T164512Z.dump.age", "bytes": 375945, "rows": 217, "drill": {"ok": true, "restore_seconds": 0.231, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T16:45:13.364942+00:00"}
{
  "started_at": "2026-12-12T16:45:12.778989+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T164512Z.dump.age",
  "bytes": 375945,
  "rows": 217,
  "drill": {
    "ok": true,
    "restore_seconds": 0.231,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T16:45:13.364942+00:00"
}
```

**What the night holds** — held (exit 0, 0.1 s)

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
adjustments|0
supplier_returns|0
dispatched|1
orders|1
closes|0
suppliers|1
sales|0
```

**Марсель 48 in «Спільний склад» at night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '1caff7cd-0add-41eb-8261-78aa27a74de3' AND size_id = '2434cd39-3c68-4329-9517-5aad923ac12d';
SQL
```

```
3
```

**Марсель 50 in «Власний склад другого магазину» at night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '0ac94fd6-5654-4927-bedf-4ed835e00c67' AND size_id = 'a272e132-c2f6-4ba2-ab2f-88cf1abad6e2';
SQL
```

```
1
```

> **Finding:** the rehearsal stopped: RuntimeError('GET /api/v1/orders/afb212d1-4e99-4f76-89a3-c887f8a4c610?store_id=81a8aa04-b0fb-4e45-8025-ee3caf62424b: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"sale:view","store_id":"81a8aa04-b0fb-4e45-8025-ee3caf62424b","reason":"PRIVATE_WAREHOUSE"}}')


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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('GET /api/v1/orders/afb212d1-4e99-4f76-89a3-c887f8a4c610?store_id=81a8aa04-b0fb-4e45-8025-ee3caf62424b: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"sale:view","store_id":"81a8aa04-b0fb-4e45-8025-ee3caf62424b","reason":"PRIVATE_WAREHOUSE"}}')
