# Rehearsal: a night older than the newest, restored from years of data

The shop on `7d6835db` (`0040_warehouse_stocktake`), restored onto main at `ab4d783` (`0041_first_days_mark`); started 2026-12-19 12:54:07 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643, every other network internal; test secrets, the tests' fake bot token. Years: 1825 days of two stores, 150 sales a day each (this rehearsal's choice).

# Part 1. The shop on `7d6835db`; one day of both stores through the API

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

**Install step 3, the images, at `7d6835db`** — held (exit 0, 2.8 s)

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

**Install step 4 and 8's directory, at `7d6835db`** — held (exit 0, 10.7 s)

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
7d6835d
0040_warehouse_stocktake.py
0040_warehouse_stocktake
```

- held: `7d6835db` runs on `0040_warehouse_stocktake`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.5 s)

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
2026-12-19 10:54:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=7c41dc1d-aa7b-443c-8cf2-8e6e0fdfd6a1 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-35784497c9cd Creating 
 Container birka-kept-check-api-run-35784497c9cd Created 
2026-12-19 10:54:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=109fa632-ac09-4dee-b07c-f20a354a29d4 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-a841ad23cea9 Creating 
 Container birka-kept-check-api-run-a841ad23cea9 Created 
2026-12-19 10:54:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=2b107b2f-c591-4747-a2c3-fc37eda4ebf1 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-0268e9fe10a7 Creating 
 Container birka-kept-check-api-run-0268e9fe10a7 Created 
2026-12-19 10:54:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=4fbd2872-077a-4348-bc33-7d4fd5fef226 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-1f74cc9e4d20 Creating 
 Container birka-kept-check-api-run-1f74cc9e4d20 Created 
2026-12-19 10:54:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=cdb5d6a0-ed21-412f-8c64-6d5b88171d9b role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-a6111a5eb7f2 Creating 
 Container birka-kept-check-api-run-a6111a5eb7f2 Created 
2026-12-19 10:54:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=e13ef3cf-8892-45f6-9d13-2c5ac1a6a39a role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-a88a9f6efca0 Creating 
 Container birka-kept-check-api-run-a88a9f6efca0 Created 
2026-12-19 10:54:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=d708d2d2-b881-47a0-ba9c-fe103b82a44c role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-eafa5afb5acd Creating 
 Container birka-kept-check-api-run-eafa5afb5acd Created 
2026-12-19 10:54:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=8f03e9da-70bb-4edd-8dfd-a7c598ac711a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
102b1d43-59d2-4506-a88b-52c9d842e8eb
```

**The day starts (the database's clock)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT clock_timestamp();
SQL
```

```
2026-12-19 10:54:33.80656+00
```

The day through the API: {'sales': 300, 'credit': 20, 'returns': 10, 'payments': 20}; deliveries per key [30, 30, 30, 33, 33, 33, 33, 34, 34]

**The day ends** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT clock_timestamp();
SQL
```

```
2026-12-19 10:54:48.952319+00
```

The day took 15 s through the API.

# Part 2. The day copied for each of the 1824 days before it (staging)

**Tables with `created_at`** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT c.table_name FROM information_schema.columns c JOIN information_schema.tables t
  ON t.table_schema = c.table_schema AND t.table_name = c.table_name AND t.table_type = 'BASE TABLE'
WHERE c.table_schema = 'public' AND c.column_name = 'created_at';
SQL
```

```
inventory_snapshot_allocation
goods_receipt
stock_adjustment
backup_run
backup_alert
damaged_unit
shelf_shortage
customer_credit
credit_entry
store_state_change
supplier
supplier_return
supplier_return_cancel
supplier_invoice
supplier_invoice_entry
supplier_invoice_entry_cancel
supplier_invoice_cancel
customer_order_shipping_change
opening_list_hold
catalog_correction
server_incident
cash_close
cash_close_reason
cash_movement
payment_correction
cash_message
inventory_snapshot_part
stocktake
stocktake_count
stocktake_message
```

**The day's rows, table by table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'alias_evidence', count(*) FROM alias_evidence WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'app_user', count(*) FROM app_user WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'attribute_term', count(*) FROM attribute_term WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'audit_log', count(*) FROM audit_log WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'backup_alert', count(*) FROM backup_alert WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'backup_run', count(*) FROM backup_run WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'business_category', count(*) FROM business_category WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'canonical_concept', count(*) FROM canonical_concept WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'cash_close', count(*) FROM cash_close WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'cash_close_reason', count(*) FROM cash_close_reason WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'cash_message', count(*) FROM cash_message WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'cash_movement', count(*) FROM cash_movement WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'catalog_correction', count(*) FROM catalog_correction WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'catalog_match_decision', count(*) FROM catalog_match_decision WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'credit_entry', count(*) FROM credit_entry WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'customer_credit', count(*) FROM customer_credit WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'customer_order', count(*) FROM customer_order WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'customer_order_shipping_change', count(*) FROM customer_order_shipping_change WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'damaged_unit', count(*) FROM damaged_unit WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'garment_type', count(*) FROM garment_type WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'goods_receipt', count(*) FROM goods_receipt WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'idempotency_record', count(*) FROM idempotency_record WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'inventory_snapshot', count(*) FROM inventory_snapshot WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'inventory_snapshot_allocation', count(*) FROM inventory_snapshot_allocation WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'inventory_snapshot_part', count(*) FROM inventory_snapshot_part WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'inventory_snapshot_row', count(*) FROM inventory_snapshot_row WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'membership', count(*) FROM membership WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'opening_list_hold', count(*) FROM opening_list_hold WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'order_command', count(*) FROM order_command WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'organization', count(*) FROM organization WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'parse_result', count(*) FROM parse_result WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'payment_correction', count(*) FROM payment_correction WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'product_alias', count(*) FROM product_alias WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'product_family', count(*) FROM product_family WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'product_variant', count(*) FROM product_variant WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'raw_input', count(*) FROM raw_input WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'raw_input_processing', count(*) FROM raw_input_processing WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'refund', count(*) FROM refund WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'role', count(*) FROM role WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'sale', count(*) FROM sale WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'server_incident', count(*) FROM server_incident WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'shelf_shortage', count(*) FROM shelf_shortage WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'size', count(*) FROM size WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'size_alias', count(*) FROM size_alias WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'size_system', count(*) FROM size_system WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'source_identity', count(*) FROM source_identity WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'stock_adjustment', count(*) FROM stock_adjustment WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'stock_location', count(*) FROM stock_location WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'stock_lot', count(*) FROM stock_lot WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'stock_movement', count(*) FROM stock_movement WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'stock_reservation', count(*) FROM stock_reservation WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'stocktake', count(*) FROM stocktake WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'stocktake_count', count(*) FROM stocktake_count WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'stocktake_message', count(*) FROM stocktake_message WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'store', count(*) FROM store WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'store_location_access', count(*) FROM store_location_access WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'store_state_change', count(*) FROM store_state_change WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'supplier', count(*) FROM supplier WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'supplier_invoice', count(*) FROM supplier_invoice WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'supplier_invoice_cancel', count(*) FROM supplier_invoice_cancel WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'supplier_invoice_entry', count(*) FROM supplier_invoice_entry WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'supplier_invoice_entry_cancel', count(*) FROM supplier_invoice_entry_cancel WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'supplier_return', count(*) FROM supplier_return WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'supplier_return_cancel', count(*) FROM supplier_return_cancel WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'transfer', count(*) FROM transfer WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00'
UNION ALL SELECT 'variant_price', count(*) FROM variant_price WHERE created_at BETWEEN '2026-12-19 10:54:33.80656+00' AND '2026-12-19 10:54:48.952319+00';
SQL
```

```
raw_input_processing|0
refund|10
role|0
sale|300
server_incident|0
shelf_shortage|0
size|0
size_alias|0
size_system|0
source_identity|0
stock_adjustment|0
stock_location|0
stock_lot|9
stock_movement|319
stock_reservation|0
stocktake|0
stocktake_count|0
stocktake_message|0
store|0
store_location_access|0
store_state_change|0
supplier|0
supplier_invoice|0
supplier_invoice_cancel|0
supplier_invoice_entry|0
supplier_invoice_entry_cancel|0
supplier_return|0
supplier_return_cancel|0
transfer|0
variant_price|0
```

**Foreign keys to an id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT c.conrelid::regclass::text, c.confrelid::regclass::text, a.attname FROM pg_constraint c
CROSS JOIN LATERAL unnest(c.conkey, c.confkey) AS k(child, parent)
JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.child
JOIN pg_attribute pa ON pa.attrelid = c.confrelid AND pa.attnum = k.parent
WHERE c.contype = 'f' AND c.connamespace = 'public'::regnamespace AND pa.attname = 'id';
SQL
```

```
supplier_invoice_entry|supplier_invoice|invoice_id
supplier_invoice_entry|store|paid_at_store_id
supplier_invoice_entry|supplier_return|supplier_return_id
supplier_invoice|store|store_id
supplier_invoice|supplier|supplier_id
supplier_invoice|stock_lot|stock_lot_id
supplier|organization|organization_id
supplier_return_cancel|app_user|created_by_user_id
supplier_return_cancel|supplier_return|supplier_return_id
supplier_return|app_user|created_by_user_id
supplier_return|damaged_unit|damaged_unit_id
supplier_return_line|product_variant|product_variant_id
supplier_return_line|size|size_id
supplier_return_line|supplier_return|supplier_return_id
supplier_return|stock_location|location_id
supplier_return|store|store_id
supplier_return|supplier|supplier_id
supplier_return|stock_lot|stock_lot_id
transfer|app_user|created_by_user_id
transfer_item|product_variant|product_variant_id
transfer_item|size|size_id
transfer_item|transfer|transfer_id
transfer|stock_location|from_location_id
transfer|store|initiating_store_id
transfer|stock_location|to_location_id
transfer|organization|organization_id
variant_price|organization|organization_id
variant_price|product_variant|product_variant_id
variant_price|store|store_id
variant_price|app_user|updated_by_user_id
```

**Every table's columns** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT table_name, column_name, data_type, is_generated, coalesce(column_default, ''), is_identity
FROM information_schema.columns WHERE table_schema = 'public' ORDER BY table_name, ordinal_position;
SQL
```

```
supplier_return_line|display_name|text|NEVER||NO
supplier_return_line|size_label|character varying|NEVER||NO
transfer|organization_id|uuid|NEVER||NO
transfer|initiating_store_id|uuid|NEVER||NO
transfer|created_by_user_id|uuid|NEVER||NO
transfer|command_id|uuid|NEVER||NO
transfer|status|USER-DEFINED|NEVER||NO
transfer|sent_at|timestamp with time zone|NEVER||NO
transfer|received_at|timestamp with time zone|NEVER||NO
transfer|correlation_id|character varying|NEVER||NO
transfer|id|uuid|NEVER||NO
transfer|created_at|timestamp with time zone|NEVER|now()|NO
transfer|from_location_id|uuid|NEVER||NO
transfer|to_location_id|uuid|NEVER||NO
transfer|command_fingerprint|character varying|NEVER||NO
transfer|response_snapshot|jsonb|NEVER||NO
transfer_item|transfer_id|uuid|NEVER||NO
transfer_item|product_variant_id|uuid|NEVER||NO
transfer_item|size_id|uuid|NEVER||NO
transfer_item|quantity|integer|NEVER||NO
transfer_item|id|uuid|NEVER||NO
variant_price|organization_id|uuid|NEVER||NO
variant_price|store_id|uuid|NEVER||NO
variant_price|product_variant_id|uuid|NEVER||NO
variant_price|suggested_price|numeric|NEVER||NO
variant_price|currency_code|character varying|NEVER||NO
variant_price|updated_by_user_id|uuid|NEVER||NO
variant_price|id|uuid|NEVER||NO
variant_price|created_at|timestamp with time zone|NEVER|now()|NO
variant_price|updated_at|timestamp with time zone|NEVER|now()|NO
```

The day's tables copied: audit_log, credit_entry, customer_credit, goods_receipt, refund, sale, stock_lot, stock_movement, refund_item, sale_item. The SQL's first lines: `grow-head.sql`.

**The years copied in** — held (exit 0, 39.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' < ~/.cache/birka-runtime/rehearsal-older-night-big-dump-1219/grow.sql
```

```
INSERT 0 550
INSERT 0 16500
DROP TABLE
days|1824|2026-12-19 10:55:25.941057+00
SET
ANALYZE
```

**The database grown** — held (exit 0, 0.7 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'database', pg_database_size(current_database())
UNION ALL SELECT 'sale', count(*) FROM sale UNION ALL SELECT 'sale_item', count(*) FROM sale_item
UNION ALL SELECT 'stock_movement', count(*) FROM stock_movement
UNION ALL SELECT 'refund', count(*) FROM refund UNION ALL SELECT 'customer_credit', count(*) FROM customer_credit
UNION ALL SELECT 'credit_entry', count(*) FROM credit_entry
UNION ALL SELECT 'first sale', extract(epoch FROM now() - min(created_at))::bigint / 86400 FROM sale;
SQL
```

```
database|1807070899
customer_credit|36500
refund|18250
credit_entry|73000
stock_movement|582184
sale_item|547500
sale|547500
first sale|1824
```

- held: 547500 sales over 1824 days; 1.68 GiB; copied in 0.7 min: {'database': 1807070899, 'customer_credit': 36500, 'refund': 18250, 'credit_entry': 73000, 'stock_movement': 582184, 'sale_item': 547500, 'sale': 547500, 'first sale': 1824}

**The watcher started again: its hourly erasure of customers past their term runs at once** — held (exit 0, 1.0 s)

```sh
docker compose restart backup-watch
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started
```

**The watcher's erasure** — ran (exit 0, 0.3 s)

```sh
docker compose logs backup-watch | grep -E 'customers_erased|error' | tail -4
```

```
backup-watch-1  | {"logger": "__main__", "error": "ClientConnectorError: Cannot connect to host api:8000 ssl:default [Connect call failed ('172.18.0.3', 8000)]", "event": "backup_watch.api_unanswered", "level": "warning", "timestamp": "2026-12-19T10:54:22.567126Z"}
backup-watch-1  | {"logger": "app.modules.credit.erasure", "erased": 29200, "event": "credit.customers_erased", "level": "info", "timestamp": "2026-12-19T10:55:38.202233Z"}
backup-watch-1  | {"logger": "__main__", "erased": 29200, "event": "backup_watch.customers_erased", "level": "info", "timestamp": "2026-12-19T10:55:38.202419Z"}
```

# Part 3. Two nights on the grown database; between them a sale and Ліна given a role; after the second, another sale

**The first night (cron's command)** — held (exit 0, 28.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
  },
  "pruned": [],
  "finished_at": "2026-12-19T10:57:28.505204+00:00"
}
```

**The owner's computer collects `birka-20261219T105702Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-older-night-big-dump-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-older-night-big-dump-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

`birka-20261219T105702Z`: 28 s whole; the archive 177343941 bytes; the drill's restore 14.711 s, ok: True

**Ліна given a role in MAIN** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-82a5e39c7a41 Creating 
 Container birka-kept-check-api-run-82a5e39c7a41 Created 
2026-12-19 10:57:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=e9cb4585-1f79-4316-9811-ab5b94bd980a role=SELLER
granted: 700000405 is SELLER in MAIN
```

**The second night** — held (exit 0, 28.7 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
  },
  "pruned": [],
  "finished_at": "2026-12-19T10:57:58.983303+00:00"
}
```

**The owner's computer collects `birka-20261219T105732Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-older-night-big-dump-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-older-night-big-dump-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

`birka-20261219T105732Z`: 29 s whole; the archive 177345491 bytes; the drill's restore 15.887 s, ok: True

**Killed for memory, restarted?** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Name}} {{.State.OOMKilled}} {{.RestartCount}}' $(docker compose ps -aq)
```

```
/birka-kept-check-api-1 false 0
/birka-kept-check-backup-watch-1 false 0
/birka-kept-check-caddy-1 false 0
/birka-kept-check-db-1 false 0
/birka-kept-check-web-1 false 0
```

- held: both nights held on 1.68 GiB: 0.5 and 0.5 min whole, the drill's restore 14.711 and 15.887 s; no container killed for memory

**On the disk** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db du -sh /var/lib/postgresql/data; du -sh backups
```

```
2.7G	/var/lib/postgresql/data
338M	backups
```

# Part 4 (O1). On the owner's computer the newest copy is damaged (staging); restoring for real's steps 1 and 2

Staging: 4 KiB in the middle of `birka-20261219T105732Z.dump.age` zeroed on the owner's computer.

Step 2 on `birka-20261219T105732Z`: `age` exits 1: `age: error: failed to decrypt and authenticate payload chunk
age: report unexpected or unhelpful errors at https://filippo.io/age/report`

- held: step 1 picks `birka-20261219T105732Z` (its drill held on the server); step 2 cannot open its damaged copy

The runbook says nothing of it. The night before, `birka-20261219T105702Z`, its drill ok, opened instead.

- held: restoring for real's steps 1-2: `birka-20261219T105702Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Step 8's query, `<the night restored>` = 2026-12-19 10:57:02+00** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-19 10:57:02+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-19 10:57:30.472637+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000405}
```

**The same with the newest night's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-19 10:57:32+00'
ORDER BY a.created_at;
SQL
```

```

```

**Step 7's first query, the same night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-19 10:57:02+00'
ORDER BY created_at;
SQL
```

```

```

- held: on the old database, step 8's query with the night restored names Ліна's role, given between the two nights; with the newest night's time it would not; step 7 lists no erasure on request

# Part 5. The server lost; a new one at main restored from `birka-20261219T105702Z` by steps 3-6 as printed

**The old server is lost, its volumes too** — held (exit 0, 1.1 s)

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

**Step 3, the copy, from the owner's computer** — held (exit 0, 0.1 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-older-night-big-dump-1219/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

**Step 3: build, and the database alone** — held (exit 0, 7.4 s)

```sh
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-older-night-big-dump-1219/new-server/srv/birka rev-parse --short HEAD)
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
```

```
 Container birka-kept-check-db-1 Creating 
 Container birka-kept-check-db-1 Created 
 Container birka-kept-check-db-1 Starting 
 Container birka-kept-check-db-1 Started 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy
```

**Step 4: the restore of `birka-20261219T105702Z`** — held (exit 0, 23.1 s)

```sh
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
```

```

```

**Step 5: `0040_warehouse_stocktake` brought up to `0041_first_days_mark` on years of data, and the app's role** — held (exit 0, 1.9 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
Container birka-kept-check-ops-run-e0797c2c1253 Creating 
 Container birka-kept-check-ops-run-e0797c2c1253 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade 0040_warehouse_stocktake -> 0041_first_days_mark, «З паперу»: the first days' paper, a mark of its own. Owner decisions, 2026-10-15 and 2026-10-16.
 Container birka-kept-check-ops-run-f5a0b481e3d1 Creating 
 Container birka-kept-check-ops-run-f5a0b481e3d1 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Step 6: step 8's people first, Ліна's role made again** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Network birka-kept-check_edge Creating 
 Network birka-kept-check_edge Created 
 Container birka-kept-check-api-run-ef7fd65935ee Creating 
 Container birka-kept-check-api-run-ef7fd65935ee Created 
2026-12-19 10:58:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=ed8db40e-50f9-4913-942e-28f93d4992f2 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**Step 6: started** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Network birka-kept-check_outside Creating 
 Container birka-kept-check-backup-watch-1 Creating 
 Volume birka-kept-check_caddy_data Creating 
 Container birka-kept-check-api-1 Creating 
 Volume birka-kept-check_caddy_config Creating 
 Volume birka-kept-check_caddy_config Created 
 Volume birka-kept-check_web_dist Created 
 Volume birka-kept-check_caddy_data Created 
 Network birka-kept-check_default Created 
 Container birka-kept-check-web-1 Creating 
 Network birka-kept-check_outside Created 
 Container birka-kept-check-backup-watch-1 Created 
 Container birka-kept-check-api-1 Created 
 Container birka-kept-check-web-1 Created 
 Container birka-kept-check-caddy-1 Creating 
 Container birka-kept-check-caddy-1 Created 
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
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started 
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

**What the restored server holds** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'between', count(*) FROM sale WHERE id = '93292890-048c-4b85-be06-143ec5dd4cfd'
UNION ALL SELECT 'after', count(*) FROM sale WHERE id = '0a4e6679-5b5a-4c56-8595-237500e349d6'
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
between|0
after|0
sales|547500
```

**Who works where** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN
700000437  Зоряна  [Репетиція]
    SELLER   SECOND
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000405  Ліна  [Репетиція]
    SELLER   MAIN
700000434  Марко  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000407  Ніна  [Репетиція]
    SELLER   MAIN
700000402  Оксана  [Репетиція]
    SELLER   MAIN
700000435  Олена  [Репетиція]
    MANAGER  MAIN
700000433  Тетяна  [Репетиція]
    SELLER   SECOND
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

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

- held: `birka-20261219T105702Z` restored onto the new server: its 547500 sales, neither the sale made after it nor the one after the newest night; Ліна made again; the owner reads the stock (200). Step 4 0.4 min, step 5 (`0040_warehouse_stocktake -> 0041_first_days_mark`) 2 s, step 6 3 s

A reading: the owner's sales report for a year, both stores: 200 in 0.6 s.

**Step 6: «on the server (`rm ~/birka.dump`)»** — held (exit 0, 0.0 s)

```sh
rm ~/birka.dump
```

```

```

## Figures

| | |
|---|---|
| days, sales | 1825, 547500 |
| the database | 1.68 GiB |
| the archive | 169 MiB |
| a night, whole | 0.5 and 0.5 min |
| the drill's restore | 14.711 and 15.887 s |
| step 4 | 0.4 min |
| step 5, `0041` with the app's role | 2 s |


The first night's manifest: `{"alembic_revision": "0040_warehouse_stocktake", "archive": "birka-20261219T105702Z.dump", "archive_bytes": 177343941, "archive_sha256": "af59c84c5f1c82617a962847b73e1bb1e92b7f34f928591dcb7433aafa7e3729", "encrypted_archive": "birka-20261219T105702Z.dump.age", "encrypted_bytes": 177387437, "encrypted_sha256": "9a0012907f2171b41e449d33ccafa1fe9fa0f5bfd328c482f76c3831f7550dd1", "locale": {"collate": "C", "ctype": "C.UTF-8", "encoding": "UTF8", "locale": "uk-UA", "provider": "i"}, "lower_probe": "\u043e\u043b\u044f", "manifest_version": 1, "pg_dump_major": 17, "recipients": ["age14s9ptwys3vvgq76t`

**Removed** — ran (exit 0, 2.9 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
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
 Network birka-kept-check_default Removing 
 Network birka-kept-check_outside Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
