# Rehearsal: a stock correction on a model made since the backup, and an expense, kept on phones across going back whole

One server at main, `80c8430`; started 2026-12-12 11:17:44 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `80c8430`, and used; MAIN's first count; a night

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

**Install step 3, the images, at `80c8430`** — held (exit 0, 1.1 s)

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

**Install step 4 and 8's directory, at `80c8430`** — held (exit 0, 10.4 s)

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
80c8430
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `80c8430`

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
2026-12-12 09:18:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=0f750369-9a45-4a07-bb23-74d20817aec9 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-219efb94135d Creating 
 Container birka-kept-check-api-run-219efb94135d Created 
2026-12-12 09:18:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=9f42e41f-6478-426d-be87-491f1d08ab65 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-12d2459845ec Creating 
 Container birka-kept-check-api-run-12d2459845ec Created 
2026-12-12 09:18:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=6fcc6542-69ca-4cb9-bcd8-238877eb1a0c role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-da1bcb258db0 Creating 
 Container birka-kept-check-api-run-da1bcb258db0 Created 
2026-12-12 09:18:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=d0f4b9ed-94e4-4e3a-8b1c-c1ab66fadb4a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-3632ba5aaeb1 Creating 
 Container birka-kept-check-api-run-3632ba5aaeb1 Created 
2026-12-12 09:18:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=911c6989-9f10-406d-b2ec-f4171843516d role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-46ed97c9539d Creating 
 Container birka-kept-check-api-run-46ed97c9539d Created 
2026-12-12 09:18:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=0409dfe2-85b3-4936-9791-6990526c7c0e role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-af30b699ecc8 Creating 
 Container birka-kept-check-api-run-af30b699ecc8 Created 
2026-12-12 09:18:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=ab62eb79-f0f1-4ce9-9a99-5e1227db02f6 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-562fd5e3c598 Creating 
 Container birka-kept-check-api-run-562fd5e3c598 Created 
2026-12-12 09:18:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=fe965a8b-fb5f-4f00-8a11-a2e16e130839 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
8f91faea-47ea-48f5-a54f-9e74e420b9b5
```

Used through the API: three models; deliveries into «Спільний склад».

- held: 11:18 MAIN's first count: 300, by Оксана

**The night (cron's command, by hand)** — held (exit 0, 2.6 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-cffbe3a9e703 Creating 
 Container birka-kept-check-ops-run-cffbe3a9e703 Created 
{"started_at": "2026-12-12T09:18:13.137700+00:00", "ok": true, "problems": [], "archive": "birka-20261212T091813Z.dump.age", "bytes": 372785, "rows": 197, "drill": {"ok": true, "restore_seconds": 0.201, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T09:18:13.687625+00:00"}
{
  "started_at": "2026-12-12T09:18:13.137700+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T091813Z.dump.age",
  "bytes": 372785,
  "rows": 197,
  "drill": {
    "ok": true,
    "restore_seconds": 0.201,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T09:18:13.687625+00:00"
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
closes|1
suppliers|0
sales|0
```

**What the night holds: the drawer's movements, «Бернар»** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'bernard', count(*) FROM canonical_concept WHERE name LIKE 'Бернар%';
SQL
```

```
movements|0
bernard|0
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-correction-expense-1212/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-correction-expense-1212/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261212T091813Z: MAIN's first count; no movement of the drawer; no «Бернар»

# Part 2. After the night: the owner makes «Бернар сірий» and receives three of 50; kept on the phones, never sent: Лариса's correction of it, one «Втрачено»; Ніна's 150 for «Витрати»

**What the server holds after the owner's model** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'bernard', count(*) FROM canonical_concept WHERE name LIKE 'Бернар%';
SQL
```

```
movements|0
bernard|1
```

- held: 11:18:17 «Бернар сірий» 50 holds 3 on the server; kept: «Коригування ще не підтверджено» and «Видачу ще не підтверджено» on the pages: [('Лариса', ['adjustment-pending']), ('Ніна', ['cash-pending'])]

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
receipts|10
adjustments|0
supplier_returns|0
dispatched|0
orders|0
closes|1
suppliers|0
sales|0
```

**The drawer's movements now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'bernard', count(*) FROM canonical_concept WHERE name LIKE 'Бернар%';
SQL
```

```
movements|0
bernard|1
```

- held: the server holds neither: one delivery more than the night, no movement of the drawer

# Part 3. Going back whole on the same server to the night birka-20261212T091813Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261212T091813Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines: the lost model is the case)** — held (exit 0, 13.9 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-kept-correction-expense-1212/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-correction-expense-1212/server/srv/birka checkout 80c8430   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-correction-expense-1212/server/srv/birka rev-parse --short HEAD)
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
closes|1
suppliers|0
sales|0
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
80c8430
0041_first_days_mark.py
0041_first_days_mark
```

**Restored: the drawer's movements, «Бернар»** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'bernard', count(*) FROM canonical_concept WHERE name LIKE 'Бернар%';
SQL
```

```
movements|0
bernard|0
```

- held: the API runs `80c8430`; the night's state: no «Бернар», no movement

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Case P. Лариса's page back on the network

Лариса's page left open, back on the network: ['POST /api/v1/inventory/adjustments 404']; it says ['- alert: Коригування не записано. Не вдалося виконати операцію. Спробуйте ще раз.', '- heading "Бернар сірий сірий" [level=1]']; keeps []

**What the server holds after Лариса's page** — held (exit 0, 0.1 s)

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
closes|1
suppliers|0
sales|0
```

Лариса's page: `Сьогодні Продаж Замовлення Гроші Ще Коригування не записано. Не вдалося виконати операцію. Спробуйте ще раз. ← Продаж Магазин на Ринку · Лариса БЕРНАР СІРИЙ СІРИЙ Змінити ціну Зараз цієї моделі немає на складах магазину. Прийшов товар`

**«Бернар» after** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'bernard', count(*) FROM canonical_concept WHERE name LIKE 'Бернар%';
SQL
```

```
movements|0
bernard|0
```

- held: her correction sent once and refused: the server records nothing, as the night left it

- held: her phone lets it go: «Коригування не записано…»; it keeps nothing

# Case Q. Ніна's page back on the network

Ніна's page left open, back on the network: ['POST /api/v1/cash/movements 201']; it says ['- heading "Каса" [level=1]', '- status: "Видачу записано один раз: Витрати, 150,00 грн."', '- heading "Видано й внесено після закриття" [level=3]']; keeps []

MAIN's movements, as the owner reads them: [('EXPENSES', 'OUT', '150.00', 'Пакети', 'Ніна')]

**The drawer's movements after** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'bernard', count(*) FROM canonical_concept WHERE name LIKE 'Бернар%';
SQL
```

```
movements|1
bernard|0
```

- held: her expense sent once and recorded once: 150 out for «Витрати», «Пакети», by Ніна; her phone keeps nothing

The pages' console errors: {'larysa': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()'], 'nina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'oksana': []}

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
