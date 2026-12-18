# Rehearsal: two debts' payments, each taken at the other store while the selling one was blocked, of days before either store's first count, each fixed on «Інший день» at the drawer that took it

One server at main, `89f593f`; started 2026-12-18 23:17:30 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `89f593f`; Ліна, SECOND's manager; Олена Винна's debt at SECOND and Ірина Боржник's at MAIN; before any count, 300 of Олена Винна's taken at MAIN while SECOND is blocked, marked «Картка», and 400 of Ірина Боржник's at SECOND while MAIN is blocked, marked «Переказ»; then each store's first count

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

**Install step 3, the images, at `89f593f`** — held (exit 0, 8.3 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.0s done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `89f593f`** — held (exit 0, 10.5 s)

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
89f593f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `89f593f`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.9 s)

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
2026-12-18 21:17:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=b9a0d1c4-ff7a-4964-bfee-b9257d98a18d role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b9f8aa8a31f0 Creating 
 Container birka-kept-check-api-run-b9f8aa8a31f0 Created 
2026-12-18 21:17:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=a38f696c-46d2-4b14-8224-e837879134ad role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-87f1115a0095 Creating 
 Container birka-kept-check-api-run-87f1115a0095 Created 
2026-12-18 21:17:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=1dfb38f5-008e-436d-b33f-8d60bf756181 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-0466d199c980 Creating 
 Container birka-kept-check-api-run-0466d199c980 Created 
2026-12-18 21:17:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=251ed2d7-1bd5-464a-b130-7efc5e20a58a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-2b77603c25f6 Creating 
 Container birka-kept-check-api-run-2b77603c25f6 Created 
2026-12-18 21:17:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=08bcb955-08d9-4b16-b319-a738bf097e09 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-1965c554b60d Creating 
 Container birka-kept-check-api-run-1965c554b60d Created 
2026-12-18 21:17:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=6326da52-c4c2-43ea-9c81-859367fa34ee role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-84146e6c0d57 Creating 
 Container birka-kept-check-api-run-84146e6c0d57 Created 
2026-12-18 21:17:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=fed80275-113d-4561-bec6-28702f996507 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-1a228498de3a Creating 
 Container birka-kept-check-api-run-1a228498de3a Created 
2026-12-18 21:18:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=9e1628dd-3fad-445f-84bd-804d8cf25190 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-06137a50aa1f Creating 
 Container birka-kept-check-api-run-06137a50aa1f Created 
2026-12-18 21:18:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=cde3c2c0-8bc3-425f-8c54-67d33b7acdbe role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
0526fae2-c525-4d44-ac42-a4beaebd0ae5
```

**The debts' payments: whose debt, the sum, the way, the drawer that took it, its period** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(CASE c.store_id WHEN 'd7feb327-aeb4-41f5-862a-092e751f161f' THEN 'MAIN' WHEN '6ba9db3a-d36a-40b7-9e37-92dd2370c0ce' THEN 'SECOND' END || ' debt ' || e.amount::text || ' ' || e.payment_method || ' at ' || CASE coalesce(e.taken_at_store_id, c.store_id) WHEN 'd7feb327-aeb4-41f5-862a-092e751f161f' THEN 'MAIN' WHEN '6ba9db3a-d36a-40b7-9e37-92dd2370c0ce' THEN 'SECOND' END || ' period ' || e.drawer_period, ', ' ORDER BY e.created_at) FROM credit_entry e JOIN customer_credit c ON c.id = e.credit_id WHERE e.kind = 'PAYMENT';
SQL
```

```
SECOND debt 600.00 CASH at SECOND period 1, MAIN debt 500.00 CASH at MAIN period 1, SECOND debt 300.00 CARD at MAIN period 1, MAIN debt 400.00 TRANSFER at SECOND period 1
```

**The closes: store, number, opening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(CASE store_id WHEN 'd7feb327-aeb4-41f5-862a-092e751f161f' THEN 'MAIN' WHEN '6ba9db3a-d36a-40b7-9e37-92dd2370c0ce' THEN 'SECOND' END || ' ' || number || ' ' || is_opening, ', ' ORDER BY store_id = '6ba9db3a-d36a-40b7-9e37-92dd2370c0ce' DESC) FROM cash_close;
SQL
```

```
SECOND 1 true, MAIN 1 true
```

**The first counts' ids** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE store_id WHEN 'd7feb327-aeb4-41f5-862a-092e751f161f' THEN 'MAIN' WHEN '6ba9db3a-d36a-40b7-9e37-92dd2370c0ce' THEN 'SECOND' END || ' ' || id FROM cash_close WHERE is_opening;
SQL
```

```
SECOND 5a3d5c26-849c-4511-8c98-8d1357f98112
MAIN 0341b483-9f2b-4ff4-9402-997efb88c3b4
```

The stores' states as answered: [(200, 'BLOCKED'), (200, 'ACTIVE'), (200, 'BLOCKED'), (200, 'ACTIVE')]

SECOND's first count: `Продаж Замовлення Каса Ще Перший підрахунок записано Магазин у ТЦ · Зоряна · закриття 18.12 Порахували 500,00 грн З цієї суми почнемо наступного разу. Картка звірте з чеком терміналу 0,00 грн Переказ 400,00 грн Готово`

MAIN's: `Продаж Замовлення Каса Ще Перший підрахунок записано Магазин на Ринку · Оксана · закриття 18.12 Порахували 1 000,00 грн З цієї суми почнемо наступного разу. Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн Готово`

The payments: `SECOND debt 600.00 CASH at SECOND period 1, MAIN debt 500.00 CASH at MAIN period 1, SECOND debt 300.00 CARD at MAIN period 1, MAIN debt 400.00 TRANSFER at SECOND period 1`; the closes: `SECOND 1 true, MAIN 1 true`; owed: Олена Винна 1700.00, Ірина Боржник 1100.00

- held: before any count: SECOND's debt paid 300 at MAIN while SECOND was blocked, by «Картка»; MAIN's paid 400 at SECOND while MAIN was blocked, by «Переказ»; each in the taking drawer's first period; both stores trade again; each store's first count is its close № 1 (`SECOND debt 600.00 CASH at SECOND period 1, MAIN debt 500.00 CASH at MAIN period 1, SECOND debt 300.00 CARD at MAIN period 1, MAIN debt 400.00 TRANSFER at SECOND period 1`)

# Part 2. Staged: the 300 three calendar days back, the 400 two, both first counts one business day back

**Staged: the 300 three days back, the 400 two; their drawers' days** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE credit_entry SET created_at = created_at - interval '3 days' WHERE kind = 'PAYMENT' AND credit_id = 'c9bce072-eb67-480d-bde2-f60635b2e0f4' AND amount = 300;
UPDATE credit_entry SET created_at = created_at - interval '2 days' WHERE kind = 'PAYMENT' AND credit_id = '6bfcd212-9940-4083-a860-39d1a8e72dea' AND amount = 400;
SELECT d FROM (SELECT amount, to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || ((created_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date AS d FROM credit_entry WHERE kind = 'PAYMENT' AND ((credit_id = 'c9bce072-eb67-480d-bde2-f60635b2e0f4' AND amount = 300) OR (credit_id = '6bfcd212-9940-4083-a860-39d1a8e72dea' AND amount = 400))) x ORDER BY amount;
SQL
```

```
SET
UPDATE 1
UPDATE 1
2026-12-15 23:18 2026-12-15
2026-12-16 23:18 2026-12-16
```

**Staged: both first counts moved one business day back** — held (exit 0, 0.1 s)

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
1 2026-12-17 true 500.00
1 2026-12-17 true 1000.00
```

**The first counts' business days now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE store_id WHEN 'd7feb327-aeb4-41f5-862a-092e751f161f' THEN 'MAIN' WHEN '6ba9db3a-d36a-40b7-9e37-92dd2370c0ce' THEN 'SECOND' END || ' ' || business_day FROM cash_close WHERE is_opening;
SQL
```

```
SECOND 2026-12-17
MAIN 2026-12-17
```

The 300 at MAIN now: `2026-12-15 23:18`, the drawer's day 2026-12-15; the 400 at SECOND: `2026-12-16 23:18`, the drawer's day 2026-12-16; the closes: `SET
UPDATE 2
1 2026-12-17 true 500.00
1 2026-12-17 true 1000.00`

- held: the 300 taken at MAIN on 2026-12-15, the 400 at SECOND on 2026-12-16: each before either store's first count (MAIN 2026-12-17, SECOND 2026-12-17)

# Part 3. Лариса, MAIN's manager: «Інший день», 2026-12-15, the 300, «Готівка». The owner, at SECOND: «Інший день», 2026-12-16, the 400, «Готівка». The debts and the first counts read after

Лариса at Магазин на Ринку, 2026-12-15. The day's operations: `Внесок · 23:18 · Оксана
300,00 грн
Марсель чорний чорний × 1 · перший підрахунок 17.12
Картка`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Лариса Внесок · 23:18 · Марсель чорний чорний × 1 · Оксана 300,00 грн Зараз: Картка Це було до першого підрахунку 17.12 — суму в касі не змінить Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Лариса Каса відкрита · останнє закриття 17.12, 23:18 · Оксана Спосіб оплати змінено: Картка → Готівка. Це було до першого підрахунку 17.12 — суму в касі не змінює. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, буд`

> **Finding:** the rehearsal stopped: RuntimeError("owner click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Гроші', exact: true }).getByRole('button', { name: 'Каса · Магазин у ТЦ', exact: true })\n")


**Removed** — ran (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError("owner click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Гроші', exact: true }).getByRole('button', { name: 'Каса · Магазин у ТЦ', exact: true })\n")
