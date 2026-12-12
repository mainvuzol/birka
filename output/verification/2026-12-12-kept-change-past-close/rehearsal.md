# Rehearsal: «Розмін» and a manager's expense on a past close, kept on phones across going back whole

One server at main, `6b1642f`; started 2026-12-12 15:56:35 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `6b1642f`, and used; MAIN's first count and a close, each moved a business day back; a night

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

**Install step 4 and 8's directory, at `6b1642f`** — held (exit 0, 10.4 s)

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
6b1642f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `6b1642f`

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
2026-12-12 13:56:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=f941218b-6376-4317-800d-ae501ae90edd role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b16f3fdf5c44 Creating 
 Container birka-kept-check-api-run-b16f3fdf5c44 Created 
2026-12-12 13:56:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=dccbca78-74a7-4dd2-a44c-e8ba318c8abc role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-7c9875e8e20a Creating 
 Container birka-kept-check-api-run-7c9875e8e20a Created 
2026-12-12 13:56:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=21628dc5-93d2-4788-8810-73ea806569ee role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-fc694dd3595f Creating 
 Container birka-kept-check-api-run-fc694dd3595f Created 
2026-12-12 13:56:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=b93f9b0c-0fdf-45d4-9a82-c51dd2af5e35 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-c84fd02a4347 Creating 
 Container birka-kept-check-api-run-c84fd02a4347 Created 
2026-12-12 13:56:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=5a288b6f-871c-40f8-b044-30a3e5f9f27a role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-26f7b61ef046 Creating 
 Container birka-kept-check-api-run-26f7b61ef046 Created 
2026-12-12 13:56:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=d6b43a59-83be-4a3e-ab3e-9480afcee862 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-e43a3b443998 Creating 
 Container birka-kept-check-api-run-e43a3b443998 Created 
2026-12-12 13:56:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=02b7d317-e2c1-4c35-aced-60a064a1c3b4 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-07c8a740af77 Creating 
 Container birka-kept-check-api-run-07c8a740af77 Created 
2026-12-12 13:56:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=35950260-7626-4a2f-a265-976eff07ee5e role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
3d1d2ad8-de73-43d8-95a3-ef9817b9def1
```

Used through the API: three models; deliveries into «Спільний склад».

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

**Staged: both moved one business day back again** — held (exit 0, 0.1 s)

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

**The close the night will hold: its day** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT to_char(business_day, 'DD.MM') FROM cash_close WHERE number = 2;
SQL
```

```
11.12
```

- held: 15:57 MAIN's first count by Оксана and a close by Віра, 300 each; the close's day now 11.12

**The night (cron's command, by hand)** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-0e08f41621ca Creating 
 Container birka-kept-check-ops-run-0e08f41621ca Created 
{"started_at": "2026-12-12T13:57:05.518977+00:00", "ok": true, "problems": [], "archive": "birka-20261212T135705Z.dump.age", "bytes": 373044, "rows": 199, "drill": {"ok": true, "restore_seconds": 0.199, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T13:57:06.030541+00:00"}
{
  "started_at": "2026-12-12T13:57:05.518977+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T135705Z.dump.age",
  "bytes": 373044,
  "rows": 199,
  "drill": {
    "ok": true,
    "restore_seconds": 0.199,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T13:57:06.030541+00:00"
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
closes|2
suppliers|0
sales|0
```

**What the night holds: closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'close ' || number || ' ' || to_char(business_day, 'DD.MM') || ' ' || is_opening FROM cash_close ORDER BY number;
SQL
```

```
close 1 10.12 true
close 2 11.12 false
```

**What the night holds: movements** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movement ' || m.kind || ' ' || m.amount || ' for ' || coalesce(c.number::text, '-') || ' moved ' || m.moved_to_close FROM cash_movement m LEFT JOIN cash_close c ON c.id = m.for_close_id ORDER BY m.amount;
SQL
```

```

```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-change-past-close-1212d/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-change-past-close-1212d/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261212T135705Z: two closes, no movement: ['close 1 10.12 true', 'close 2 11.12 false']

# Part 2. After the night: Олена's 200 «До закриття 11.12», kept; Оксана closes the day, 300; Лариса's «Розмін» of 500, kept

Олена's «Коли?» offered and chose: ['Після останнього закриття', 'До закриття 11.12', 'До закриття 10.12', '→ До закриття 11.12']

- held: Олена's «Коли?» is «До закриття 11.12»; Оксана's close of the day recorded

- held: 15:57:13 kept: «Видачу ще не підтверджено» and «Внесення ще не підтверджено» on the pages: [('Олена', ['cash-pending']), ('Лариса', ['cash-pending'])]

Олена's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Олена Каса відкрита · останнє закриття 11.12, 15:57 · Віра Сервер не відповідає. Касу зараз не закрити: сервер не відповідає. Перерахуйте гроші й запишіть суму для себе. Якщо сервер відповість сьогодні — спершу внесіть усе з паперу, потім закрийте касу; якщо ні — закриєте наступного вечора. Спробувати ще раз Видати з каси Ще не підтверджено Видачу ще не підтверджено Видача 200,00 грн · Витрати — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чека`

Лариса's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Лариса Сьогодні закрито о 15:57 · Оксана Сервер не відповідає. Касу зараз не закрити: сервер не відповідає. Перерахуйте гроші й запишіть суму для себе. Якщо сервер відповість сьогодні — спершу внесіть усе з паперу, потім закрийте касу; якщо ні — закриєте наступного вечора. Спробувати ще раз Внести в касу Ще не підтверджено Внесення ще не підтверджено Внесення 500,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 15`

**What the server holds of the drawer: closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'close ' || number || ' ' || to_char(business_day, 'DD.MM') || ' ' || is_opening FROM cash_close ORDER BY number;
SQL
```

```
close 1 10.12 true
close 2 11.12 false
close 3 12.12 false
```

**What the server holds of the drawer: movements** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movement ' || m.kind || ' ' || m.amount || ' for ' || coalesce(c.number::text, '-') || ' moved ' || m.moved_to_close FROM cash_movement m LEFT JOIN cash_close c ON c.id = m.for_close_id ORDER BY m.amount;
SQL
```

```

```

- held: the server holds three closes and neither movement: ['close 1 10.12 true', 'close 2 11.12 false', 'close 3 12.12 false']

# Part 3. Going back whole on the same server to the night birka-20261212T135705Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261212T135705Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing listed at its `# here` lines: the lost close is the case)** — held (exit 0, 13.9 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-kept-change-past-close-1212d/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-change-past-close-1212d/server/srv/birka checkout 6b1642f   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-change-past-close-1212d/server/srv/birka rev-parse --short HEAD)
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
receipts|9
adjustments|0
supplier_returns|0
dispatched|0
orders|0
closes|2
suppliers|0
sales|0
```

**Restored: closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'close ' || number || ' ' || to_char(business_day, 'DD.MM') || ' ' || is_opening FROM cash_close ORDER BY number;
SQL
```

```
close 1 10.12 true
close 2 11.12 false
```

**Restored: movements** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movement ' || m.kind || ' ' || m.amount || ' for ' || coalesce(c.number::text, '-') || ' moved ' || m.moved_to_close FROM cash_movement m LEFT JOIN cash_close c ON c.id = m.for_close_id ORDER BY m.amount;
SQL
```

```

```

- held: the API runs `6b1642f`; the night's state: two closes, no movement; Оксана's close of the day gone

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Case R. Лариса's page back on the network: her «Розмін», typed after the close going back lost

Лариса's page left open, back on the network: ['POST /api/v1/cash/movements 404']; it says ['- heading "Каса" [level=1]', '- heading "Внести в касу" [level=2]', '- heading "Внесення ще не підтверджено" [level=3]', '- alert: "Внесення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть."']; keeps ['cash-pending']

Лариса's page: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Лариса Каса відкрита · останнє закриття 11.12, 15:57 · Віра Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закриття й різниці Внести в касу Ще не підтверджено Внесення ще не підтверджено Внесення 500,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 15:57. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевірити внесення Внесення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть. Сума, грн 1 2 3 4 5 6 7 8 9 , 0 Сума, грн: 500 Примітка (необов’язково) Без імен і телефонів покупців. Коли? Після останнього закриття До закри`

**After Лариса's page: closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'close ' || number || ' ' || to_char(business_day, 'DD.MM') || ' ' || is_opening FROM cash_close ORDER BY number;
SQL
```

```
close 1 10.12 true
close 2 11.12 false
```

**After Лариса's page: movements** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movement ' || m.kind || ' ' || m.amount || ' for ' || coalesce(c.number::text, '-') || ' moved ' || m.moved_to_close FROM cash_movement m LEFT JOIN cash_close c ON c.id = m.for_close_id ORDER BY m.amount;
SQL
```

```

```

- held: her «Розмін» sent and refused (404, the close it names unknown): nothing recorded; sent ['POST /api/v1/cash/movements 404']

- held: her phone keeps it and waits, «Внесення ще не підтверджено», as owner pack № 93's (а) says; it says ['- heading "Каса" [level=1]', '- heading "Внести в касу" [level=2]', '- heading "Внесення ще не підтверджено" [level=3]']

«Перевірити внесення» pressed three times, as its words ask: [(['POST /api/v1/cash/movements 404'], '- heading "Каса" [level=1] | - heading "Внести в касу" [level=2] | - heading "Внесення ще не підтверджено" [level=3] | - alert: "Внесення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть."'), (['POST /api/v1/cash/movements 404'], '- heading "Каса" [level=1] | - heading "Внести в касу" [level=2] | - heading "Внесення ще не підтверджено" [level=3] | - alert: "Внесення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть. Зверніться до менеджера: нехай перевірить, чи записано."'), (['POST /api/v1/cash/movements 404'], '- heading "Каса" [level=1] | - heading "Внести в касу" [level=2] | - heading "Внесення ще не підтверджено" [level=3] | - alert: "Внесення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть. Зверніться до менеджера: нехай перевірить, чи записано."')]

- held: each check asks again and is refused; by the third, «Зверніться до менеджера»; still kept

Лариса's sections while it waits: ['Сьогодні (недоступно)', 'Продаж (недоступно)', 'Замовлення (недоступно)', 'Гроші', 'Ще']

Лариса's page: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Лариса Каса відкрита · останнє закриття 11.12, 15:57 · Віра Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закриття й різниці Внести в касу Ще не підтверджено Внесення ще не підтверджено Внесення 500,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 15:57. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевірити внесення Внесення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі цю операцію не запишуть. Зверніться до менеджера: нехай перевірить, чи записано. Сума, грн 1 2 3 4 5 6 7 8 9 , 0 Сума, грн: 500 Примітка (необов’язково) Без імен і теле`

# Case P. Олена's page back on the network: her 200 «До закриття 11.12»

Олена's page left open, back on the network: ['POST /api/v1/cash/movements 201']; it says ['- heading "Каса" [level=1]', '- status: "Видачу записано один раз: Витрати, 200,00 грн — до закриття 11.12."', '- heading "Видано й внесено після закриття" [level=3]']; keeps []

**After Олена's page: closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'close ' || number || ' ' || to_char(business_day, 'DD.MM') || ' ' || is_opening FROM cash_close ORDER BY number;
SQL
```

```
close 1 10.12 true
close 2 11.12 false
```

**After Олена's page: movements** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movement ' || m.kind || ' ' || m.amount || ' for ' || coalesce(c.number::text, '-') || ' moved ' || m.moved_to_close FROM cash_movement m LEFT JOIN cash_close c ON c.id = m.for_close_id ORDER BY m.amount;
SQL
```

```
movement EXPENSES 200.00 for 2 moved false
```

Олена's page: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Олена Каса відкрита · останнє закриття 11.12, 15:57 · Віра Видачу записано один раз: Витрати, 200,00 грн — до закриття 11.12. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закриття й різниці ВИДАНО Й ВНЕСЕНО ПІСЛЯ ЗАКРИТТЯ 15:57 Витрати · фарба для вітрини Олена · до закриття 11.12 −200,00 грн`

The drawer: ['close 1 10.12 true', 'close 2 11.12 false', 'movement EXPENSES 200.00 for 2 moved false']

- held: her expense sent once and recorded once: «Витрати», 200, against the night's close; her phone keeps nothing

- held: it says «Видачу записано один раз: Витрати, 200,00 грн — до закриття 11.12.»

The pages' console errors: {'oksana': [], 'vira': [], 'olena': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'larysa': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()']}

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
