> **The third run, kept as it ran.** Its first ten checks held, case E's three among them: the expense refused (404) and kept, from the third check «Зверніться до менеджера». It then stopped on the script: it tapped «Продаж» on Ніна's page while the expense waits, and the tab is disabled: the kept expense holds every section of MAIN on her phone. The rerun reads the tabs instead ([rehearsal.md](rehearsal.md)).

# Rehearsal: an expense and a day's close, each kept after a close the night does not hold, across going back whole

One server at main, `1f6ef6f`; started 2026-12-12 13:17:32 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1f6ef6f`, and used; MAIN's first count, a day back; a night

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
2026-12-12 11:17:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=687defb3-8991-4353-8f8c-2a53c9eb37a1 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-20f3e4e50695 Creating 
 Container birka-kept-check-api-run-20f3e4e50695 Created 
2026-12-12 11:17:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=216b7355-c865-4034-a1a8-3df581d36a0c role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-d476cb554188 Creating 
 Container birka-kept-check-api-run-d476cb554188 Created 
2026-12-12 11:17:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=ed0d83ab-4648-44a1-ac19-531414b5ab98 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-e6cca8088395 Creating 
 Container birka-kept-check-api-run-e6cca8088395 Created 
2026-12-12 11:17:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=4d88733e-1520-42de-bc97-c30e26bbb4fe role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-5f2c982b9809 Creating 
 Container birka-kept-check-api-run-5f2c982b9809 Created 
2026-12-12 11:17:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=1305cd25-f86d-4d49-80c4-1e4c674bd089 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-220a7eb283c9 Creating 
 Container birka-kept-check-api-run-220a7eb283c9 Created 
2026-12-12 11:17:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=26f68f6b-34d8-4426-ad15-af0dba409f49 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-591403939996 Creating 
 Container birka-kept-check-api-run-591403939996 Created 
2026-12-12 11:17:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=b69f22b9-6327-4e27-85c5-cdceba28f67a role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-6451c9a57792 Creating 
 Container birka-kept-check-api-run-6451c9a57792 Created 
2026-12-12 11:17:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=180678f4-fe3c-4f3c-ae10-4183d1ca7fa1 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
d7894e52-0568-4f6a-bace-1216f795f8a2
```

Used through the API: three models; deliveries into «Спільний склад».

- held: 13:17 MAIN's first count: 300, by Оксана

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
1 2026-12-11 true 300.00
```

MAIN's closes now: `SET
UPDATE 1
1 2026-12-11 true 300.00`

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-53afd9107dd7 Creating 
 Container birka-kept-check-ops-run-53afd9107dd7 Created 
{"started_at": "2026-12-12T11:18:00.089645+00:00", "ok": true, "problems": [], "archive": "birka-20261212T111800Z.dump.age", "bytes": 372760, "rows": 197, "drill": {"ok": true, "restore_seconds": 0.19, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T11:18:00.586350+00:00"}
{
  "started_at": "2026-12-12T11:18:00.089645+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T111800Z.dump.age",
  "bytes": 372760,
  "rows": 197,
  "drill": {
    "ok": true,
    "restore_seconds": 0.19,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T11:18:00.586350+00:00"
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

**What the night holds: the drawer** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'closes', count(*) FROM cash_close;
SQL
```

```
movements|0
closes|1
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-expense-close-1212c/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-expense-close-1212c/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261212T111800Z: MAIN's first count, no movement of the drawer

# Part 2. After the night: Віра closes MAIN, 300; a day back; kept on the phones, never sent: Ніна's 150 for «Витрати», Оксана's close, 300

**Staged: both closes moved one business day back again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT number || ' ' || business_day || ' ' || is_opening || ' ' || counted FROM cash_close ORDER BY number;
SQL
```

```
SET
UPDATE 2
1 2026-12-10 true 300.00
2 2026-12-11 false 300.00
```

MAIN's closes now: `SET
UPDATE 2
1 2026-12-10 true 300.00
2 2026-12-11 false 300.00`

**The drawer after the second close** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'closes', count(*) FROM cash_close;
SQL
```

```
movements|0
closes|2
```

- held: 13:18 MAIN's second close: 300, by Віра; the server holds two closes

- held: 13:18:06 kept: «Видачу ще не підтверджено» and «Підрахунок ще не підтверджено» on the pages: [('Ніна', ['cash-pending']), ('Оксана', ['cash-pending'])]

**What the server holds of the drawer** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'closes', count(*) FROM cash_close;
SQL
```

```
movements|0
closes|2
```

- held: the server holds neither: two closes, no movement

# Part 3. Going back whole on the same server to the night birka-20261212T111800Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261212T111800Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines: the lost close is the case)** — held (exit 0, 13.4 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-kept-expense-close-1212c/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-expense-close-1212c/server/srv/birka checkout 1f6ef6f   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-expense-close-1212c/server/srv/birka rev-parse --short HEAD)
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
1f6ef6f
0041_first_days_mark.py
0041_first_days_mark
```

**Restored: the drawer** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'closes', count(*) FROM cash_close;
SQL
```

```
movements|0
closes|1
```

- held: the API runs `1f6ef6f`; the night's state: the first count alone, no movement

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Case E. Ніна's page back on the network

Ніна's page left open, back on the network: ['POST /api/v1/cash/movements 404']; it says ['- heading "Каса" [level=1]', '- heading "Видати з каси" [level=2]', '- heading "Видачу ще не підтверджено" [level=3]', '- alert: "Видачу ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть."']; keeps ['cash-pending']

Ніна's page: `Продаж Замовлення Каса Ще Каса Магазин на Ринку · Ніна Каса відкрита · останнє закриття 11.12, 13:17 · Оксана Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття Видати з каси Ще не підтверджено Видачу ще не підтверджено Видача 150,00 грн · Витрати — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 13:18. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевірити видачу Видачу ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть. Витрати Кур’єру постачальника Сума, грн 1 2 3 4 5 6 7 8 9 , 0 Сума, грн: 150 На що (необов’язково) Без імен і телефонів покупців. Видати 150,00 грн`

**The drawer after Ніна's page** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'closes', count(*) FROM cash_close;
SQL
```

```
movements|0
closes|1
```

- held: her expense sent once and refused (404, the close it names unknown): nothing recorded; sent ['POST /api/v1/cash/movements 404']

- held: her phone keeps it and waits in MAIN, as owner pack № 93's (а) says now: «Видачу ще не підтверджено»

«Перевірити видачу» pressed three times, as its words ask: [(['POST /api/v1/cash/movements 404'], '- heading "Каса" [level=1] | - heading "Видати з каси" [level=2] | - heading "Видачу ще не підтверджено" [level=3] | - alert: "Видачу ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть."'), (['POST /api/v1/cash/movements 404'], '- heading "Каса" [level=1] | - heading "Видати з каси" [level=2] | - heading "Видачу ще не підтверджено" [level=3] | - alert: "Видачу ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть. Зверніться до менеджера: нехай перевірить, чи записано."'), (['POST /api/v1/cash/movements 404'], '- heading "Каса" [level=1] | - heading "Видати з каси" [level=2] | - heading "Видачу ще не підтверджено" [level=3] | - alert: "Видачу ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть. Зверніться до менеджера: нехай перевірить, чи записано."')]

- held: each check asks again and is refused; from the third, «Зверніться до менеджера»; still kept

> **Finding:** the rehearsal stopped: RuntimeError('nina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole(\'navigation\', { name: \'Розділи\', exact: true }).getByRole(\'button\', { name: \'Продаж\', exact: true })\n    - locator resolved to <button disabled class="tab" type="button">…</button>\n  - attempting click action\n    2 × waiting for element to be visible, enabled and stable\n      - element is not enabled\n    - retrying click action\n    - waiting 20ms\n    2 × waiting for element to be visible, enabled and stable\n      - element is not enabled\n    - retrying click action\n      - waiting 100ms\n    29 × waiting for element to')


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
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('nina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole(\'navigation\', { name: \'Розділи\', exact: true }).getByRole(\'button\', { name: \'Продаж\', exact: true })\n    - locator resolved to <button disabled class="tab" type="button">…</button>\n  - attempting click action\n    2 × waiting for element to be visible, enabled and stable\n      - element is not enabled\n    - retrying click action\n    - waiting 20ms\n    2 × waiting for element to be visible, enabled and stable\n      - element is not enabled\n    - retrying click action\n      - waiting 100ms\n    29 × waiting for element to')
