> **The first run, kept as it ran.** Every check held but one, and that one was the script's: it expected the server's two invoices in the wrong order (`ORDER BY s.name` lists «Зоря» before «Фортуна»); the server held both, open, and neither payment, as the rows below it show. Its sections, read while Лариса's payment waits, were none: the payment's screen puts the menu aside (spec S21). The rerun expects the rows in their order and steps back to «Накладні» before reading them ([rehearsal.md](rehearsal.md)).

# Rehearsal: two payments on suppliers' invoices kept on phones across going back whole, one on an invoice made since the night

One server at main, `6b1642f`; started 2026-12-12 15:52:13 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `6b1642f`, and used; «Зоря»'s invoice of 3 000; a night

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

**Install step 3, the images, at `6b1642f`** — held (exit 0, 7.6 s)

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

**Install step 4 and 8's directory, at `6b1642f`** — held (exit 0, 10.5 s)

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
6b1642f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `6b1642f`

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
2026-12-12 13:52:37 [info     ] people.granted                 [app.modules.identity.people] membership_id=265e0cf4-e558-4b27-a09a-51fef42ab9d9 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-cc581c545a22 Creating 
 Container birka-kept-check-api-run-cc581c545a22 Created 
2026-12-12 13:52:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=b7f76609-8a9b-4c70-97ff-6c2dec0a615c role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-1bb430f048aa Creating 
 Container birka-kept-check-api-run-1bb430f048aa Created 
2026-12-12 13:52:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=4ebe81f5-64b9-4552-85e7-a2cf22fd554a role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-d7370acffc97 Creating 
 Container birka-kept-check-api-run-d7370acffc97 Created 
2026-12-12 13:52:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=55632e53-ae04-42d7-b3fe-55ffe4e2a79e role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-c2d4ccc8c23e Creating 
 Container birka-kept-check-api-run-c2d4ccc8c23e Created 
2026-12-12 13:52:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=e377f607-9cf4-4f43-87a6-967294bd0001 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-caa88a791aca Creating 
 Container birka-kept-check-api-run-caa88a791aca Created 
2026-12-12 13:52:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=98d79c2e-131b-4442-a98e-648a38b3b0b5 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-80a4005d6c81 Creating 
 Container birka-kept-check-api-run-80a4005d6c81 Created 
2026-12-12 13:52:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=fd7c208c-a519-4ae6-92bf-cbf0607c9541 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-cacc92314601 Creating 
 Container birka-kept-check-api-run-cacc92314601 Created 
2026-12-12 13:52:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=aa111e84-6699-4201-b677-22b22cc31911 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
a50f8dba-8aa4-43eb-a239-15f926be664e
```

Used through the API: three models; deliveries into «Спільний склад»; the owner adds «Зоря» and «Фортуна» to MAIN, and records «Зоря»'s invoice of 3 000.

**The night (cron's command, by hand)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-7783c2ccb561 Creating 
 Container birka-kept-check-ops-run-7783c2ccb561 Created 
{"started_at": "2026-12-12T13:52:45.455711+00:00", "ok": true, "problems": [], "archive": "birka-20261212T135245Z.dump.age", "bytes": 373121, "rows": 201, "drill": {"ok": true, "restore_seconds": 0.191, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T13:52:45.981345+00:00"}
{
  "started_at": "2026-12-12T13:52:45.455711+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T135245Z.dump.age",
  "bytes": 373121,
  "rows": 201,
  "drill": {
    "ok": true,
    "restore_seconds": 0.191,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T13:52:45.981345+00:00"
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
receipts|9
adjustments|0
supplier_returns|0
dispatched|0
orders|0
closes|0
suppliers|2
sales|0
```

**What the night holds: invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name;
SQL
```

```
Зоря 3000.00 OPEN
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-payments-1212d/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-payments-1212d/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**What the night holds: entries** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name, e.amount;
SQL
```

```

```

- held: the owner's computer holds birka-20261212T135245Z: «Зоря»'s invoice of 3 000, open, nothing paid; ['Зоря 3000.00 OPEN']

# Part 2. After the night: the owner records «Фортуна»'s invoice of 4 000; kept on the phones, never sent: Лариса pays all of «Фортуна»'s, Олена 1 000 of «Зоря»'s

- held: 15:52:49 kept: «Оплату ще не підтверджено» on both pages: [('Лариса', ['supplier-invoice-pending']), ('Олена', ['supplier-invoice-pending'])]

Лариса's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. ← Накладні Фортуна Магазин на Ринку · Лариса Ще не підтверджено Оплату ще не підтверджено Невідомо, чи записано оплату. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 15:52. Перевірити результат оплати Винні 4 000,00 грн Сплачено 0,00 грн з 4 000,00 грн Сума, грн Увесь залишок 4 000,00 грн 1 2 3 4 5 6 7 8 9 , 0 Сплатити 4 000,00 грн`

Олена's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. ← Накладні Зоря Магазин на Ринку · Олена Ще не підтверджено Оплату ще не підтверджено Невідомо, чи записано оплату. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 15:52. Перевірити результат оплати Винні 3 000,00 грн Сплачено 0,00 грн з 3 000,00 грн Сума, грн Увесь залишок 3 000,00 грн 1 2 3 4 5 6 7 8 9 , 0 Сума, грн: 1 000 Сплатити 1 000,00 грн`

**The entries now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name, e.amount;
SQL
```

```

```

**The invoices now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name;
SQL
```

```
Зоря 3000.00 OPEN
Фортуна 4000.00 OPEN
```

- DID NOT HOLD: the server holds both invoices, open, and neither payment

> **Finding:** the server holds both invoices, open, and neither payment


# Part 3. Going back whole on the same server to the night birka-20261212T135245Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261212T135245Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines: the lost invoice is the case)** — held (exit 0, 13.6 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-kept-payments-1212d/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-payments-1212d/server/srv/birka checkout 6b1642f   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-payments-1212d/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
# here, while the database can still be read: restoring for real's step 7, its first query, and step 8's
docker compose rm -sf db && docker volume rm birka-kept-check_db_data   # the database, and every row since the backup
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
# here, before the API starts: step 8's people, the sign-out first (restoring for real's step 6)
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready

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
6b1642f
0041_first_days_mark.py
0041_first_days_mark
```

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
receipts|9
adjustments|0
supplier_returns|0
dispatched|0
orders|0
closes|0
suppliers|2
sales|0
```

**Restored: invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name;
SQL
```

```
Зоря 3000.00 OPEN
```

**Restored: entries** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name, e.amount;
SQL
```

```

```

- held: the API runs `6b1642f`; the night's state: «Зоря»'s invoice alone, nothing paid

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Case S. Лариса's page back on the network: her payment on «Фортуна»'s invoice, made since

Лариса's page back on the network sent nothing by itself; «Перевірити результат оплати» pressed, as its words ask.

Лариса's page left open, back on the network: ['POST /api/v1/supplier-invoices/f70d3a25-7e8b-462c-86da-47f77c4f4f76/payments 404']; it says ['- heading "Фортуна" [level=1]', '- heading "Оплату ще не підтверджено" [level=3]', '- alert: "Оплату ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться."']; keeps ['supplier-invoice-pending']

Лариса's page: `← Накладні Фортуна Магазин на Ринку · Лариса Ще не підтверджено Оплату ще не підтверджено Невідомо, чи записано оплату. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 15:52. Перевірити результат оплати Оплату ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Винні 4 000,00 грн Сплачено 0,00 грн з 4 000,00 грн Сума, грн Увесь залишок 4 000,00 грн 1 2 3 4 5 6 7 8 9 , 0 Сплатити 4 000,00 грн`

**The entries after Лариса's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name, e.amount;
SQL
```

```

```

- held: her payment sent once, at her press, and refused (404, the invoice unknown): nothing recorded; sent ['POST /api/v1/supplier-invoices/f70d3a25-7e8b-462c-86da-47f77c4f4f76/payments 404']

- held: her phone keeps it and waits, «Оплату ще не підтверджено»; it says ['- heading "Фортуна" [level=1]', '- heading "Оплату ще не підтверджено" [level=3]', '- alert: "Оплату ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться."']

«Перевірити результат оплати» pressed three times more, as its words ask: [(['POST /api/v1/supplier-invoices/f70d3a25-7e8b-462c-86da-47f77c4f4f76/payments 404'], '- heading "Фортуна" [level=1] | - heading "Оплату ще не підтверджено" [level=3] | - alert: "Оплату ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться."'), (['POST /api/v1/supplier-invoices/f70d3a25-7e8b-462c-86da-47f77c4f4f76/payments 404'], '- heading "Фортуна" [level=1] | - heading "Оплату ще не підтверджено" [level=3] | - alert: "Оплату ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."'), (['POST /api/v1/supplier-invoices/f70d3a25-7e8b-462c-86da-47f77c4f4f76/payments 404'], '- heading "Фортуна" [level=1] | - heading "Оплату ще не підтверджено" [level=3] | - alert: "Оплату ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."')]

- held: each check asks again and is refused; by the third, «Зверніться до менеджера»; still kept

Лариса's sections while it waits: []

Лариса's page: `← Накладні Фортуна Магазин на Ринку · Лариса Ще не підтверджено Оплату ще не підтверджено Невідомо, чи записано оплату. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 15:52. Перевірити результат оплати Оплату ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі вона не запишеться. Зверніться до менеджера: нехай перевірить, чи записано. Винні 4 000,00 грн Сплачено 0,00 грн з 4 000,00 грн Сума, грн Увесь залишок 4 000,00 грн 1 2 3 4 5 6 7 8 9 , 0 Сплатити 4 000,00 грн`

# Case N. Олена's page back on the network: her 1 000 on «Зоря»'s invoice, held by the night

Олена's page back on the network sent nothing by itself; «Перевірити результат оплати» pressed, as its words ask.

Олена's page left open, back on the network: ['POST /api/v1/supplier-invoices/61a4afb3-6710-4b30-be85-eb4b68b8e479/payments 201']; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Оплату записано один раз" [level=3]']; keeps []

**The entries after Олена's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name, e.amount;
SQL
```

```
Зоря PAYMENT 1000.00
```

**«Зоря»'s invoice: owed** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT i.amount - coalesce(sum(e.amount), 0) FROM supplier_invoice i LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id JOIN supplier s ON s.id = i.supplier_id WHERE s.name = 'Зоря' GROUP BY i.amount;
SQL
```

```
2000.00
```

Олена's page: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Накладні Записати накладну Магазин на Ринку · Олена Оплату записано один раз Оплату 1 000,00 грн записано. Залишок 2 000,00 грн. Зрозуміло Винні зараз Усі Постачальник Усі постачальники Винні 2 000,00 грн · 1 накладна Зоря 2 000,00 грн 12.12 · Власниця · сплачено 1 000,00 грн з 3 000,00 грн накладна № 31 Сплатити Накладні магазинів, що не працюють`

The entries: ['Зоря PAYMENT 1000.00']; owed: 2000.00

- held: her payment sent once, at her press, and recorded once: 1 000 on «Зоря», 2 000 owed; «Оплату записано один раз»; her phone keeps nothing

The pages' console errors: {'larysa': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()'], 'olena': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the server holds both invoices, open, and neither payment
