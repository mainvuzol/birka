# Rehearsal: an order's step, «Розмін» and an invoice's payment kept, each phone opened before going back whole

Main, `ab4d783`; started 2026-12-19 13:01:26 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets, the tests' fake bot token. The server's shell has a home of its own. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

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

**Install step 3, the images, at `ab4d783`** — held (exit 0, 1.4 s)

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
2026-12-19 11:01:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=40e2b983-4442-4296-83aa-ac5b45d39bd7 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-67ccac56c809 Creating 
 Container birka-kept-check-api-run-67ccac56c809 Created 
2026-12-19 11:01:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=0f89fa1a-9544-49bd-93ba-d75434285a75 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-4dbf369eb4dd Creating 
 Container birka-kept-check-api-run-4dbf369eb4dd Created 
2026-12-19 11:01:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=e22d5eaf-32d8-47fe-9720-45176a337e7e role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-46dc90b3056a Creating 
 Container birka-kept-check-api-run-46dc90b3056a Created 
2026-12-19 11:01:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=1aa801a2-e2c2-46b7-b957-85d9d77bad5c role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-f4161398becb Creating 
 Container birka-kept-check-api-run-f4161398becb Created 
2026-12-19 11:01:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=3ffdf1a4-266e-4714-a844-9ed1022219cd role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-ca937c223a39 Creating 
 Container birka-kept-check-api-run-ca937c223a39 Created 
2026-12-19 11:01:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=621dbffb-316d-4a77-8d5b-043ec79d0675 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-da2c29e32fdb Creating 
 Container birka-kept-check-api-run-da2c29e32fdb Created 
2026-12-19 11:01:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=4a3647c1-3547-4922-a89f-ba44765f7257 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-5a50cbc574c7 Creating 
 Container birka-kept-check-api-run-5a50cbc574c7 Created 
2026-12-19 11:01:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=9b731b49-8cec-4199-90ed-99408d17e52a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
9317ec37-a344-41b3-a288-b5596b58335d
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
 Container birka-kept-check-ops-run-4010aec799e5 Creating 
 Container birka-kept-check-ops-run-4010aec799e5 Created 
{"started_at": "2026-12-19T11:01:55.614828+00:00", "ok": true, "problems": [], "archive": "birka-20261219T110155Z.dump.age", "bytes": 372754, "rows": 197, "drill": {"ok": true, "restore_seconds": 0.2, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T11:01:56.152072+00:00"}
```

**Its time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-19 11:01:56.517673+00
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
1 2026-12-18 true 300.00`); the backup before the update, `birka-20261219T110155Z`, on the owner's computer: {'closes': 1, 'changes': 0, 'orders': 0, 'dispatched': 0, 'invoices': 0, 'paid': 0}

# Part 2. After the backup: Віра closes the day; an order and a supplier's invoice made; then Дарина's «Відправлено», Лариса's «Розмін» and Олена's payment, each kept, never sent

**What the server being left holds** — held (exit 0, 0.2 s)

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

Дарина's app opened again: settled True; it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/orders/479c7c97-37ae-47a5-a363-5a9d34fa397c/dispatch 200']; it says ['- heading "Марсель чорний чорний · 48" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

Лариса's app opened again: settled True; it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/cash/movements 201']; it says ['- heading "Каса" [level=1]', '- status: "Внесення записано один раз: 500,00 грн."', '- heading "Видано й внесено після закриття" [level=3]']; keeps []

Олена's app opened again: settled False; it sent ['POST /api/v1/auth/telegram 200']; it says ['- heading "Накладні" [level=1]', '- heading "Оплату ще не підтверджено" [level=3]']; keeps ['supplier-invoice-pending']

**What the server being left holds once every phone was opened** — held (exit 0, 0.2 s)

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

Олена: «Перевірити результат оплати» on the screen the app opened on, pressed: settled True; it sent ['POST /api/v1/supplier-invoices/93b0a568-b049-465e-acec-a146b9db35f3/payments 201']; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Оплату записано один раз" [level=3]']; keeps []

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

- held: Олена's payment is not sent by opening the app (G11); «Перевірити результат оплати», found on the screen the app opened on and pressed, sends it once and it is recorded: {'closes': 2, 'changes': 1, 'orders': 1, 'dispatched': 1, 'invoices': 1, 'paid': 1}

# Part 4. Going back whole on the same server, from the backup taken before the update, by the server runbook's block

- held: restoring for real's steps 1-2: `birka-20261219T110155Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**The copy, from the owner's computer** — held (exit 0, 0.0 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-more-kept-before-going-back-1219/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

**The block, to its first `# here`: the state being left kept; the code the backup was taken with; nothing writes** — held (exit 0, 4.3 s)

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
  AND created_at > '2026-12-19 11:01:56.517673+00'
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
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-19 11:01:56.517673+00'
ORDER BY a.created_at;
SQL
```

```

```

**The block, to its second `# here`: the database removed, restored, its rights** — held (exit 0, 6.4 s)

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
 Container birka-kept-check-ops-run-0521ab747982 Creating 
 Container birka-kept-check-ops-run-0521ab747982 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**The block, its end: started** — held (exit 0, 2.8 s)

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

Лариса: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/orders 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/reports/sales 200', 'GET /api/v1/cash/closes 200', 'GET /api/v1/snapshots 200']; it says ['- heading "Сьогодні" [level=1]', '- status', '- heading "Сьогодні досі" [level=2]', '- heading "Вас нічого не чекає." [level=2]']; keeps []

Олена: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/orders 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/stocktakes 200', 'GET /api/v1/reports/sales 200', 'GET /api/v1/snapshots 200', 'GET /api/v1/cash/closes 200']; it says ['- heading "Сьогодні" [level=1]', '- status', '- heading "Сьогодні досі" [level=2]', '- heading "Вас нічого не чекає." [level=2]']; keeps []

**The server, the phones opened** — held (exit 0, 0.1 s)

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

**Removed** — ran (exit 0, 1.3 s)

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
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_outside Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
