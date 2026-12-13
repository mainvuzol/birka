> **First run, kept as it was.** It stopped on the script, not the app: a payment taken at its own store has no `taken_at_store_id` (only a payment taken at another store has), so the staging's `UPDATE` matched nothing («UPDATE 0»), yesterday's «Звіт» had no payment and «Вчора» in «Змінити спосіб оплати» listed no operation. The second run moves the payment by its debt and sum.

# Rehearsal: yesterday's payment fixed today by choosing «Вчора», and «Звіт про продажі» for yesterday and today, on the owner's page

One server at main, `1a8a2bb`; started 2026-12-13 02:29:12 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Ірина Боржник's debt; MAIN's first count, a business day back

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 2.6 s)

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

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.3 s)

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
1a8a2bb
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1a8a2bb`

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
2026-12-13 00:29:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=28e9fc5b-cdf2-4ede-9771-7d0d0dfdca7d role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-24b865b5efb1 Creating 
 Container birka-kept-check-api-run-24b865b5efb1 Created 
2026-12-13 00:29:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=f2e98c04-8d1c-40a7-a4ce-84578bc20e86 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-e68dea14531f Creating 
 Container birka-kept-check-api-run-e68dea14531f Created 
2026-12-13 00:29:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=0816dcb0-e2cc-4b8b-9fa8-59956a05183c role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-480b009fc812 Creating 
 Container birka-kept-check-api-run-480b009fc812 Created 
2026-12-13 00:29:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=291e6f4a-6de3-45e3-8031-9a6884408f6a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-10d6e51d5201 Creating 
 Container birka-kept-check-api-run-10d6e51d5201 Created 
2026-12-13 00:29:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=6a138fb1-989e-4389-8e91-6b8c1a473547 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-c2947835da97 Creating 
 Container birka-kept-check-api-run-c2947835da97 Created 
2026-12-13 00:29:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=b654eb80-dfed-42f0-9027-07bddde26fcc role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-2a7282985e23 Creating 
 Container birka-kept-check-api-run-2a7282985e23 Created 
2026-12-13 00:29:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=d2b72c02-38c1-466a-a265-594b489f2fe5 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-3ff5d7299a01 Creating 
 Container birka-kept-check-api-run-3ff5d7299a01 Created 
2026-12-13 00:29:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=858be84d-fbb6-4965-9c01-c11c66e5ecd6 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
32e548be-d2d5-4aa4-a9ab-533be43b1018
```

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
1 2026-12-11 true 1000.00
```

The closes now: `SET
UPDATE 1
1 2026-12-11 true 1000.00`

- held: Ірина Боржник owes 1500.00; 02:29 MAIN's first count, 1 000, a business day back

# Part 2. Ірина Боржник pays 300 in cash; Оксана taps «Картка»; she closes counting 1 300

**MAIN's close, its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' FROM cash_close WHERE store_id = '56d3d7b1-f50d-4a4e-bfb6-d6f86890d1fd' AND NOT is_opening;
SQL
```

```
942f444f-7c0c-4675-a575-c1a64f050464 1300.00 of 1000.00 (300.00)
```

It sent ['POST /api/v1/credits/4099b748-f872-4467-bab8-3be29ba354b9/payments 201']

The close: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

- held: the payment by «Картка» recorded once (Ірина Боржник owes 1200.00); the close: «Надлишок 300,00 грн», the reason written

# Part 3. Staged: the payment one calendar day back, the closes one business day back

**Staged: the payment taken at MAIN moved one calendar day back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE credit_entry SET created_at = created_at - interval '1 day' WHERE kind = 'PAYMENT' AND taken_at_store_id = '56d3d7b1-f50d-4a4e-bfb6-d6f86890d1fd';
SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') FROM credit_entry WHERE kind = 'PAYMENT' AND taken_at_store_id = '56d3d7b1-f50d-4a4e-bfb6-d6f86890d1fd';
SQL
```

```
SET
UPDATE 0
```

**Staged: the closes moved one business day back again** — held (exit 0, 0.1 s)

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
1 2026-12-10 true 1000.00
2 2026-12-11 false 1300.00
```

**The close's business day now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT business_day FROM cash_close WHERE id = '942f444f-7c0c-4675-a575-c1a64f050464';
SQL
```

```
2026-12-11
```

The payment now: `UPDATE 0`; the closes: `SET
UPDATE 2
1 2026-12-10 true 1000.00
2 2026-12-11 false 1300.00`

- DID NOT HOLD: the payment taken UPDATE 0, the close of the business day 2026-12-11

> **Finding:** the payment taken UPDATE 0, the close of the business day 2026-12-11


# Part 4. The owner's «Звіт про продажі» › «Вчора»

The page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Вчора · 12.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» Усі разом ПРОДАЖІ Продажі 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. Повернення 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. З урахуванням повернень 0,00 0,00 0,00 ГРОШІ Оплачено одразу повністю 0,00 0,00 0,00 Внески за борг 0,00 0,00 0,00 Віддано при поверненнях 0,00 0,00 0,00 Разом 0,00 0,00 0,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 0,00 0,00 0,00 Картка 0,00 0,00 0,00 Переказ 0,00 0,00 0,00 Моделі Продажі й повернення Як рахуємо`

Through the API, Магазин на Ринку: {"debt_payments": "0.00", "corrected_into_till": "0.00", "money": "0.00", "CASH": {"came_in": "0.00", "corrected": "0.00", "net": "0.00"}, "CARD": {"came_in": "0.00", "corrected": "0.00", "net": "0.00"}}

- DID NOT HOLD: yesterday's «Звіт» on the page: «Внески за борг» 300 and «Картка» 300 at MAIN

> **Finding:** yesterday's «Звіт» on the page: «Внески за борг» 300 and «Картка» 300 at MAIN


# Part 5. The owner: «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», «Вчора», the payment, «Готівка»

> **Finding:** the rehearsal stopped: RuntimeError("owner text: locator.innerText: Timeout 30000ms exceeded.\nCall log:\n  - waiting for getByRole('list', { name: 'Операції дня', exact: true }).first()\n")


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
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the payment taken UPDATE 0, the close of the business day 2026-12-11
- yesterday's «Звіт» on the page: «Внески за борг» 300 and «Картка» 300 at MAIN
- the rehearsal stopped: RuntimeError("owner text: locator.innerText: Timeout 30000ms exceeded.\nCall log:\n  - waiting for getByRole('list', { name: 'Операції дня', exact: true }).first()\n")
