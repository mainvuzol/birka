# Rehearsal: written-off debts over five years, and the customers' pages before the names are erased

Main, `132a69e`; started 2026-12-20 17:14:13 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. Years: 1825 days of two stores, 150 sales a day each, the evening's work, and 2 written-off customers a store a day (this rehearsal's choice). The phone: a headless Chromium page, a Pixel 7's screen in Kyiv's time.

# Part 1. Installed at `132a69e`; one day through the API, copied for the 1824 days before it (staging)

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

**Install step 3, the images, at `132a69e`** — held (exit 0, 4.5 s)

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

**Install step 4 and 8's directory, at `132a69e`** — held (exit 0, 10.4 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.6 s)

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
2026-12-20 15:14:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=721fdb54-e7ca-4f5d-8183-3abf5c1bb5b2 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-babbaee1cb97 Creating 
 Container birka-kept-check-api-run-babbaee1cb97 Created 
2026-12-20 15:14:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=1594bf5c-976d-4f25-ae1c-e5bbfee98eb8 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-73ced4961d40 Creating 
 Container birka-kept-check-api-run-73ced4961d40 Created 
2026-12-20 15:14:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=776cfd83-b59d-4ff7-b357-d1136893e287 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-f4a91e48e391 Creating 
 Container birka-kept-check-api-run-f4a91e48e391 Created 
2026-12-20 15:14:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=e2bc68b9-5ab0-4c1f-b88a-2996b31d6c2f role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-d36f0190dd38 Creating 
 Container birka-kept-check-api-run-d36f0190dd38 Created 
2026-12-20 15:14:37 [info     ] people.granted                 [app.modules.identity.people] membership_id=8fdd3b83-71f9-454b-a41b-5b8aa151c1fc role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-28ff3432c30d Creating 
 Container birka-kept-check-api-run-28ff3432c30d Created 
2026-12-20 15:14:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=7d984971-e268-4373-bf5d-7b4b328194d2 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-9b74baa259f1 Creating 
 Container birka-kept-check-api-run-9b74baa259f1 Created 
2026-12-20 15:14:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=eabfe81d-b4be-4b5e-83e5-2b425ac745e7 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-f1200d68a0b1 Creating 
 Container birka-kept-check-api-run-f1200d68a0b1 Created 
2026-12-20 15:14:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=70a43b48-6b77-4045-9a64-1c9afa96901a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
9da446c7-770d-464e-b9d7-0100a27d726a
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
1 2026-12-19 1000.00
1 2026-12-19 1000.00
```

**The day starts (the database's clock)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT clock_timestamp();
SQL
```

```
2026-12-20 15:14:40.528773+00
```

The day through the API: {'sales': 300, 'credit': 20, 'returns': 10, 'payments': 20}; deliveries per key [30, 30, 30, 33, 33, 33, 33, 34, 34]

The day's write-offs through the API: 4 debts, 2 customers a store, each paid 500 of 3000.00 and the rest written off: «Не відповідає на дзвінки»

**The drawer's money of the day (a reading)** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
WITH p AS (SELECT '4860410e-759b-494d-b19a-68f25f70382b'::uuid AS st, coalesce(max(number), 0) + 1 AS n FROM cash_close
           WHERE store_id = '4860410e-759b-494d-b19a-68f25f70382b')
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
206350.00
```

**The drawer's money of the day (a reading)** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
WITH p AS (SELECT 'da66ef6e-4586-4830-9235-f21f89a2e8bc'::uuid AS st, coalesce(max(number), 0) + 1 AS n FROM cash_close
           WHERE store_id = 'da66ef6e-4586-4830-9235-f21f89a2e8bc')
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
228450.00
```

The evening through the API: {'orders': 2, 'invoices': 2, 'stocktakes': 1, 'expenses': 2, 'taken': 2, 'closes': 2}

**The day ends** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT clock_timestamp();
SQL
```

```
2026-12-20 15:15:04.815769+00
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
SELECT 'alias_evidence', count(*) FROM alias_evidence WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'app_user', count(*) FROM app_user WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'attribute_term', count(*) FROM attribute_term WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'audit_log', count(*) FROM audit_log WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'backup_alert', count(*) FROM backup_alert WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'backup_run', count(*) FROM backup_run WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'business_category', count(*) FROM business_category WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'canonical_concept', count(*) FROM canonical_concept WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'cash_close', count(*) FROM cash_close WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'cash_close_reason', count(*) FROM cash_close_reason WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'cash_message', count(*) FROM cash_message WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'cash_movement', count(*) FROM cash_movement WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'catalog_correction', count(*) FROM catalog_correction WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'catalog_match_decision', count(*) FROM catalog_match_decision WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'credit_entry', count(*) FROM credit_entry WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'customer_credit', count(*) FROM customer_credit WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'customer_order', count(*) FROM customer_order WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'customer_order_shipping_change', count(*) FROM customer_order_shipping_change WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'damaged_unit', count(*) FROM damaged_unit WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'garment_type', count(*) FROM garment_type WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'goods_receipt', count(*) FROM goods_receipt WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'idempotency_record', count(*) FROM idempotency_record WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'inventory_snapshot', count(*) FROM inventory_snapshot WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'inventory_snapshot_allocation', count(*) FROM inventory_snapshot_allocation WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'inventory_snapshot_part', count(*) FROM inventory_snapshot_part WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'inventory_snapshot_row', count(*) FROM inventory_snapshot_row WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'membership', count(*) FROM membership WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'opening_list_hold', count(*) FROM opening_list_hold WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'order_command', count(*) FROM order_command WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'organization', count(*) FROM organization WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'parse_result', count(*) FROM parse_result WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'payment_correction', count(*) FROM payment_correction WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'product_alias', count(*) FROM product_alias WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'product_family', count(*) FROM product_family WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'product_variant', count(*) FROM product_variant WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'raw_input', count(*) FROM raw_input WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'raw_input_processing', count(*) FROM raw_input_processing WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'refund', count(*) FROM refund WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'role', count(*) FROM role WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'sale', count(*) FROM sale WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'server_incident', count(*) FROM server_incident WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'shelf_shortage', count(*) FROM shelf_shortage WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'size', count(*) FROM size WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'size_alias', count(*) FROM size_alias WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'size_system', count(*) FROM size_system WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'source_identity', count(*) FROM source_identity WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'stock_adjustment', count(*) FROM stock_adjustment WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'stock_location', count(*) FROM stock_location WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'stock_lot', count(*) FROM stock_lot WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'stock_movement', count(*) FROM stock_movement WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'stock_reservation', count(*) FROM stock_reservation WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'stocktake', count(*) FROM stocktake WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'stocktake_count', count(*) FROM stocktake_count WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'stocktake_message', count(*) FROM stocktake_message WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'store', count(*) FROM store WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'store_location_access', count(*) FROM store_location_access WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'store_state_change', count(*) FROM store_state_change WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'supplier', count(*) FROM supplier WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'supplier_invoice', count(*) FROM supplier_invoice WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'supplier_invoice_cancel', count(*) FROM supplier_invoice_cancel WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'supplier_invoice_entry', count(*) FROM supplier_invoice_entry WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'supplier_invoice_entry_cancel', count(*) FROM supplier_invoice_entry_cancel WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'supplier_return', count(*) FROM supplier_return WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'supplier_return_cancel', count(*) FROM supplier_return_cancel WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'transfer', count(*) FROM transfer WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00'
UNION ALL SELECT 'variant_price', count(*) FROM variant_price WHERE created_at BETWEEN '2026-12-20 15:14:40.528773+00' AND '2026-12-20 15:15:04.815769+00';
SQL
```

```
raw_input_processing|0
refund|10
role|0
sale|306
server_incident|0
shelf_shortage|0
size|0
size_alias|0
size_system|0
source_identity|0
stock_adjustment|0
stock_location|0
stock_lot|12
stock_movement|328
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

**The years copied in** — held (exit 0, 42.8 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' < ~/.cache/birka-runtime/rehearsal-written-off-over-years-1220/grow.sql
```

```
INSERT 0 550
INSERT 0 16830
DROP TABLE
days|1824|2026-12-20 15:15:43.956898+00
SET
ANALYZE
```

**The database grown** — held (exit 0, 2.5 s)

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
database|1939273395
stocktake|1825
customer_order|3650
supplier_invoice_entry|3650
supplier_invoice|3650
cash_movement|7300
cash_close|3652
closes with a difference|0
stocktake_count|16425
stock_movement|598609
sale|558450
```

**The debts by store: paid, written off, written-off customers** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT s.code, count(*) FILTER (WHERE c.status = 'SETTLED'), count(*) FILTER (WHERE c.status = 'WRITTEN_OFF'), count(DISTINCT c.phone_digits) FILTER (WHERE c.status = 'WRITTEN_OFF') FROM customer_credit c JOIN store s ON s.id = c.store_id GROUP BY s.code ORDER BY s.code;
SQL
```

```
MAIN|18250|3650|2
SECOND|18250|3650|2
```

The debts by store (store, paid, written off, written-off customers): [['MAIN', '18250', '3650', '2'], ['SECOND', '18250', '3650', '2']]

- held: 558450 sales over 1825 days, 3650 debts written off at each store by 2 customers, 1.81 GiB; copied in 0.7 min

# Part 2 (W2). Before the erasure: every debt of the years still named

Through the API, MAIN's «Сплачені», before the erasure: 200 in 16.95 s, 18.5 MiB, 18250 debts

Through the API, MAIN's «Списані», before the erasure: 200 in 2.84 s, 3.9 MiB, 3650 debts

**The API's errors meanwhile** — ran (exit 0, 0.2 s)

```sh
docker compose logs --since 5m api 2>&1 | grep -iE 'error|timeout|exception' | cut -c1-600 | tail -8
```

```

```

A minute's wait, the owner's requests refilling (300 a minute, ADR-0020).

«Покупці («Ще»), before the erasure»: 0.3 s, drawn True; it asked ['GET /api/v1/damaged-units 200', 'GET /api/v1/orders 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/orders 200', 'GET /api/v1/backups 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/credits/customers 200', 'GET /api/v1/credits/customers 200', 'GET /api/v1/snapshots 200', 'GET /api/v1/snapshots 200']

«Сплачені, before the erasure»: 21.1 s, drawn False; it asked ['GET /api/v1/credits/customers failed (net::ERR_ABORTED)', 'GET /api/v1/credits/customers failed (net::ERR_ABORTED)']

What it shows:

```
- main:
  - status "Сервер не відповідає":
    - paragraph: "Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси."
  - navigation "Розділи":
    - button "Сьогодні"
    - button "Продаж"
    - button "Замовлення"
    - button "Гроші"
    - button "Ще — є що перевірити"
  - button "Назад до «Ще»": Ще
  - heading "Покупці" [level=1]
  - paragraph: Ті, хто купує частинами
  - button "Змінити магазин"
  - search:
    - text: Ім’я або телефон
    - searchbox "Ім’я або телефон"
  - group "Які борги показати":
    - button "Винні зараз"
    - button "Сплачені" [pressed]
    - button "Списані"
  - region "Магазин «Магазин на Ринку»":
    - heading "Магазин «Магазин на Ринку»" [level=3]
    - alert:
      - paragraph: Сервер не відповідає.
      - button "Спробувати ще раз"
  - region "Магазин «Магазин у ТЦ»":
    - heading "Магазин «Магазин у ТЦ»" [level=3]
    - alert:
      - paragraph: Сервер не відповідає.
      - button "Спробувати ще раз"
  - paragraph: Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.
```

«Списані, before the erasure»: 5.3 s, drawn True; it asked ['GET /api/v1/credits/customers 200', 'GET /api/v1/credits/customers 200']

- DID NOT HOLD: W2: before the erasure «Сплачені» and «Списані» drawn on the phone within its 20 s, both pages answered by the API: «Сплачені, before the erasure» 21.1 s; «Списані, before the erasure» 5.3 s; API MAIN's «Сплачені», before the erasure: 200 in 16.95 s; MAIN's «Списані», before the erasure: 200 in 2.84 s

> **Finding:** W2: before the erasure «Сплачені» and «Списані» drawn on the phone within its 20 s, both pages answered by the API: «Сплачені, before the erasure» 21.1 s; «Списані, before the erasure» 5.3 s; API MAIN's «Сплачені», before the erasure: 200 in 16.95 s; MAIN's «Списані», before the erasure: 200 in 2.84 s


# Part 3 (W1). The watcher started again (its erasure runs at once); «Списані» over years

**The watcher started again (its erasure runs at once)** — held (exit 0, 0.6 s)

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

**Written off, after the erasure: erased, named, erased all past 3 years, named all within, erased reasons left, named reasons kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT s.code,
  count(*) FILTER (WHERE c.customer_erased_at IS NOT NULL),
  count(*) FILTER (WHERE c.customer_erased_at IS NULL),
  coalesce(bool_and(c.closed_at <= now() - interval '3 years') FILTER (WHERE c.customer_erased_at IS NOT NULL), true),
  coalesce(bool_and(c.closed_at > now() - interval '3 years' AND c.customer_name IS NOT NULL) FILTER (WHERE c.customer_erased_at IS NULL), true),
  count(e.id) FILTER (WHERE c.customer_erased_at IS NOT NULL AND e.note IS NOT NULL),
  count(e.id) FILTER (WHERE c.customer_erased_at IS NULL AND e.note = 'Не відповідає на дзвінки')
FROM customer_credit c JOIN store s ON s.id = c.store_id
LEFT JOIN credit_entry e ON e.credit_id = c.id AND e.kind = 'WRITE_OFF'
WHERE c.status = 'WRITTEN_OFF' GROUP BY s.code ORDER BY s.code;
SQL
```

```
MAIN|1458|2192|t|t|0|2192
SECOND|1458|2192|t|t|0|2192
```

Written off, after the erasure (store, erased, named, erased all past 3 years, named all within 3 years, reasons left on erased, reasons kept on named): [['MAIN', '1458', '2192', 't', 't', '0', '2192'], ['SECOND', '1458', '2192', 't', 't', '0', '2192']]

**Paid, after the erasure: erased, named** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT s.code, count(*) FILTER (WHERE c.customer_erased_at IS NOT NULL), count(*) FILTER (WHERE c.customer_erased_at IS NULL) FROM customer_credit c JOIN store s ON s.id = c.store_id WHERE c.status = 'SETTLED' GROUP BY s.code ORDER BY s.code;
SQL
```

```
MAIN|14600|3650
SECOND|14600|3650
```

Paid, after the erasure (store, erased, named): [['MAIN', '14600', '3650'], ['SECOND', '14600', '3650']]

Through the API, MAIN's «Списані», after the erasure: 200 in 1.71 s, 2.3 MiB, 2210 debts

Through the API, MAIN's «Сплачені», after the erasure: 200 in 2.97 s, 3.7 MiB, 3660 debts

«Покупці («Ще»)»: 0.2 s, drawn True; it asked ['GET /api/v1/damaged-units 200', 'GET /api/v1/credits/customers 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/credits/customers 200']

«Списані»: 2.6 s, drawn True; it asked ['GET /api/v1/credits/customers 200', 'GET /api/v1/credits/customers 200']

«Списані» shows 40 rows: named «Боржниця» ['00', '01', '10', '11']; «Покупця стерто» 36 times

«A written-off customer's card»: 1.0 s, drawn True; it asked ['GET /api/v1/credits/customers 200', 'GET /api/v1/credits/customers 200']

«One of their debts»: 0.0 s, drawn True; it asked []

The debt's history shows its reason «Не відповідає на дзвінки»: True

**The API's errors while the phone read** — ran (exit 0, 0.1 s)

```sh
docker compose logs --since 10m api 2>&1 | grep -iE 'error|timeout|exception' | cut -c1-600 | tail -8
```

```

```

- held: W1: a debt written off more than 3 years before is erased with its reason; one written off since keeps its customer and reason; «Списані» lists both stores' written-off customers by name, 36 erased debts after them; a card and a debt with its reason drawn within the phone's 20 s: «Покупці («Ще»)» 0.2 s; «Списані» 2.6 s; «A written-off customer's card» 1.0 s; «One of their debts» 0.0 s; console errors []

## Figures

| | |
|---|---|
| days, sales | 1825, 558450 |
| the database | 1.81 GiB |
| «Покупці («Ще»), before the erasure» | 0.3 s |
| «Сплачені, before the erasure» | 21.1 s, not drawn |
| «Списані, before the erasure» | 5.3 s |
| «Покупці («Ще»)» | 0.2 s |
| «Списані» | 2.6 s |
| «A written-off customer's card» | 1.0 s |
| «One of their debts» | 0.0 s |
| MAIN's «Сплачені», before the erasure (API) | 200, 16.95 s, 18.5 MiB |
| MAIN's «Списані», before the erasure (API) | 200, 2.84 s, 3.9 MiB |
| MAIN's «Списані», after the erasure (API) | 200, 1.71 s, 2.3 MiB |
| MAIN's «Сплачені», after the erasure (API) | 200, 2.97 s, 3.7 MiB |


**Removed** — ran (exit 0, 1.5 s)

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
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_outside Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- W2: before the erasure «Сплачені» and «Списані» drawn on the phone within its 20 s, both pages answered by the API: «Сплачені, before the erasure» 21.1 s; «Списані, before the erasure» 5.3 s; API MAIN's «Сплачені», before the erasure: 200 in 16.95 s; MAIN's «Списані», before the erasure: 200 in 2.84 s
