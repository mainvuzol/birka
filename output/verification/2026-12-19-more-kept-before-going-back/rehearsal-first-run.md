# Rehearsal: an order's step, «Розмін» and an invoice's payment kept, each phone opened before going back whole

Main, `ab4d783`; started 2026-12-19 12:59:02 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets, the tests' fake bot token. The server's shell has a home of its own. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

# Part 1. Installed at main, `ab4d783`; MAIN's first count, moved a business day back; the backup taken before an update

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

**Install step 3, the images, at `ab4d783`** — held (exit 0, 1.8 s)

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

**Install step 4 and 8's directory, at `ab4d783`** — held (exit 0, 10.4 s)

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
ab4d783
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `ab4d783`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.8 s)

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
2026-12-19 10:59:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=18e1c2f1-af67-4cf0-aa67-523305e5c03f role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-8143f30cc423 Creating 
 Container birka-kept-check-api-run-8143f30cc423 Created 
2026-12-19 10:59:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=b01b0368-7331-4c2b-ad2f-dc65d278ec5a role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-55f43c866d33 Creating 
 Container birka-kept-check-api-run-55f43c866d33 Created 
2026-12-19 10:59:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=6068db62-8963-4424-97f5-2b35640544a8 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-e6b8423f1754 Creating 
 Container birka-kept-check-api-run-e6b8423f1754 Created 
2026-12-19 10:59:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=989d76be-f853-4062-8136-b835622779f5 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-4df0f78dbef2 Creating 
 Container birka-kept-check-api-run-4df0f78dbef2 Created 
2026-12-19 10:59:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=ac5edce2-7e5f-4d70-bcbf-737b3c84ecf3 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-a3af14e6ee4a Creating 
 Container birka-kept-check-api-run-a3af14e6ee4a Created 
2026-12-19 10:59:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=ee384602-7f36-4a30-9309-c1a906fc1112 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-5e6de29be0db Creating 
 Container birka-kept-check-api-run-5e6de29be0db Created 
2026-12-19 10:59:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=36e1759d-9206-44bb-ab83-a49f673fbe66 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-5fc1196423ec Creating 
 Container birka-kept-check-api-run-5fc1196423ec Created 
2026-12-19 10:59:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=515264cd-de36-4e60-9afc-e383ae2f8433 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
9043a5fc-42e0-4d4e-a776-12beb256e40b
```

**Staged: the first count moved one business day back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT number || ' ' || business_day || ' ' || is_opening || ' ' || counted FROM cash_close ORDER BY number;
SQL
```

```
SET
UPDATE 1
1 2026-12-18 true 300.00
```

**The update block's first line, as printed: the backup before the update** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-e4eca88749cc Creating 
 Container birka-kept-check-ops-run-e4eca88749cc Created 
{"started_at": "2026-12-19T10:59:32.282090+00:00", "ok": true, "problems": [], "archive": "birka-20261219T105932Z.dump.age", "bytes": 372758, "rows": 197, "drill": {"ok": true, "restore_seconds": 0.196, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T10:59:32.803182+00:00"}
```

**Its time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-19 10:59:33.154058+00
```

**What the backup holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'changes', count(*) FROM cash_movement WHERE kind = 'CHANGE'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status = 'DISPATCHED'
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'paid', count(*) FROM supplier_invoice_entry WHERE kind = 'PAYMENT';
SQL
```

```
closes|1
changes|0
orders|0
dispatched|0
invoices|0
paid|0
```

**The owner's computer collects it** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-more-kept-before-going-back-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-more-kept-before-going-back-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: MAIN's first count by Оксана, 300 (`SET
UPDATE 1
1 2026-12-18 true 300.00`); the backup before the update, `birka-20261219T105932Z`, on the owner's computer: {'closes': 1, 'changes': 0, 'orders': 0, 'dispatched': 0, 'invoices': 0, 'paid': 0}

# Part 2. After the backup: Віра closes the day; an order and a supplier's invoice made; then Дарина's «Відправлено», Лариса's «Розмін» and Олена's payment, each kept, never sent

**What the server being left holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'changes', count(*) FROM cash_movement WHERE kind = 'CHANGE'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status = 'DISPATCHED'
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'paid', count(*) FROM supplier_invoice_entry WHERE kind = 'PAYMENT';
SQL
```

```
closes|2
changes|0
orders|1
dispatched|0
invoices|1
paid|0
```

- held: Віра's close recorded; kept, never sent: Дарина's «Відправлено» of the Марсель order, Лариса's «Розмін» of 500 after that close, Олена's payment of 1 000 on Беларді's invoice of 4 000: [('Дарина', ['pending']), ('Лариса', ['cash-pending']), ('Олена', ['supplier-invoice-pending'])]; the server being left: {'closes': 2, 'changes': 0, 'orders': 1, 'dispatched': 0, 'invoices': 1, 'paid': 0}

# Part 3. Every phone opened before going back: each back on the network, the app opened again from the bot, on the server being left

Дарина's app opened again: settled True; it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/orders/7f9da543-a64b-4714-a49c-88c33b8ca06e/dispatch 200']; it says ['- heading "Марсель чорний чорний · 48" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

Лариса's app opened again: settled True; it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/cash/movements 201']; it says ['- heading "Каса" [level=1]', '- status: "Внесення записано один раз: 500,00 грн."', '- heading "Видано й внесено після закриття" [level=3]']; keeps []

Олена's app opened again: settled False; it sent ['POST /api/v1/auth/telegram 200']; it says ['- heading "Накладні" [level=1]', '- heading "Оплату ще не підтверджено" [level=3]']; keeps ['supplier-invoice-pending']

**What the server being left holds once every phone was opened** — held (exit 0, 0.5 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'changes', count(*) FROM cash_movement WHERE kind = 'CHANGE'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status = 'DISPATCHED'
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'paid', count(*) FROM supplier_invoice_entry WHERE kind = 'PAYMENT';
SQL
```

```
closes|2
changes|1
orders|1
dispatched|1
invoices|1
paid|0
```

Олена: «Перевірити результат оплати» on the screen the app opened on, pressed: settled True; it sent ['POST /api/v1/supplier-invoices/412ebd3b-050d-45c7-ab8a-110c3685cc2b/payments 201']; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Оплату записано один раз" [level=3]']; keeps []

**What the server being left holds before going back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'changes', count(*) FROM cash_movement WHERE kind = 'CHANGE'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status = 'DISPATCHED'
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'paid', count(*) FROM supplier_invoice_entry WHERE kind = 'PAYMENT';
SQL
```

```
closes|2
changes|1
orders|1
dispatched|1
invoices|1
paid|1
```

- held: opened again, Дарина's «Відправлено» and Лариса's «Розмін» are each sent once and recorded on the server being left; neither phone keeps anything: {'closes': 2, 'changes': 1, 'orders': 1, 'dispatched': 1, 'invoices': 1, 'paid': 0}

- DID NOT HOLD: Олена's payment is not sent by opening the app (G11); «Перевірити результат оплати», found on the screen the app opened on and pressed, sends it once and it is recorded: {'closes': 2, 'changes': 1, 'orders': 1, 'dispatched': 1, 'invoices': 1, 'paid': 1}

> **Finding:** Олена's payment is not sent by opening the app (G11); «Перевірити результат оплати», found on the screen the app opened on and pressed, sends it once and it is recorded: {'closes': 2, 'changes': 1, 'orders': 1, 'dispatched': 1, 'invoices': 1, 'paid': 1}


# Part 4. Going back whole on the same server, from the backup taken before the update, by the server runbook's block

- held: restoring for real's steps 1-2: `birka-20261219T105932Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**The copy, from the owner's computer** — held (exit 0, 0.0 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-more-kept-before-going-back-1219/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

**The block, to its first `# here`: the state being left kept; the code the backup was taken with; nothing writes** — held (exit 0, 4.4 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-more-kept-before-going-back-1219/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-more-kept-before-going-back-1219/server/srv/birka checkout ab4d783   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-more-kept-before-going-back-1219/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-backup-watch-1 Stopping 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-api-1 Stopped
```

**At its first `# here`: step 7's first query** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-19 10:59:33.154058+00'
ORDER BY created_at;
SQL
```

```

```

**At its first `# here`: step 8's query** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-19 10:59:33.154058+00'
ORDER BY a.created_at;
SQL
```

```

```

**The block, to its second `# here`: the database removed, restored, its rights** — held (exit 0, 7.0 s)

```sh
docker compose rm -sf db && docker volume rm birka-kept-check_db_data   # the database, and every row since the backup
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
```

```
 Container birka-kept-check-db-1 Starting 
 Container birka-kept-check-db-1 Started 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-c0c36be90500 Creating 
 Container birka-kept-check-ops-run-c0c36be90500 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**The block, its end: started** — held (exit 0, 2.9 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready
```

```
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**«Delete `birka.dump`, here»** — held (exit 0, 0.0 s)

```sh
rm ~/birka.dump
```

```

```

**What the server holds, gone back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'changes', count(*) FROM cash_movement WHERE kind = 'CHANGE'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status = 'DISPATCHED'
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'paid', count(*) FROM supplier_invoice_entry WHERE kind = 'PAYMENT';
SQL
```

```
closes|1
changes|0
orders|0
dispatched|0
invoices|0
paid|0
```

- held: steps 7 and 8 list nothing since the backup; gone back, the server holds the backup's: {'closes': 1, 'changes': 0, 'orders': 0, 'dispatched': 0, 'invoices': 0, 'paid': 0}

# Part 5. The three phones opened again from the bot, on the server gone back

Дарина: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/catalog/stock-options 200']; it says ['- heading "Продаж" [level=1]']; keeps []

Лариса: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/cash/closes 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/orders 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/reports/sales 200', 'GET /api/v1/snapshots 200', 'GET /api/v1/stocktakes 200']; it says ['- heading "Сьогодні" [level=1]', '- status', '- heading "Сьогодні досі" [level=2]', '- heading "Вас нічого не чекає." [level=2]']; keeps []

Олена: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/orders 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/stocktakes 200', 'GET /api/v1/cash/closes 200', 'GET /api/v1/reports/sales 200', 'GET /api/v1/snapshots 200']; it says ['- heading "Сьогодні" [level=1]', '- status', '- heading "Сьогодні досі" [level=2]', '- heading "Вас нічого не чекає." [level=2]']; keeps []

**The server, the phones opened** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'changes', count(*) FROM cash_movement WHERE kind = 'CHANGE'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status = 'DISPATCHED'
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'paid', count(*) FROM supplier_invoice_entry WHERE kind = 'PAYMENT';
SQL
```

```
closes|1
changes|0
orders|0
dispatched|0
invoices|0
paid|0
```

- held: none of the three phones is held: each keeps nothing, sends nothing but its sign-in, gets no «not found»; the server holds the backup's

The pages' console errors: {'oksana': [], 'vira': [], 'larysa': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'daryna': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'olena': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- Олена's payment is not sent by opening the app (G11); «Перевірити результат оплати», found on the screen the app opened on and pressed, sends it once and it is recorded: {'closes': 2, 'changes': 1, 'orders': 1, 'dispatched': 1, 'invoices': 1, 'paid': 1}
