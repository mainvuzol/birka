# Rehearsal: «Завершити» after the app is opened again as a seller, and an invoice kept with something paid at once across going back whole

One server at main, `6b1642f`; started 2026-12-12 16:03:25 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `6b1642f`; SECOND's goods in its own warehouse; the owner adds «Зоря» to MAIN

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

**Install step 3, the images, at `6b1642f`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `6b1642f`** — held (exit 0, 10.3 s)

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
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.1 s)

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
2026-12-12 14:03:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=495ddfbc-9e64-4a5c-b909-819939732c7b role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-e9c7c713cf6f Creating 
 Container birka-kept-check-api-run-e9c7c713cf6f Created 
2026-12-12 14:03:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=608de981-9649-44c4-beab-d08edf11e915 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-78c02e88c44e Creating 
 Container birka-kept-check-api-run-78c02e88c44e Created 
2026-12-12 14:03:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=f9cecef3-deed-4db0-bebc-6e9c809aab06 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-33f989e6814a Creating 
 Container birka-kept-check-api-run-33f989e6814a Created 
2026-12-12 14:03:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=e665d260-8169-4a45-a8b6-ebb1e3c7e08e role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-6bc7b5ed1392 Creating 
 Container birka-kept-check-api-run-6bc7b5ed1392 Created 
2026-12-12 14:03:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=c9cbaa9b-319f-4fc3-9b0e-734f1acee7f8 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-6fcdedb33dc5 Creating 
 Container birka-kept-check-api-run-6fcdedb33dc5 Created 
2026-12-12 14:03:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=0fc432d0-3b3b-479c-9a39-305d3b2976b9 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-24dd552ddf24 Creating 
 Container birka-kept-check-api-run-24dd552ddf24 Created 
2026-12-12 14:03:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=b051e299-df82-40af-8b4e-da2c28bb8c93 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-1eceb3f10a71 Creating 
 Container birka-kept-check-api-run-1eceb3f10a71 Created 
2026-12-12 14:03:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=20e1d285-a4c5-4471-bb3e-7860e79ee3c5 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна" --approved-by 700000401
```

```
Container birka-kept-check-api-run-d9c7348f04a8 Creating 
 Container birka-kept-check-api-run-d9c7348f04a8 Created 
2026-12-12 14:03:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=1a41947d-c43c-4649-b301-88792991bc67 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
733b966c-9f54-41eb-a654-f4447135b0a6
```

**SECOND's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT sz.code || ':' || sum(b.quantity) FROM inventory b JOIN size sz ON sz.id = b.size_id JOIN stock_location l ON l.id = b.location_id WHERE l.code = 'BOOTSTRAP-CHILD' GROUP BY sz.code ORDER BY sz.code;
SQL
```

```
50:3
52:2
```

- held: Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «Власний склад другого магазину»: 50:3 52:2; the owner adds «Зоря» to MAIN

# Case F. Ліна begins a stocktake of SECOND's own warehouse and counts both positions; the owner makes her a seller; she opens the app again

Ліна's «Ще» as a manager: ['Сьогодні', 'Продаж', 'Замовлення', 'Гроші', 'Ще', 'Покупці ніхто не винен', 'Прийшов товар', 'Брак нічого не чекає', 'Інвентаризація', 'Товар і каталог перевірка, моделі, початкові залишки', 'Постачальникам', 'Позичене й під реалізацію', 'Вношу продаж з паперу']

**The stocktake's counts on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
2
```

**Stocktakes still open** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake WHERE finished_at IS NULL;
SQL
```

```
1
```

- held: 16:04:06 the stocktake begun on her page; both positions counted and recorded; «Інвентаризація» was in her «Ще»

**The owner's word: Ліна a seller of SECOND (a grant takes the old role away)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role SELLER --approved-by 700000401
```

```
Container birka-kept-check-api-run-5cfb73dc3cd9 Creating 
 Container birka-kept-check-api-run-5cfb73dc3cd9 Created 
2026-12-12 14:04:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=1a41947d-c43c-4649-b301-88792991bc67 role=SELLER
granted: 700000405 is SELLER in SECOND
```

Ліна's app opened again: `Продаж Замовлення Каса Ще Продаж Магазин у ТЦ · Ліна Продати Повернути Внесок Склад «Спільний склад» ще чекає початкових залишків: його товар продавайте на папері. Знайти модель Вношу продаж з паперу Марсель чорний чорний 50 Власний склад другого магазину 3 52 Власний склад другого магазину 2 Кошик порожній — знайдіть модель угорі.`; sent ['POST /api/v1/auth/telegram 200']

Ліна's «Ще» as a seller: ['Продаж', 'Замовлення', 'Каса', 'Ще', 'Покупці ніхто не винен', 'Прийшов товар', 'Брак нічого не чекає', 'Перевірка каталогу', 'Вношу продаж з паперу']

The screen: `Продаж Замовлення Каса Ще Ще ЛЮДИ Покупці ніхто не винен ТОВАР Прийшов товар Брак нічого не чекає Перевірка каталогу ЦЕЙ ТЕЛЕФОН Вношу продаж з паперу Ви увійшли як Ліна · сесія до 04:04`

- held: opened again as a seller, her «Ще» has no «Інвентаризація», and nothing on her screens offers «Завершити»

**Stocktakes still open** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake WHERE finished_at IS NULL;
SQL
```

```
1
```

**SECOND's own warehouse now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT sz.code || ':' || sum(b.quantity) FROM inventory b JOIN size sz ON sz.id = b.size_id JOIN stock_location l ON l.id = b.location_id WHERE l.code = 'BOOTSTRAP-CHILD' GROUP BY sz.code ORDER BY sz.code;
SQL
```

```
50:3
52:2
```

- held: the stocktake stays open on the server, its counts kept; the stock as it was

# Part 2. A night

**The night (cron's command, by hand)** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-f1a01ae9e84b Creating 
 Container birka-kept-check-ops-run-f1a01ae9e84b Created 
{"started_at": "2026-12-12T14:04:14.788689+00:00", "ok": true, "problems": [], "archive": "birka-20261212T140414Z.dump.age", "bytes": 367412, "rows": 152, "drill": {"ok": true, "restore_seconds": 0.191, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T14:04:15.286616+00:00"}
{
  "started_at": "2026-12-12T14:04:14.788689+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T140414Z.dump.age",
  "bytes": 367412,
  "rows": 152,
  "drill": {
    "ok": true,
    "restore_seconds": 0.191,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T14:04:15.286616+00:00"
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
receipts|1
adjustments|0
supplier_returns|0
dispatched|0
orders|0
closes|0
suppliers|1
sales|0
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-two-leftovers-1212d/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-two-leftovers-1212d/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**The night's invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status || ' paid ' || coalesce(sum(e.amount), 0) || ' entries ' || count(e.id) FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id GROUP BY s.name, i.id ORDER BY s.name;
SQL
```

```

```

- held: the owner's computer holds birka-20261212T140414Z: «Зоря», no invoice

# Case I. After the night, Олена records an invoice of 4 000 on «Зоря», 1 000 paid at once, with no network; going back whole

**The invoices now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status || ' paid ' || coalesce(sum(e.amount), 0) || ' entries ' || count(e.id) FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id GROUP BY s.name, i.id ORDER BY s.name;
SQL
```

```

```

- held: 16:04:17 kept: «Накладну ще не підтверджено» on Олена's page, ['supplier-invoice-pending']; the server holds no invoice

Олена's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Накладні Нова накладна Магазин на Ринку · Олена Ще не підтверджено Накладну ще не підтверджено Невідомо, чи записано накладну. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 16:04. Перевірити результат накладної Нова накладна Постачальник Зоря · 0671234569 Сума за накладною, грн Сплачено одразу, грн Примітка (необов’язково) Записати накладну`

- held: restoring for real's steps 1-2: `birka-20261212T140414Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines)** — held (exit 0, 13.6 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-two-leftovers-1212d/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-two-leftovers-1212d/server/srv/birka checkout 6b1642f   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-two-leftovers-1212d/server/srv/birka rev-parse --short HEAD)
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
receipts|1
adjustments|0
supplier_returns|0
dispatched|0
orders|0
closes|0
suppliers|1
sales|0
```

**Restored: invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status || ' paid ' || coalesce(sum(e.amount), 0) || ' entries ' || count(e.id) FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id GROUP BY s.name, i.id ORDER BY s.name;
SQL
```

```

```

- held: the API runs `6b1642f`; the night's state: «Зоря», no invoice

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

Олена's page back on the network sent nothing by itself; «Перевірити результат накладної» pressed, as its words ask.

Олена's page left open, back on the network: ['POST /api/v1/supplier-invoices 201']; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Накладну записано один раз" [level=3]']; keeps []

**The invoices after Олена's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status || ' paid ' || coalesce(sum(e.amount), 0) || ' entries ' || count(e.id) FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id GROUP BY s.name, i.id ORDER BY s.name;
SQL
```

```
Зоря 4000.00 OPEN paid 1000.00 entries 1
```

Олена's page: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Накладні Записати накладну Магазин на Ринку · Олена Накладну записано один раз Накладну «Зоря» на 4 000,00 грн записано. Залишок 3 000,00 грн. Зрозуміло Винні зараз Усі Постачальник Усі постачальники Винні 3 000,00 грн · 1 накладна Зоря 3 000,00 грн 12.12 · Олена · сплачено 1 000,00 грн з 4 000,00 грн накладна № 44 Сплатити Накладні магазинів, що не працюють`

The invoices: ['Зоря 4000.00 OPEN paid 1000.00 entries 1']

- held: her invoice sent once, at her press, and recorded once: 4 000 on «Зоря», its 1 000 paid at once with it, 3 000 owed; «Накладну записано один раз»; her phone keeps nothing

The pages' console errors: {'lina': [], 'olena': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
