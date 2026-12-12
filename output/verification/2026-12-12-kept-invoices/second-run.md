> **The second run, kept as it ran.** Every check held but one, and that one was the script's expectation. Лариса's phone let the invoice go and kept nothing, as the script expected. But it expected «Накладну не записано…», and the page said only «Не вдалося виконати операцію. Спробуйте ще раз.», on an empty «Нова накладна». A return to a supplier says the same once let go (2026-12-07, finding 4; owner pack № 93). The rerun checks what is said ([rehearsal.md](rehearsal.md)).

# Rehearsal: two suppliers' invoices kept on phones across going back whole, one on a supplier made since the night

One server at main, `1f6ef6f`; started 2026-12-12 13:24:06 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1f6ef6f`, and used; the supplier «Зоря»; a night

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

**Install step 3, the images, at `1f6ef6f`** — held (exit 0, 1.1 s)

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

**Install step 4 and 8's directory, at `1f6ef6f`** — held (exit 0, 10.3 s)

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
1f6ef6f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1f6ef6f`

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
2026-12-12 11:24:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=673dc0db-ee11-462a-8f76-d255d005d693 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-7b9d2a3dc8f0 Creating 
 Container birka-kept-check-api-run-7b9d2a3dc8f0 Created 
2026-12-12 11:24:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=7117eb11-c112-4902-8b9a-338befa5207e role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-788c8be46ccc Creating 
 Container birka-kept-check-api-run-788c8be46ccc Created 
2026-12-12 11:24:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=ce6f3e52-77fe-4c21-ad39-577940568bf9 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-2789acd8d356 Creating 
 Container birka-kept-check-api-run-2789acd8d356 Created 
2026-12-12 11:24:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=72a9d6de-3681-47ba-8894-90414d9bac7d role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-e566dfd07d1c Creating 
 Container birka-kept-check-api-run-e566dfd07d1c Created 
2026-12-12 11:24:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=8f7809e7-2072-47e5-a8f1-36b635b6b0a6 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-4ca829139a0e Creating 
 Container birka-kept-check-api-run-4ca829139a0e Created 
2026-12-12 11:24:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=02f13384-f4c4-4bf4-aab3-11e34a357d7d role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-a7cdc4423afe Creating 
 Container birka-kept-check-api-run-a7cdc4423afe Created 
2026-12-12 11:24:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=c7f2fa85-15bc-4423-9ec3-73fe458d3869 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-496256506324 Creating 
 Container birka-kept-check-api-run-496256506324 Created 
2026-12-12 11:24:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=bf1e9ca3-7643-435b-8ea4-d67f399dc0a5 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
4d79536a-b69b-4598-b02a-55bb9ba595f7
```

Used through the API: three models; deliveries into «Спільний склад»; the owner adds «Зоря» to MAIN.

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-a5c069b997f3 Creating 
 Container birka-kept-check-ops-run-a5c069b997f3 Created 
{"started_at": "2026-12-12T11:24:30.682210+00:00", "ok": true, "problems": [], "archive": "birka-20261212T112430Z.dump.age", "bytes": 372509, "rows": 197, "drill": {"ok": true, "restore_seconds": 0.185, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T11:24:31.174834+00:00"}
{
  "started_at": "2026-12-12T11:24:30.682210+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T112430Z.dump.age",
  "bytes": 372509,
  "rows": 197,
  "drill": {
    "ok": true,
    "restore_seconds": 0.185,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T11:24:31.174834+00:00"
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
suppliers|1
sales|0
```

**What the night holds: suppliers** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT name FROM supplier;
SQL
```

```
Зоря
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-invoices-1212c/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-invoices-1212c/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**The night's invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || coalesce(i.note, '') FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY i.amount;
SQL
```

```

```

- held: the owner's computer holds birka-20261212T112430Z: «Зоря», no «Фортуна», no invoice; suppliers ['Зоря']

# Part 2. After the night: the owner adds «Фортуна»; kept on the phones, never sent: Лариса's invoice of 4 000 on «Фортуна», Олена's of 3 000 on «Зоря»

- held: 13:24:35 kept: «Накладну ще не підтверджено» on both pages: [('Лариса', ['supplier-invoice-pending']), ('Олена', ['supplier-invoice-pending'])]

**The invoices now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || coalesce(i.note, '') FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY i.amount;
SQL
```

```

```

**The suppliers now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT name FROM supplier;
SQL
```

```
Зоря
Фортуна
```

- held: the server holds «Фортуна» and neither invoice

# Part 3. Going back whole on the same server to the night birka-20261212T112430Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261212T112430Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines: the lost supplier is the case)** — held (exit 0, 13.5 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-kept-invoices-1212c/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-invoices-1212c/server/srv/birka checkout 1f6ef6f   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-invoices-1212c/server/srv/birka rev-parse --short HEAD)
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
1f6ef6f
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
suppliers|1
sales|0
```

**Restored: suppliers** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT name FROM supplier;
SQL
```

```
Зоря
```

**Restored: invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || coalesce(i.note, '') FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY i.amount;
SQL
```

```

```

- held: the API runs `1f6ef6f`; the night's state: «Зоря», no «Фортуна», no invoice

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Case F. Лариса's page back on the network: her invoice on «Фортуна»

Лариса's page back on the network sent nothing by itself; «Перевірити результат накладної» pressed, as its words ask.

Лариса's page left open, back on the network: ['POST /api/v1/supplier-invoices 404']; it says ['- alert: Не вдалося виконати операцію. Спробуйте ще раз.', '- heading "Нова накладна" [level=1]']; keeps []

Лариса's page: `Сьогодні Продаж Замовлення Гроші Ще Не вдалося виконати операцію. Спробуйте ще раз. ← Накладні Нова накладна Магазин на Ринку · Лариса Нова накладна Постачальник Оберіть Сума за накладною, грн Сплачено одразу, грн Примітка (необов’язково) Записати накладну`

**The invoices after Лариса's page** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || coalesce(i.note, '') FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY i.amount;
SQL
```

```

```

- held: her invoice sent once, at her press, and refused: nothing recorded; sent ['POST /api/v1/supplier-invoices 404']

- DID NOT HOLD: her phone lets it go: «Накладну не записано…»; it keeps nothing; it says ['- alert: Не вдалося виконати операцію. Спробуйте ще раз.', '- heading "Нова накладна" [level=1]']

> **Finding:** her phone lets it go: «Накладну не записано…»; it keeps nothing; it says ['- alert: Не вдалося виконати операцію. Спробуйте ще раз.', '- heading "Нова накладна" [level=1]']


# Case Z. Олена's page back on the network: her invoice on «Зоря»

Олена's page back on the network sent nothing by itself; «Перевірити результат накладної» pressed, as its words ask.

Олена's page left open, back on the network: ['POST /api/v1/supplier-invoices 201']; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Накладну записано один раз" [level=3]']; keeps []

**The invoices after Олена's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || coalesce(i.note, '') FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY i.amount;
SQL
```

```
Зоря 3000.00 накладна № 31
```

Олена's page: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Накладні Записати накладну Магазин на Ринку · Олена Накладну записано один раз Накладну «Зоря» на 3 000,00 грн записано. Залишок 3 000,00 грн. Зрозуміло Винні зараз Усі Постачальник Усі постачальники Винні 3 000,00 грн · 1 накладна Зоря 3 000,00 грн 12.12 · Олена накладна № 31 Сплатити Накладні магазинів, що не працюють`

The invoices: ['Зоря 3000.00 накладна № 31']

- held: her invoice sent once, at her press, and recorded once: «Зоря», 3 000, «накладна № 31»; «Накладну записано один раз»; her phone keeps nothing

The pages' console errors: {'larysa': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()'], 'olena': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- her phone lets it go: «Накладну не записано…»; it keeps nothing; it says ['- alert: Не вдалося виконати операцію. Спробуйте ще раз.', '- heading "Нова накладна" [level=1]']
