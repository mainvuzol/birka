# Rehearsal: two suppliers' invoices kept on phones across going back whole, one on a supplier made since the night

One server at main, `1f6ef6f`; started 2026-12-12 13:26:14 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 3, the images, at `1f6ef6f`** — held (exit 0, 1.2 s)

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
1f6ef6f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1f6ef6f`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.0 s)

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
2026-12-12 11:26:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=3761daa4-88bc-4a8e-aae6-068aeaa5fea4 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-a6bb014ad332 Creating 
 Container birka-kept-check-api-run-a6bb014ad332 Created 
2026-12-12 11:26:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=e5257819-6764-4085-ba74-68dd0bb13a89 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-cedef26dfbd7 Creating 
 Container birka-kept-check-api-run-cedef26dfbd7 Created 
2026-12-12 11:26:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=352b9dea-f98d-4904-86a7-f7050894a944 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-eb92dd3d2160 Creating 
 Container birka-kept-check-api-run-eb92dd3d2160 Created 
2026-12-12 11:26:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=fb4bc3d9-b702-4402-bdd9-71582b7474b2 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-29603cd76d8c Creating 
 Container birka-kept-check-api-run-29603cd76d8c Created 
2026-12-12 11:26:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=3a86dd48-d928-4729-b99f-9f7528fdd725 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-9cb5cdb10799 Creating 
 Container birka-kept-check-api-run-9cb5cdb10799 Created 
2026-12-12 11:26:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=1a703f03-6858-4998-a889-9ab03f947694 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-0a5c68663c65 Creating 
 Container birka-kept-check-api-run-0a5c68663c65 Created 
2026-12-12 11:26:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=b67b847d-a0ab-4b32-91cb-2ed1a0feec29 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-eeb8a73bf752 Creating 
 Container birka-kept-check-api-run-eeb8a73bf752 Created 
2026-12-12 11:26:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=fef44e02-79ed-42f0-9768-5902b753292a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
0c882adc-0388-4664-86d2-5c6b1e432be0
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
 Container birka-kept-check-ops-run-b5cced3e4238 Creating 
 Container birka-kept-check-ops-run-b5cced3e4238 Created 
{"started_at": "2026-12-12T11:26:38.292520+00:00", "ok": true, "problems": [], "archive": "birka-20261212T112638Z.dump.age", "bytes": 372481, "rows": 197, "drill": {"ok": true, "restore_seconds": 0.186, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T11:26:38.776963+00:00"}
{
  "started_at": "2026-12-12T11:26:38.292520+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T112638Z.dump.age",
  "bytes": 372481,
  "rows": 197,
  "drill": {
    "ok": true,
    "restore_seconds": 0.186,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T11:26:38.776963+00:00"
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

- held: the owner's computer holds birka-20261212T112638Z: «Зоря», no «Фортуна», no invoice; suppliers ['Зоря']

# Part 2. After the night: the owner adds «Фортуна»; kept on the phones, never sent: Лариса's invoice of 4 000 on «Фортуна», Олена's of 3 000 on «Зоря»

- held: 13:26:42 kept: «Накладну ще не підтверджено» on both pages: [('Лариса', ['supplier-invoice-pending']), ('Олена', ['supplier-invoice-pending'])]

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

# Part 3. Going back whole on the same server to the night birka-20261212T112638Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261212T112638Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines: the lost supplier is the case)** — held (exit 0, 13.6 s)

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

**The invoices after Лариса's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || coalesce(i.note, '') FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY i.amount;
SQL
```

```

```

- held: her invoice sent once, at her press, and refused: nothing recorded; sent ['POST /api/v1/supplier-invoices 404']

- held: her phone lets it go and keeps nothing; it says only «Не вдалося виконати операцію. Спробуйте ще раз.», as a return to a supplier does: ['- alert: Не вдалося виконати операцію. Спробуйте ще раз.', '- heading "Нова накладна" [level=1]']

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
