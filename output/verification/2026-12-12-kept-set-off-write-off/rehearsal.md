# Rehearsal: a set-off and a write-off kept on phones across going back whole, each on an invoice made since the night

One server at main, `8ed6994`; started 2026-12-12 18:40:11 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `8ed6994`, and used; two of «Лоран шоколад» L returned to «Зоря»; a night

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

**Install step 3, the images, at `8ed6994`** — held (exit 0, 1.4 s)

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

**Install step 4 and 8's directory, at `8ed6994`** — held (exit 0, 10.4 s)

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
8ed6994
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `8ed6994`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.3 s)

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
2026-12-12 16:40:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=7d4f5ad2-009d-45fe-a58a-fb5449b017da role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-fb1e764a5c6d Creating 
 Container birka-kept-check-api-run-fb1e764a5c6d Created 
2026-12-12 16:40:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=2315aa6e-e487-455f-be2f-bf373a7c1351 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-2664cec0e0a5 Creating 
 Container birka-kept-check-api-run-2664cec0e0a5 Created 
2026-12-12 16:40:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=6fecc56a-f078-496a-bb9d-1ca3be12dca1 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-2931c5037cf5 Creating 
 Container birka-kept-check-api-run-2931c5037cf5 Created 
2026-12-12 16:40:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=672d3988-63b2-4b8b-be6e-fed73b31421a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-9ffb0989e90b Creating 
 Container birka-kept-check-api-run-9ffb0989e90b Created 
2026-12-12 16:40:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=47122f46-cd85-44ce-8199-7280908a991e role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-cf6945e43ef8 Creating 
 Container birka-kept-check-api-run-cf6945e43ef8 Created 
2026-12-12 16:40:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=42895b47-b01d-46a8-a0c5-185f90f59336 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-393ad578c736 Creating 
 Container birka-kept-check-api-run-393ad578c736 Created 
2026-12-12 16:40:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=28b54d42-a85b-4830-8420-ff9fa30b4cc5 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-f9b961b46a19 Creating 
 Container birka-kept-check-api-run-f9b961b46a19 Created 
2026-12-12 16:40:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=d2014175-027b-466c-98ca-c7d229307466 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
05ae4dc7-5997-47de-9c48-ba8324f2c209
```

Used through the API: three models; deliveries into «Спільний склад»; the owner adds «Зоря» and «Фортуна» to MAIN, and returns two of «Лоран шоколад» L to «Зоря».

**The night (cron's command, by hand)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-0aad851859fc Creating 
 Container birka-kept-check-ops-run-0aad851859fc Created 
{"started_at": "2026-12-12T16:40:36.218565+00:00", "ok": true, "problems": [], "archive": "birka-20261212T164036Z.dump.age", "bytes": 373350, "rows": 203, "drill": {"ok": true, "restore_seconds": 0.188, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T16:40:36.712645+00:00"}
{
  "started_at": "2026-12-12T16:40:36.218565+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T164036Z.dump.age",
  "bytes": 373350,
  "rows": 203,
  "drill": {
    "ok": true,
    "restore_seconds": 0.188,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T16:40:36.712645+00:00"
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
supplier_returns|1
dispatched|0
orders|0
closes|0
suppliers|2
sales|0
```

**What the night holds: returns to suppliers** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || sum(l.quantity) FROM supplier_return r JOIN supplier s ON s.id = r.supplier_id JOIN supplier_return_line l ON l.supplier_return_id = r.id GROUP BY s.name ORDER BY s.name;
SQL
```

```
Зоря 2
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-set-off-1212e/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-set-off-1212e/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**What the night holds: invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name;
SQL
```

```

```

- held: the owner's computer holds birka-20261212T164036Z: the return of two to «Зоря», no invoice; ['Зоря 2']

# Part 2. After the night: the owner records «Зоря»'s invoice of 3 000 and «Фортуна»'s of 2 000; kept on the phones, never sent: Олена sets 1 000 of the return off against «Зоря»'s, the owner writes off «Фортуна»'s

- held: 18:40:43 kept: «Залік ще не підтверджено» on Олена's page, «Списання ще не підтверджено» on the owner's: [('Олена', ['supplier-invoice-pending']), ('Власниця', ['supplier-invoice-pending'])]

Олена's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Накладні Зоря Магазин на Ринку · Олена Ще не підтверджено Залік ще не підтверджено Невідомо, чи записано залік. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 18:40. Перевірити результат заліку Записано 12.12, 18:40 · Власниця · накладна № 41 Винні 3 000,00 грн Сплачено 0,00 грн з 3 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

The owner's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Накладні Фортуна Магазин на Ринку · Власниця Змінити магазин Ще не підтверджено Списання ще не підтверджено Невідомо, чи записано списання. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 18:40. Перевірити результат списання Записано 12.12, 18:40 · Власниця · накладна № 42 Винні 2 000,00 грн Сплачено 0,00 грн з 2 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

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
Фортуна 2000.00 OPEN
```

- held: the server holds both invoices, open, and neither the set-off nor the write-off

# Part 3. Going back whole on the same server to the night birka-20261212T164036Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261212T164036Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines: the lost invoices are the case)** — held (exit 0, 14.3 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-kept-set-off-1212e/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-set-off-1212e/server/srv/birka checkout 8ed6994   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-set-off-1212e/server/srv/birka rev-parse --short HEAD)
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
8ed6994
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
supplier_returns|1
dispatched|0
orders|0
closes|0
suppliers|2
sales|0
```

**Restored: returns to suppliers** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || sum(l.quantity) FROM supplier_return r JOIN supplier s ON s.id = r.supplier_id JOIN supplier_return_line l ON l.supplier_return_id = r.id GROUP BY s.name ORDER BY s.name;
SQL
```

```
Зоря 2
```

**Restored: invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name;
SQL
```

```

```

**Restored: entries** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name, e.amount;
SQL
```

```

```

- held: the API runs `8ed6994`; the night's state: the return to «Зоря», no invoice

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Case S. Олена's page back on the network: her set-off on «Зоря»'s invoice, made since

Олена's page back on the network sent nothing by itself; «Перевірити результат заліку» pressed, as its words ask.

Олена's page left open, back on the network: ['POST /api/v1/supplier-invoices/86e36ee0-9162-47c4-853f-7f1fddbd7868/set-offs 404']; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Залік ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться."', '- heading "Історія" [level=3]']; keeps ['supplier-invoice-pending']

Олена's page: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Зоря Магазин на Ринку · Олена Ще не підтверджено Залік ще не підтверджено Невідомо, чи записано залік. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 18:40. Перевірити результат заліку Залік ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Записано 12.12, 18:40 · Власниця · накладна № 41 Винні 3 000,00 грн Сплачено 0,00 грн з 3 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

**The entries after Олена's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name, e.amount;
SQL
```

```

```

- held: her set-off sent once, at her press, and refused (404, the invoice unknown): nothing recorded; sent ['POST /api/v1/supplier-invoices/86e36ee0-9162-47c4-853f-7f1fddbd7868/set-offs 404']

- held: her phone keeps it and waits, «Залік ще не підтверджено»; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Залік ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться."']

Олена's sections while it waits, from «Гроші»: ['Сьогодні (недоступно)', 'Продаж (недоступно)', 'Замовлення (недоступно)', 'Гроші', 'Ще']

Her «Сьогодні»: `(«Сьогодні» cannot be pressed)`

- held: «← Гроші» leads out of «Накладні» while it waits; «Сьогодні» is read; still kept: ['Сьогодні (недоступно)', 'Продаж (недоступно)', 'Замовлення (недоступно)', 'Гроші', 'Ще']

# Case W. The owner's page back on the network: her write-off of «Фортуна»'s invoice, made since

Власниця's page back on the network sent nothing by itself; «Перевірити результат списання» pressed, as its words ask.

Власниця's page left open, back on the network: ['POST /api/v1/supplier-invoices/65edcb32-bf97-4c72-9fd1-313b02365b03/write-off 404']; it says ['- heading "Фортуна" [level=1]', '- heading "Списання ще не підтверджено" [level=3]', '- alert: "Списання ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться."', '- heading "Історія" [level=3]']; keeps ['supplier-invoice-pending']

The owner's page: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Фортуна Магазин на Ринку · Власниця Змінити магазин Ще не підтверджено Списання ще не підтверджено Невідомо, чи записано списання. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 18:40. Перевірити результат списання Списання ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Записано 12.12, 18:40 · Власниця · накладна № 42 Винні 2 000,00 грн Сплачено 0,00 грн з 2 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

**The entries after the owner's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name, e.amount;
SQL
```

```

```

- held: her write-off sent once, at her press, and refused (404, the invoice unknown): nothing recorded; sent ['POST /api/v1/supplier-invoices/65edcb32-bf97-4c72-9fd1-313b02365b03/write-off 404']

- held: her phone keeps it and waits, «Списання ще не підтверджено»; it says ['- heading "Фортуна" [level=1]', '- heading "Списання ще не підтверджено" [level=3]', '- alert: "Списання ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться."']

«Перевірити результат списання» pressed three times more, as its words ask: [(['POST /api/v1/supplier-invoices/65edcb32-bf97-4c72-9fd1-313b02365b03/write-off 404'], '- heading "Фортуна" [level=1] | - heading "Списання ще не підтверджено" [level=3] | - alert: "Списання ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться." | - heading "Історія" [level=3]'), (['POST /api/v1/supplier-invoices/65edcb32-bf97-4c72-9fd1-313b02365b03/write-off 404'], '- heading "Фортуна" [level=1] | - heading "Списання ще не підтверджено" [level=3] | - alert: "Списання ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - heading "Історія" [level=3]'), (['POST /api/v1/supplier-invoices/65edcb32-bf97-4c72-9fd1-313b02365b03/write-off 404'], '- heading "Фортуна" [level=1] | - heading "Списання ще не підтверджено" [level=3] | - alert: "Списання ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - heading "Історія" [level=3]')]

- held: each check asks again and is refused; still kept; the third says: - heading "Фортуна" [level=1] | - heading "Списання ще не підтверджено" [level=3] | - alert: "Списання ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - heading "Історія" [level=3]

The pages' console errors: {'olena': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()'], 'owner': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()']}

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
