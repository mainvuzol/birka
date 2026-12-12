> **Second run, kept as it ran.** Everything before case S's sections held: the set-off was kept, refused (404, the invoice unknown) and kept again. The run then stopped on the script: it tapped «Сьогодні», which is disabled on Олена's bar while her set-off waits. The third run reads the bar and opens «Сьогодні» only where it can be pressed. Nothing in the app was at fault.

# Rehearsal: a set-off and a write-off kept on phones across going back whole, each on an invoice made since the night

One server at main, `8ed6994`; started 2026-12-12 18:38:08 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.2 s)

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
2026-12-12 16:38:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=3845e4c0-641a-4105-a531-9e9800bb7ed1 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-c5a457da80c5 Creating 
 Container birka-kept-check-api-run-c5a457da80c5 Created 
2026-12-12 16:38:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=54285fbd-ba37-499c-b72b-2f3c8f22a780 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-394f6921b1ce Creating 
 Container birka-kept-check-api-run-394f6921b1ce Created 
2026-12-12 16:38:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=61bcb777-bceb-49d3-b2b9-c771fac01cd0 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-3b6ba4f6a1dd Creating 
 Container birka-kept-check-api-run-3b6ba4f6a1dd Created 
2026-12-12 16:38:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=e16484a9-5e61-4161-ae3b-c92bd2131ac9 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-6047158bb95a Creating 
 Container birka-kept-check-api-run-6047158bb95a Created 
2026-12-12 16:38:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=f6fee0af-e86c-4380-ae48-04c3e4d0161c role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e7ad261c667f Creating 
 Container birka-kept-check-api-run-e7ad261c667f Created 
2026-12-12 16:38:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=57a80ab6-77d5-43af-b351-e38868906989 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-028261cfd14e Creating 
 Container birka-kept-check-api-run-028261cfd14e Created 
2026-12-12 16:38:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=20b7bebd-fe00-4f52-9616-e8a2fc0c1b46 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-80d9d947479f Creating 
 Container birka-kept-check-api-run-80d9d947479f Created 
2026-12-12 16:38:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=4b8695af-b625-438f-bdb4-9522ac178637 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
1fe8d98d-4669-4613-b038-e0002b4e889a
```

Used through the API: three models; deliveries into «Спільний склад»; the owner adds «Зоря» and «Фортуна» to MAIN, and returns two of «Лоран шоколад» L to «Зоря».

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-d4e1d36657ff Creating 
 Container birka-kept-check-ops-run-d4e1d36657ff Created 
{"started_at": "2026-12-12T16:38:32.687648+00:00", "ok": true, "problems": [], "archive": "birka-20261212T163832Z.dump.age", "bytes": 373335, "rows": 203, "drill": {"ok": true, "restore_seconds": 0.19, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T16:38:33.183853+00:00"}
{
  "started_at": "2026-12-12T16:38:32.687648+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T163832Z.dump.age",
  "bytes": 373335,
  "rows": 203,
  "drill": {
    "ok": true,
    "restore_seconds": 0.19,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T16:38:33.183853+00:00"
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

- held: the owner's computer holds birka-20261212T163832Z: the return of two to «Зоря», no invoice; ['Зоря 2']

# Part 2. After the night: the owner records «Зоря»'s invoice of 3 000 and «Фортуна»'s of 2 000; kept on the phones, never sent: Олена sets 1 000 of the return off against «Зоря»'s, the owner writes off «Фортуна»'s

- held: 18:38:39 kept: «Залік ще не підтверджено» on Олена's page, «Списання ще не підтверджено» on the owner's: [('Олена', ['supplier-invoice-pending']), ('Власниця', ['supplier-invoice-pending'])]

Олена's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Накладні Зоря Магазин на Ринку · Олена Ще не підтверджено Залік ще не підтверджено Невідомо, чи записано залік. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 18:38. Перевірити результат заліку Записано 12.12, 18:38 · Власниця · накладна № 41 Винні 3 000,00 грн Сплачено 0,00 грн з 3 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

The owner's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Накладні Фортуна Магазин на Ринку · Власниця Змінити магазин Ще не підтверджено Списання ще не підтверджено Невідомо, чи записано списання. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 18:38. Перевірити результат списання Записано 12.12, 18:38 · Власниця · накладна № 42 Винні 2 000,00 грн Сплачено 0,00 грн з 2 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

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

# Part 3. Going back whole on the same server to the night birka-20261212T163832Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261212T163832Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines: the lost invoices are the case)** — held (exit 0, 14.1 s)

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

Олена's page left open, back on the network: ['POST /api/v1/supplier-invoices/267ef713-e7c6-4405-9735-b429e99cf6e5/set-offs 404']; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Залік ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться."', '- heading "Історія" [level=3]']; keeps ['supplier-invoice-pending']

Олена's page: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Зоря Магазин на Ринку · Олена Ще не підтверджено Залік ще не підтверджено Невідомо, чи записано залік. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 18:38. Перевірити результат заліку Залік ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Записано 12.12, 18:38 · Власниця · накладна № 41 Винні 3 000,00 грн Сплачено 0,00 грн з 3 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

**The entries after Олена's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name, e.amount;
SQL
```

```

```

- held: her set-off sent once, at her press, and refused (404, the invoice unknown): nothing recorded; sent ['POST /api/v1/supplier-invoices/267ef713-e7c6-4405-9735-b429e99cf6e5/set-offs 404']

- held: her phone keeps it and waits, «Залік ще не підтверджено»; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Залік ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться."']

> **Finding:** the rehearsal stopped: RuntimeError('olena click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole(\'navigation\', { name: \'Розділи\', exact: true }).getByRole(\'button\', { name: \'Сьогодні\', exact: true })\n    - locator resolved to <button disabled class="tab" type="button">…</button>\n  - attempting click action\n    2 × waiting for element to be visible, enabled and stable\n      - element is not enabled\n    - retrying click action\n    - waiting 20ms\n    2 × waiting for element to be visible, enabled and stable\n      - element is not enabled\n    - retrying click action\n      - waiting 100ms\n    29 × waiting for element ')


**Removed** — ran (exit 0, 1.2 s)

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
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('olena click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole(\'navigation\', { name: \'Розділи\', exact: true }).getByRole(\'button\', { name: \'Сьогодні\', exact: true })\n    - locator resolved to <button disabled class="tab" type="button">…</button>\n  - attempting click action\n    2 × waiting for element to be visible, enabled and stable\n      - element is not enabled\n    - retrying click action\n    - waiting 20ms\n    2 × waiting for element to be visible, enabled and stable\n      - element is not enabled\n    - retrying click action\n      - waiting 100ms\n    29 × waiting for element ')
