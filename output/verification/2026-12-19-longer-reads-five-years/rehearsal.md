# Rehearsal: the owner's longer reads on five years — a year's report chosen on the screen, «Інвентаризація», a customer's debts and their history

Main, `6976f6b`; started 2026-12-19 16:22:31 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. Years: 1825 days of two stores, 150 sales a day each, and the evening's work, as the same day's five years with more tables (this rehearsal's choice). The phone: a headless Chromium page, a Pixel 7's screen in Kyiv's time.

# Part 1. Installed at main, `6976f6b`; one day through the API, copied for the 1824 days before it (staging)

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

**Install step 3, the images, at `6976f6b`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `6976f6b`** — held (exit 0, 10.3 s)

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
2026-12-19 14:22:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=51e9547f-b705-4b53-abdd-a8c0fd132c1f role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-deedda718ecf Creating 
 Container birka-kept-check-api-run-deedda718ecf Created 
2026-12-19 14:22:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=676bfa14-35ef-40d1-86a9-cf5769b447ed role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-a61170f4e936 Creating 
 Container birka-kept-check-api-run-a61170f4e936 Created 
2026-12-19 14:22:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=5d7b7d45-0372-4b3d-8dc1-1e0ac683cf43 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-9afbf5beb377 Creating 
 Container birka-kept-check-api-run-9afbf5beb377 Created 
2026-12-19 14:22:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=57f71b2f-b994-4972-9ab8-1788dfb6d5b4 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-8cdf80b1306e Creating 
 Container birka-kept-check-api-run-8cdf80b1306e Created 
2026-12-19 14:22:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=af02b7c9-f5c6-43b8-b849-84a436ef20a3 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-ab0964eceaa4 Creating 
 Container birka-kept-check-api-run-ab0964eceaa4 Created 
2026-12-19 14:22:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=480eb3c9-4fe0-4b3f-b2bb-daad8d81fe48 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-ddf4819d7a79 Creating 
 Container birka-kept-check-api-run-ddf4819d7a79 Created 
2026-12-19 14:22:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=20b273fc-eb91-4137-8c50-0c0d211381d9 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-ffba1d63a04a Creating 
 Container birka-kept-check-api-run-ffba1d63a04a Created 
2026-12-19 14:22:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=2c2500e3-1703-405b-9d48-e8e9ef0ba7a3 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
24f6e3f6-ef9b-4a9d-9a21-9b209db6b6d0
```

**Staging: the first counts moved to the day before** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day' WHERE is_opening;
SET session_replication_role = origin;
SELECT number || ' ' || business_day || ' ' || counted FROM cash_close ORDER BY store_id;
SQL
```

```
SET
UPDATE 2
SET
1 2026-12-18 1000.00
1 2026-12-18 1000.00
```

**The day starts (the database's clock)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT clock_timestamp();
SQL
```

```
2026-12-19 14:22:54.898937+00
```

The day through the API: {'sales': 300, 'credit': 20, 'returns': 10, 'payments': 20}; deliveries per key [30, 30, 30, 33, 33, 33, 33, 34, 34]

**The drawer's money of the day (a reading)** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
WITH p AS (SELECT 'eeae09d8-0862-41e6-9ffb-7eb078a4b2df'::uuid AS st, coalesce(max(number), 0) + 1 AS n FROM cash_close
           WHERE store_id = 'eeae09d8-0862-41e6-9ffb-7eb078a4b2df')
SELECT coalesce((SELECT sum(s.total) FROM sale s, p WHERE s.store_id = p.st AND s.drawer_period = p.n
                 AND s.status = 'COMPLETED' AND s.payment_method = 'CASH'
                 AND NOT EXISTS (SELECT 1 FROM customer_credit c WHERE c.sale_id = s.id)), 0)
     + coalesce((SELECT sum(e.amount) FROM credit_entry e JOIN customer_credit c ON c.id = e.credit_id, p
                 WHERE e.kind = 'PAYMENT' AND e.drawer_period = p.n AND e.payment_method = 'CASH'
                 AND coalesce(e.taken_at_store_id, c.store_id) = p.st), 0)
     - coalesce((SELECT sum(coalesce(x.cash_back, r.total_amount)) FROM refund r
                 LEFT JOIN credit_entry x ON x.refund_id = r.id, p
                 WHERE r.taken_at_store_id = p.st AND r.drawer_period = p.n AND r.payment_method = 'CASH'), 0)
     + coalesce((SELECT sum(CASE WHEN m.direction = 'IN' THEN m.amount ELSE -m.amount END) FROM cash_movement m, p
                 WHERE m.store_id = p.st AND m.drawer_period = p.n AND m.for_close_id IS NULL), 0);
SQL
```

```
205350.00
```

**The drawer's money of the day (a reading)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
WITH p AS (SELECT '93303184-1b5e-4639-97ae-4d3ca8236411'::uuid AS st, coalesce(max(number), 0) + 1 AS n FROM cash_close
           WHERE store_id = '93303184-1b5e-4639-97ae-4d3ca8236411')
SELECT coalesce((SELECT sum(s.total) FROM sale s, p WHERE s.store_id = p.st AND s.drawer_period = p.n
                 AND s.status = 'COMPLETED' AND s.payment_method = 'CASH'
                 AND NOT EXISTS (SELECT 1 FROM customer_credit c WHERE c.sale_id = s.id)), 0)
     + coalesce((SELECT sum(e.amount) FROM credit_entry e JOIN customer_credit c ON c.id = e.credit_id, p
                 WHERE e.kind = 'PAYMENT' AND e.drawer_period = p.n AND e.payment_method = 'CASH'
                 AND coalesce(e.taken_at_store_id, c.store_id) = p.st), 0)
     - coalesce((SELECT sum(coalesce(x.cash_back, r.total_amount)) FROM refund r
                 LEFT JOIN credit_entry x ON x.refund_id = r.id, p
                 WHERE r.taken_at_store_id = p.st AND r.drawer_period = p.n AND r.payment_method = 'CASH'), 0)
     + coalesce((SELECT sum(CASE WHEN m.direction = 'IN' THEN m.amount ELSE -m.amount END) FROM cash_movement m, p
                 WHERE m.store_id = p.st AND m.drawer_period = p.n AND m.for_close_id IS NULL), 0);
SQL
```

```
227450.00
```

The evening through the API: {'orders': 2, 'invoices': 2, 'stocktakes': 1, 'expenses': 2, 'taken': 2, 'closes': 2}

**The day ends** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT clock_timestamp();
SQL
```

```
2026-12-19 14:23:16.854705+00
```

**Staging: the first counts moved before the five years** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1824, closed_at = closed_at - make_interval(days => 1824) WHERE is_opening;
SET session_replication_role = origin;
SELECT count(*) FROM cash_close WHERE is_opening;
SQL
```

```
SET
UPDATE 2
SET
2
```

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
SELECT 'alias_evidence', count(*) FROM alias_evidence WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'app_user', count(*) FROM app_user WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'attribute_term', count(*) FROM attribute_term WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'audit_log', count(*) FROM audit_log WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'backup_alert', count(*) FROM backup_alert WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'backup_run', count(*) FROM backup_run WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'business_category', count(*) FROM business_category WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'canonical_concept', count(*) FROM canonical_concept WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'cash_close', count(*) FROM cash_close WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'cash_close_reason', count(*) FROM cash_close_reason WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'cash_message', count(*) FROM cash_message WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'cash_movement', count(*) FROM cash_movement WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'catalog_correction', count(*) FROM catalog_correction WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'catalog_match_decision', count(*) FROM catalog_match_decision WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'credit_entry', count(*) FROM credit_entry WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'customer_credit', count(*) FROM customer_credit WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'customer_order', count(*) FROM customer_order WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'customer_order_shipping_change', count(*) FROM customer_order_shipping_change WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'damaged_unit', count(*) FROM damaged_unit WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'garment_type', count(*) FROM garment_type WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'goods_receipt', count(*) FROM goods_receipt WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'idempotency_record', count(*) FROM idempotency_record WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'inventory_snapshot', count(*) FROM inventory_snapshot WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'inventory_snapshot_allocation', count(*) FROM inventory_snapshot_allocation WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'inventory_snapshot_part', count(*) FROM inventory_snapshot_part WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'inventory_snapshot_row', count(*) FROM inventory_snapshot_row WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'membership', count(*) FROM membership WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'opening_list_hold', count(*) FROM opening_list_hold WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'order_command', count(*) FROM order_command WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'organization', count(*) FROM organization WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'parse_result', count(*) FROM parse_result WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'payment_correction', count(*) FROM payment_correction WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'product_alias', count(*) FROM product_alias WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'product_family', count(*) FROM product_family WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'product_variant', count(*) FROM product_variant WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'raw_input', count(*) FROM raw_input WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'raw_input_processing', count(*) FROM raw_input_processing WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'refund', count(*) FROM refund WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'role', count(*) FROM role WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'sale', count(*) FROM sale WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'server_incident', count(*) FROM server_incident WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'shelf_shortage', count(*) FROM shelf_shortage WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'size', count(*) FROM size WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'size_alias', count(*) FROM size_alias WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'size_system', count(*) FROM size_system WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'source_identity', count(*) FROM source_identity WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'stock_adjustment', count(*) FROM stock_adjustment WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'stock_location', count(*) FROM stock_location WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'stock_lot', count(*) FROM stock_lot WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'stock_movement', count(*) FROM stock_movement WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'stock_reservation', count(*) FROM stock_reservation WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'stocktake', count(*) FROM stocktake WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'stocktake_count', count(*) FROM stocktake_count WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'stocktake_message', count(*) FROM stocktake_message WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'store', count(*) FROM store WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'store_location_access', count(*) FROM store_location_access WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'store_state_change', count(*) FROM store_state_change WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'supplier', count(*) FROM supplier WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'supplier_invoice', count(*) FROM supplier_invoice WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'supplier_invoice_cancel', count(*) FROM supplier_invoice_cancel WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'supplier_invoice_entry', count(*) FROM supplier_invoice_entry WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'supplier_invoice_entry_cancel', count(*) FROM supplier_invoice_entry_cancel WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'supplier_return', count(*) FROM supplier_return WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'supplier_return_cancel', count(*) FROM supplier_return_cancel WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'transfer', count(*) FROM transfer WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00'
UNION ALL SELECT 'variant_price', count(*) FROM variant_price WHERE created_at BETWEEN '2026-12-19 14:22:54.898937+00' AND '2026-12-19 14:23:16.854705+00';
SQL
```

```
raw_input_processing|0
refund|10
role|0
sale|302
server_incident|0
shelf_shortage|0
size|0
size_alias|0
size_system|0
source_identity|0
stock_adjustment|0
stock_location|0
stock_lot|11
stock_movement|323
stock_reservation|2
stocktake|1
stocktake_count|9
stocktake_message|0
store|0
store_location_access|0
store_state_change|0
supplier|0
supplier_invoice|2
supplier_invoice_cancel|0
supplier_invoice_entry|2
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

**Tables stamped with a drawer period** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT table_name FROM information_schema.columns WHERE table_schema = 'public' AND column_name = 'drawer_period';
SQL
```

```
sale
refund
credit_entry
cash_movement
payment_correction
```

**The years copied in** — held (exit 0, 41.8 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' < ~/.cache/birka-runtime/rehearsal-longer-reads-five-years-1219/grow.sql
```

```
INSERT 0 550
INSERT 0 16610
DROP TABLE
days|1824|2026-12-19 14:23:55.080732+00
SET
ANALYZE
```

**The database grown** — held (exit 0, 0.5 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'database', pg_database_size(current_database())
UNION ALL SELECT 'sale', count(*) FROM sale UNION ALL SELECT 'cash_close', count(*) FROM cash_close
UNION ALL SELECT 'cash_movement', count(*) FROM cash_movement
UNION ALL SELECT 'customer_order', count(*) FROM customer_order
UNION ALL SELECT 'supplier_invoice', count(*) FROM supplier_invoice
UNION ALL SELECT 'supplier_invoice_entry', count(*) FROM supplier_invoice_entry
UNION ALL SELECT 'stocktake', count(*) FROM stocktake
UNION ALL SELECT 'stocktake_count', count(*) FROM stocktake_count
UNION ALL SELECT 'stock_movement', count(*) FROM stock_movement
UNION ALL SELECT 'closes with a difference', count(*) FROM cash_close WHERE difference <> 0;
SQL
```

```
database|1893373619
stocktake|1825
customer_order|3650
supplier_invoice_entry|3650
supplier_invoice|3650
cash_movement|7300
cash_close|3652
closes with a difference|0
stocktake_count|16425
stock_movement|589484
sale|551150
```

**The debts by store: customers, debts, paid, most debts of one customer** — held (exit 0, 2.0 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
WITH per AS (SELECT store_id, phone_digits, count(*) AS k, count(*) FILTER (WHERE status = 'SETTLED') AS paid FROM customer_credit GROUP BY 1, 2) SELECT s.name, count(*), sum(k), sum(paid), max(k) FROM per JOIN store s ON s.id = per.store_id GROUP BY s.name ORDER BY s.name;
SQL
```

```
Магазин на Ринку|10|18250|18250|1825
Магазин у ТЦ|10|18250|18250|1825
```

The debts by store (store, customers, debts, paid, most of one customer): [['Магазин на Ринку', '10', '18250', '18250', '1825'], ['Магазин у ТЦ', '10', '18250', '18250', '1825']]

- held: 551150 sales over 1825 days, 1825 stocktakes of «Спільний склад», 1.76 GiB; copied in 0.7 min

**MAIN's customer with the most debts** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT phone_digits FROM customer_credit WHERE store_id = 'eeae09d8-0862-41e6-9ffb-7eb078a4b2df' GROUP BY phone_digits ORDER BY count(*) DESC, phone_digits LIMIT 1;
SQL
```

```
0670000022
```

Through the API, MAIN's «Сплачені», first page, before the year's erasure: 500 in 19.24 s, 0.0 MiB: `{"code": "INTERNAL_ERROR", "message": "Внутрішня помилка сервера.", "details": {}}`

**The API's errors meanwhile** — ran (exit 0, 0.2 s)

```sh
docker compose logs --since 5m api 2>&1 | grep -iE 'error|timeout|exception' | cut -c1-600 | tail -8
```

```
api-1  |     raise sqlalchemy_exception.with_traceback(exc_info[2]) from e
api-1  |     self._handle_exception(error)
api-1  |   File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 513, in _handle_exception
api-1  |     self._adapt_connection._handle_exception(error)
api-1  |   File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 797, in _handle_exception
api-1  |     raise translated_error from error
api-1  | sqlalchemy.exc.InterfaceError: (sqlalchemy.dialects.postgresql.asyncpg.InterfaceError) <class 'asyncpg.exceptions._base.InterfaceError'>: the number of query arguments cannot exceed 32767
api-1  | (Background on this error at: https://sqlalche.me/e/20/rvf5)
```

**The watcher started again (its erasure runs at once)** — held (exit 0, 0.4 s)

```sh
docker compose restart backup-watch
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started
```

**The erasure, done?** — held (exit 0, 0.1 s)

```sh
docker compose logs --since 20m backup-watch 2>&1 | grep -c customers_erased || true
```

```
(not logged)
```

**The erasure, done?** — held (exit 0, 0.1 s)

```sh
docker compose logs --since 20m backup-watch 2>&1 | grep -c customers_erased || true
```

```
(not logged)
```

**After the erasure: erased, customers named, their debts, most of one customer** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
WITH per AS (SELECT store_id, phone_digits, count(*) AS k FROM customer_credit WHERE customer_erased_at IS NULL GROUP BY 1, 2) SELECT s.name, (SELECT count(*) FROM customer_credit c WHERE c.store_id = s.id AND c.customer_erased_at IS NOT NULL), count(per.*), coalesce(sum(per.k), 0), coalesce(max(per.k), 0) FROM store s LEFT JOIN per ON per.store_id = s.id GROUP BY s.id, s.name ORDER BY s.name;
SQL
```

```
Магазин на Ринку|14600|10|3650|365
Магазин у ТЦ|14600|10|3650|365
```

After the erasure (store, debts erased, customers named, their debts, most of one): [['Магазин на Ринку', '14600', '10', '3650', '365'], ['Магазин у ТЦ', '14600', '10', '3650', '365']]

Through the API, a year's sales report: 200 in 0.61 s, 0.0 MiB

Through the API, a year's models, MAIN: 200 in 0.22 s, 0.0 MiB

Through the API, MAIN's stocktakes of «Спільний склад»: 200 in 0.01 s, 0.0 MiB

Through the API, MAIN's «Сплачені», first page: 200 in 2.97 s, 3.7 MiB

Through the API, one customer's card at MAIN: 200 in 0.29 s, 0.4 MiB

# Part 2. The owner's longer reads on a phone's page, each timed from the tap until drawn

A minute's wait, the owner's requests refilling (300 a minute, ADR-0020).

«Звіт про продажі (today)»: 0.2 s, drawn True; it asked ['GET /api/v1/credits/summary 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/backups 200', 'GET /api/v1/reports/sales 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/orders 200', 'GET /api/v1/snapshots 200', 'GET /api/v1/orders 200', 'GET /api/v1/cash/movements 200', 'GET /api/v1/cash/drawer 200']

«Звіт про продажі, 2025-12-19 – 2026-12-19»: 0.5 s, drawn True; it asked ['GET /api/v1/reports/sales 200']

The period on the screen: «19.12.2025 – 19.12 · Змінити»

«Моделі, the year»: 0.4 s, drawn True; it asked ['GET /api/v1/reports/sales/models 200']

«Продажі й повернення, the year»: 0.2 s, drawn True; it asked ['GET /api/v1/reports/sales/entries 200']

«Інвентаризація («Ще»)»: 0.2 s, drawn True; it asked ['GET /api/v1/damaged-units 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/stocktakes 200']

«Інвентаризація складу» shows 3 rows.

«Покупці («Ще»)»: 0.2 s, drawn True; it asked ['GET /api/v1/damaged-units 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/credits/customers 200', 'GET /api/v1/credits/customers 200']

«Покупці › Сплачені»: 4.4 s, drawn True; it asked ['GET /api/v1/credits/customers 200', 'GET /api/v1/credits/customers 200']

«Сплачені» shows 40 customers.

«A customer's card»: 0.4 s, drawn True; it asked ['GET /api/v1/credits/customers 200', 'GET /api/v1/credits/customers 200']

«One of their debts»: 0.0 s, drawn True; it asked []

**The API's errors while the phone read** — ran (exit 0, 0.2 s)

```sh
docker compose logs --since 10m api 2>&1 | grep -iE 'error|timeout|exception' | cut -c1-600 | tail -8
```

```
api-1  |     raise sqlalchemy_exception.with_traceback(exc_info[2]) from e
api-1  |     self._handle_exception(error)
api-1  |   File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 513, in _handle_exception
api-1  |     self._adapt_connection._handle_exception(error)
api-1  |   File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 797, in _handle_exception
api-1  |     raise translated_error from error
api-1  | sqlalchemy.exc.InterfaceError: (sqlalchemy.dialects.postgresql.asyncpg.InterfaceError) <class 'asyncpg.exceptions._base.InterfaceError'>: the number of query arguments cannot exceed 32767
api-1  | (Background on this error at: https://sqlalche.me/e/20/rvf5)
```

- held: L1: a year chosen on the screen, its report, «Моделі» and «Продажі й повернення» drawn within the phone's 20 s, nothing refused: «Звіт про продажі, 2025-12-19 – 2026-12-19» 0.5 s; «Моделі, the year» 0.4 s; «Продажі й повернення, the year» 0.2 s

- held: L2: «Інвентаризація» of 1825 stocktakes drawn, 3 of them listed: «Інвентаризація («Ще»)» 0.2 s

- held: L3: «Сплачені», a customer's card and one debt drawn within the phone's 20 s, nothing refused or failed: «Покупці («Ще»)» 0.2 s, drawn True; «Покупці › Сплачені» 4.4 s, drawn True; «A customer's card» 0.4 s, drawn True; «One of their debts» 0.0 s, drawn True; console errors []

## Figures

| | |
|---|---|
| days, sales | 1825, 551150 |
| stocktakes | 1825 |
| the database | 1.76 GiB |
| «Звіт про продажі (today)» | 0.2 s |
| «Звіт про продажі, 2025-12-19 – 2026-12-19» | 0.5 s |
| «Моделі, the year» | 0.4 s |
| «Продажі й повернення, the year» | 0.2 s |
| «Інвентаризація («Ще»)» | 0.2 s |
| «Покупці («Ще»)» | 0.2 s |
| «Покупці › Сплачені» | 4.4 s |
| «A customer's card» | 0.4 s |
| «One of their debts» | 0.0 s |
| MAIN's «Сплачені», first page, before the erasure (API) | 500, 19.24 s, 0.0 MiB |
| a year's sales report (API) | 200, 0.61 s, 0.0 MiB |
| a year's models, MAIN (API) | 200, 0.22 s, 0.0 MiB |
| MAIN's stocktakes of «Спільний склад» (API) | 200, 0.01 s, 0.0 MiB |
| MAIN's «Сплачені», first page (API) | 200, 2.97 s, 3.7 MiB |
| one customer's card at MAIN (API) | 200, 0.29 s, 0.4 MiB |


**Removed** — ran (exit 0, 1.4 s)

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
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_outside Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
