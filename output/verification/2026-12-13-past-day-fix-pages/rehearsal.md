# Rehearsal: yesterday's payment fixed today by choosing «Вчора», and «Звіт про продажі» for yesterday and today, on the owner's page

One server at main, `1a8a2bb`; started 2026-12-13 02:33:44 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.4 s)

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
2026-12-13 00:34:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=5281586c-638a-4043-8aaa-383543324fa8 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-c300177afada Creating 
 Container birka-kept-check-api-run-c300177afada Created 
2026-12-13 00:34:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=e1679e0f-cac6-45a4-9e71-257bbb414404 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-af7be267f5d7 Creating 
 Container birka-kept-check-api-run-af7be267f5d7 Created 
2026-12-13 00:34:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=5ef9b314-74fb-42ef-aa2f-b8833a7987c9 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-6f71bebebd3e Creating 
 Container birka-kept-check-api-run-6f71bebebd3e Created 
2026-12-13 00:34:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=1d43b098-0d72-4c37-ad48-6a44e28d9685 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-3ae23e7ae3cb Creating 
 Container birka-kept-check-api-run-3ae23e7ae3cb Created 
2026-12-13 00:34:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=40e57b69-37c8-4707-b243-e26eb21324ca role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-d866a10008d8 Creating 
 Container birka-kept-check-api-run-d866a10008d8 Created 
2026-12-13 00:34:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=acd3665d-1d52-4952-83a6-4867ea4abbf9 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-6c5ad2d0cae3 Creating 
 Container birka-kept-check-api-run-6c5ad2d0cae3 Created 
2026-12-13 00:34:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=9a5c437b-a15d-4bb9-8632-393b321e916b role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-529ed8003df2 Creating 
 Container birka-kept-check-api-run-529ed8003df2 Created 
2026-12-13 00:34:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=9ae51ba5-a052-415d-b6e9-ae749545c766 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
feb93b8c-ae56-459d-a902-d522dd630ccd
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

- held: Ірина Боржник owes 1500.00; 02:34 MAIN's first count, 1 000, a business day back

# Part 2. Ірина Боржник pays 300 in cash; Оксана taps «Картка»; she closes counting 1 300

**MAIN's close, its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' FROM cash_close WHERE store_id = 'afc4a160-72d6-4740-94ae-0e9cf80a59dd' AND NOT is_opening;
SQL
```

```
f0168c84-5671-4ad9-b090-4a0134eee11c 1300.00 of 1000.00 (300.00)
```

It sent ['POST /api/v1/credits/b5be62fb-a269-4f4e-a994-f5f88bfb47e3/payments 201']

The close: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

- held: the payment by «Картка» recorded once (Ірина Боржник owes 1200.00); the close: «Надлишок 300,00 грн», the reason written

# Part 3. Staged: the payment one calendar day back, the closes one business day back

**Staged: Ірина's payment of 300 moved one calendar day back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE credit_entry SET created_at = created_at - interval '1 day' WHERE kind = 'PAYMENT' AND credit_id = 'b5be62fb-a269-4f4e-a994-f5f88bfb47e3' AND amount = 300;
SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') FROM credit_entry WHERE kind = 'PAYMENT' AND credit_id = 'b5be62fb-a269-4f4e-a994-f5f88bfb47e3' AND amount = 300;
SQL
```

```
SET
UPDATE 1
2026-12-12 02:34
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
SELECT business_day FROM cash_close WHERE id = 'f0168c84-5671-4ad9-b090-4a0134eee11c';
SQL
```

```
2026-12-11
```

The payment now: `2026-12-12 02:34`; the closes: `SET
UPDATE 2
1 2026-12-10 true 1000.00
2 2026-12-11 false 1300.00`

- held: the payment taken 2026-12-12 02:34, the close of the business day 2026-12-11

# Part 4. The owner's «Звіт про продажі» › «Вчора»

The page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Вчора · 12.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» Усі разом ПРОДАЖІ Продажі 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. Повернення 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. З урахуванням повернень 0,00 0,00 0,00 ГРОШІ Оплачено одразу повністю 0,00 0,00 0,00 Внески за борг 300,00 0,00 300,00 Віддано при поверненнях 0,00 0,00 0,00 Разом 300,00 0,00 300,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 0,00 0,00 0,00 Картка 300,00 0,00 300,00 Переказ 0,00 0,00 0,00 Моделі Продажі й повернення Як рахуємо`

Through the API, Магазин на Ринку: {"debt_payments": "300.00", "corrected_into_till": "0.00", "money": "300.00", "CASH": {"came_in": "0.00", "corrected": "0.00", "net": "0.00"}, "CARD": {"came_in": "300.00", "corrected": "0.00", "net": "300.00"}}

- held: yesterday's «Звіт» on the page: «Внески за борг» 300 and «Картка» 300 at MAIN

# Part 5. The owner: «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», «Вчора», the payment, «Готівка»

**The correction: from and to, the close it explains** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(from_method, '-') || ' ' || to_method || ' ' || amount::text || ' ' || coalesce(explains_close_id::text, 'explains nothing') FROM payment_correction;
SQL
```

```
CARD CASH 300.00 f0168c84-5671-4ad9-b090-4a0134eee11c
```

Yesterday's operations: `Внесок · 02:34 · Оксана
300,00 грн
Лоран шоколад шоколад × 1 · закриття 11.12
Картка`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Власниця Внесок · 02:34 · Лоран шоколад шоколад × 1 · Оксана 300,00 грн Зараз: Картка Пояснить різницю закриття 11.12 Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Каса Магазин на Ринку · Власниця Змінити магазин Каса відкрита · останнє закриття 12.12, 02:34 · Оксана Спосіб оплати змінено: Картка → Готівка. Пояснює різницю закриття 11.12. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операц`

The close through the API: explained 300.00, unexplained 0.00

- held: «Вчора» lists the payment, with yesterday's close and no buyer's name; its card says «Зараз: Картка», «Пояснить різницю закриття …»; recorded once, explaining yesterday's close (`CARD CASH 300.00 f0168c84-5671-4ad9-b090-4a0134eee11c`), nothing left unexplained

# Part 6. «Звіт про продажі» › «Вчора» again, then «Сьогодні»

Yesterday's page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Вчора · 12.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» Усі разом ПРОДАЖІ Продажі 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. Повернення 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. З урахуванням повернень 0,00 0,00 0,00 ГРОШІ Оплачено одразу повністю 0,00 0,00 0,00 Внески за борг 300,00 0,00 300,00 Віддано при поверненнях 0,00 0,00 0,00 Разом 300,00 0,00 300,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 0,00 0,00 0,00 Картка 300,00 0,00 300,00 Переказ 0,00 0,00 0,00 Моделі Продажі й повернення Як рахуємо`

Today's page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Сьогодні · 13.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» Усі разом ПРОДАЖІ Продажі 2 000,00 1 · 1 шт. 0,00 0 · 0 шт. 2 000,00 1 · 1 шт. Повернення 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. З урахуванням повернень 2 000,00 0,00 2 000,00 ГРОШІ Оплачено одразу повністю 0,00 0,00 0,00 Внески за борг 500,00 0,00 500,00 Віддано при поверненнях 0,00 0,00 0,00 Разом 500,00 0,00 500,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 800,00 0,00 800,00 Картка −300,00 0,00 −300,00 Переказ 0,00 0,00 0,00 Виправлення способу оплати: картка −300,00 грн, готівка +300,00 грн («Магазин на Ринку») Моделі Продажі й повернення Як рахуємо`

Through the API, Магазин на Ринку: yesterday {"debt_payments": "300.00", "corrected_into_till": "0.00", "money": "300.00", "CASH": {"came_in": "0.00", "corrected": "0.00", "net": "0.00"}, "CARD": {"came_in": "300.00", "corrected": "0.00", "net": "300.00"}}; today {"debt_payments": "500.00", "corrected_into_till": "0.00", "money": "500.00", "CASH": {"came_in": "500.00", "corrected": "300.00", "net": "800.00"}, "CARD": {"came_in": "0.00", "corrected": "-300.00", "net": "-300.00"}}

- held: yesterday's «Звіт» unchanged, on the page and through the API

- held: today's «Звіт»: the fix on its own day, «Картка» −300 at MAIN, the cash +300

The pages' console errors: {'oksana': [], 'owner': []}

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
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
