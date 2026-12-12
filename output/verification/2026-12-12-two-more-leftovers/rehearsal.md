# Rehearsal: two more leftovers kept across going back whole — an order's return from two warehouses, and an invoice with a part paid at once on a supplier made since

One server at main, `8ed6994`; started 2026-12-12 18:45:30 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `8ed6994`, and used; order E of SECOND from two warehouses, sent; «Зоря»; a night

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

**Install step 3, the images, at `8ed6994`** — held (exit 0, 1.1 s)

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
8ed6994
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `8ed6994`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.4 s)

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
2026-12-12 16:45:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=f5ff563c-0669-40d9-b0c0-0ae65f200c32 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-10559d21d12d Creating 
 Container birka-kept-check-api-run-10559d21d12d Created 
2026-12-12 16:45:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=0a60bc27-61f7-427e-983c-8c00b1d09a3d role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-9a797b2f8054 Creating 
 Container birka-kept-check-api-run-9a797b2f8054 Created 
2026-12-12 16:45:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=b4bc6581-a0e3-4049-b692-3847cf4b58c6 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-1e37ea085979 Creating 
 Container birka-kept-check-api-run-1e37ea085979 Created 
2026-12-12 16:45:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=6cd62fd7-a7f6-4fec-9863-f632c0364ee8 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-87abd5d97852 Creating 
 Container birka-kept-check-api-run-87abd5d97852 Created 
2026-12-12 16:45:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=92642c43-922d-4bc0-824f-0f7cba3ad150 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-1b54b73ba0c6 Creating 
 Container birka-kept-check-api-run-1b54b73ba0c6 Created 
2026-12-12 16:45:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=c79fdaf5-37e8-4d80-aa64-7107573aa1d3 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-e5cb81ee7568 Creating 
 Container birka-kept-check-api-run-e5cb81ee7568 Created 
2026-12-12 16:45:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=7db5c7ed-1806-4d61-9855-286962a2f92a role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-e1c7f098a7d0 Creating 
 Container birka-kept-check-api-run-e1c7f098a7d0 Created 
2026-12-12 16:45:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=4ffa2d14-4daa-46a4-b644-3d77cb8ce7a9 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
e6d57e58-0811-4535-9854-cba721e20db8
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-645a99d49776 Creating 
 Container birka-kept-check-api-run-645a99d49776 Created 
2026-12-12 16:45:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=b3efefbf-33cf-43a8-a97e-941361b746db role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 50 into «Власний склад другого магазину», makes order E of SECOND, a Марсель 48 from «Спільний склад» and a Марсель 50 from «Власний склад другого магазину», and sends it; the owner adds «Зоря» to MAIN.

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-d2b8e79f3ec7 Creating 
 Container birka-kept-check-ops-run-d2b8e79f3ec7 Created 
{"started_at": "2026-12-12T16:45:55.637012+00:00", "ok": true, "problems": [], "archive": "birka-20261212T164555Z.dump.age", "bytes": 375972, "rows": 217, "drill": {"ok": true, "restore_seconds": 0.192, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T16:45:56.138849+00:00"}
{
  "started_at": "2026-12-12T16:45:55.637012+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T164555Z.dump.age",
  "bytes": 375972,
  "rows": 217,
  "drill": {
    "ok": true,
    "restore_seconds": 0.192,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T16:45:56.138849+00:00"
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
receipts|10
adjustments|0
supplier_returns|0
dispatched|1
orders|1
closes|0
suppliers|1
sales|0
```

**Марсель 48 in «Спільний склад» at night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '5d3fdf20-b92b-4d8f-8844-c227c6cdedc8' AND size_id = 'e2cae13f-51f6-4402-a842-3476715cd4a5';
SQL
```

```
3
```

**Марсель 50 in «Власний склад другого магазину» at night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = 'e6d57e58-0811-4535-9854-cba721e20db8' AND size_id = 'ae14197a-7a26-4485-aba7-6e3be2658a2a';
SQL
```

```
1
```

**Order E's status** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '69a4715b-9e6c-4353-98bb-9a1510395e68';
SQL
```

```
DISPATCHED
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-two-more-leftovers-1212e/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-two-more-leftovers-1212e/owners-computer/birka-backups sh infra/pull-backups.sh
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

- held: the owner's computer holds birka-20261212T164555Z: order E sent (DISPATCHED); Марсель 48 in «Спільний склад» 3, Марсель 50 in «Власний склад другого магазину» 1; «Зоря», no invoice

# Part 2. After the night: the owner adds «Фортуна»; kept on the phones, never sent: Тетяна's return of order E, Лариса's invoice of 4 000 on «Фортуна» with 1 000 paid at once

- held: 18:46:02 kept: «Операцію «Прийняти повернення» ще не підтверджено» on Тетяна's page, «Накладну ще не підтверджено» on Лариса's: [('Тетяна', ['pending']), ('Лариса', ['supplier-invoice-pending'])]

Тетяна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. ← Замовлення Товар повернувся на склад Магазин у ТЦ · Марсель чорний чорний · 50 + ще 1 Ще не підтверджено Операцію «Прийняти повернення» ще не підтверджено Марсель чорний чорний · 50 + ще 1 · Нова пошта — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 18:46. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевіряємо кожні 20 с Перевірити результат замовлення Повернеться на склад «Власний склад другого магазину»: Марсель чорний чорний · 50 Повернеться на с`

Лариса's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Накладні Нова накладна Магазин на Ринку · Лариса Ще не підтверджено Накладну ще не підтверджено Невідомо, чи записано накладну. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 18:46. Перевірити результат накладної Нова накладна Постачальник Фортуна · 0671234568 Сума за накладною, грн Сплачено одразу, грн Примітка (необов’язково) Записати накладну`

**Order E's status** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '69a4715b-9e6c-4353-98bb-9a1510395e68';
SQL
```

```
DISPATCHED
```

**The invoices now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status || ' paid ' || coalesce(sum(e.amount), 0) || ' entries ' || count(e.id) FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id GROUP BY s.name, i.id ORDER BY s.name;
SQL
```

```

```

- held: the server holds neither: order E still sent, no invoice

# Part 3. Going back whole on the same server to the night birka-20261212T164555Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261212T164555Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines: the lost supplier is the case)** — held (exit 0, 13.9 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-two-more-leftovers-1212e/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-two-more-leftovers-1212e/server/srv/birka checkout 8ed6994   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-two-more-leftovers-1212e/server/srv/birka rev-parse --short HEAD)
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
receipts|10
adjustments|0
supplier_returns|0
dispatched|1
orders|1
closes|0
suppliers|1
sales|0
```

**Order E's status** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '69a4715b-9e6c-4353-98bb-9a1510395e68';
SQL
```

```
DISPATCHED
```

**Restored: invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status || ' paid ' || coalesce(sum(e.amount), 0) || ' entries ' || count(e.id) FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id GROUP BY s.name, i.id ORDER BY s.name;
SQL
```

```

```

- held: the API runs `8ed6994`; the night's state: order E sent, no «Фортуна», no invoice

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Case R. Тетяна's page back on the network: her return of order E

Тетяна's page left open, back on the network: ['POST /api/v1/orders/69a4715b-9e6c-4353-98bb-9a1510395e68/return 200']; it says ['- heading "Марсель чорний чорний · 50 + ще 1" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

**Марсель 48 in «Спільний склад» after** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '5d3fdf20-b92b-4d8f-8844-c227c6cdedc8' AND size_id = 'e2cae13f-51f6-4402-a842-3476715cd4a5';
SQL
```

```
4
```

**Марсель 50 in «Власний склад другого магазину» after** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = 'e6d57e58-0811-4535-9854-cba721e20db8' AND size_id = 'ae14197a-7a26-4485-aba7-6e3be2658a2a';
SQL
```

```
2
```

**The return's reason, as the server keeps it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT after->>'reason' FROM audit_log WHERE action = 'order.return' AND entity_id = '69a4715b-9e6c-4353-98bb-9a1510395e68';
SQL
```

```
Клієнт відмовився на пошті: обидва не підійшли
```

Тетяна's page: `Продаж Замовлення Каса Ще ← До замовлень Марсель чорний чорний · 50 + ще 1 Магазин у ТЦ · Тетяна · замовлено 12.12 · № 69a4715b Операцію «Прийняти повернення» записано один раз До відправлення 12.12 Відправлено Прибув на пошту Клієнт забрав Повернено на склад У ПОСИЛЦІ Марсель чорний чорний · 50 склад «Власний склад другого магазину» 2 500,00 грн Марсель чорний чорний · 48 склад «Спільний склад» 2 400,00 грн Разом 4 900,00 грн ДОСТАВКА Нова пошта · ТТН ще немає Історія доставки`

The reason kept: «Клієнт відмовився на пошті: обидва не підійшли»; Марсель 48 in «Спільний склад» 3 → 4; Марсель 50 in «Власний склад другого магазину» 1 → 2

**Order E's status** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '69a4715b-9e6c-4353-98bb-9a1510395e68';
SQL
```

```
RETURNED
```

**Order E's status** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '69a4715b-9e6c-4353-98bb-9a1510395e68';
SQL
```

```
RETURNED
```

- held: her return sent once and recorded: order E RETURNED; the 48 back in «Спільний склад», the 50 back in «Власний склад другого магазину», each where it was sent from; her reason kept as she wrote it; her phone keeps nothing

# Case P. Лариса's page back on the network: her invoice on «Фортуна», 1 000 paid at once

Лариса's page back on the network sent nothing by itself; «Перевірити результат накладної» pressed, as its words ask.

Лариса's page left open, back on the network: ['POST /api/v1/supplier-invoices 404']; it says ['- alert: Не вдалося виконати операцію. Спробуйте ще раз.', '- heading "Нова накладна" [level=1]']; keeps []

Лариса's page: `Сьогодні Продаж Замовлення Гроші Ще Не вдалося виконати операцію. Спробуйте ще раз. ← Накладні Нова накладна Магазин на Ринку · Лариса Нова накладна Постачальник Оберіть Сума за накладною, грн Сплачено одразу, грн Примітка (необов’язково) Записати накладну`

**The invoices after Лариса's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status || ' paid ' || coalesce(sum(e.amount), 0) || ' entries ' || count(e.id) FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id GROUP BY s.name, i.id ORDER BY s.name;
SQL
```

```

```

- held: her invoice sent once, at her press, and refused: nothing recorded, nor its 1 000; sent ['POST /api/v1/supplier-invoices 404']

- held: her phone lets it go and keeps nothing, as with nothing paid; it says ['- alert: Не вдалося виконати операцію. Спробуйте ще раз.', '- heading "Нова накладна" [level=1]']; of the 1 000: nothing

The pages' console errors: {'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'larysa': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()']}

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
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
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
