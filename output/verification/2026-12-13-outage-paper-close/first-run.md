> **First run, kept as it ran (2026-12-13 01:24).** Two checks failed on the script, not the app. With the API stopped, the page left open drew the till from what it had read and asked the server nothing, so it said nothing of an outage within the 30 s the check waited; the second run opens the app as from the bot while the API is stopped. And the reminder on the count's screen was read before that screen was drawn: the words read are «Каса»'s; the second run waits for the count's field. Every other fact held, the pair among them, as the queries and words below show. The second run is [rehearsal.md](rehearsal.md).

# Rehearsal: a sale of an outage typed from paper after the drawer's close

One server at main, `1a8a2bb`; started 2026-12-13 01:24:20 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; MAIN's first count, a business day back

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.2 s)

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

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.6 s)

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
1a8a2bb
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1a8a2bb`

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
2026-12-12 23:24:37 [info     ] people.granted                 [app.modules.identity.people] membership_id=6b0fd0ce-940a-4f83-93d6-ffcece1e4119 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-956f5ff21390 Creating 
 Container birka-kept-check-api-run-956f5ff21390 Created 
2026-12-12 23:24:37 [info     ] people.granted                 [app.modules.identity.people] membership_id=45b05afb-038f-4fd5-abdd-fe7cd2e4e7d6 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-5ddffe2e7cfb Creating 
 Container birka-kept-check-api-run-5ddffe2e7cfb Created 
2026-12-12 23:24:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=a06d8ffb-2e9c-4ebe-884a-9d90ade3753a role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-52b18fb97d28 Creating 
 Container birka-kept-check-api-run-52b18fb97d28 Created 
2026-12-12 23:24:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=9f828bb1-ccfa-4705-a67d-30548ea99258 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-69b9f6daa7d6 Creating 
 Container birka-kept-check-api-run-69b9f6daa7d6 Created 
2026-12-12 23:24:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=3ac9059b-4e3d-4b97-8df1-065d5e70b094 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-232a9f587cf9 Creating 
 Container birka-kept-check-api-run-232a9f587cf9 Created 
2026-12-12 23:24:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=e64fccee-7b16-47fd-9a95-c326d0876e1b role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-e214a25b1082 Creating 
 Container birka-kept-check-api-run-e214a25b1082 Created 
2026-12-12 23:24:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=25efc08d-bda0-45b2-8524-25252646ec9c role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-21b644ee1a6d Creating 
 Container birka-kept-check-api-run-21b644ee1a6d Created 
2026-12-12 23:24:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=d98ac704-967e-4899-8562-198405d3acf8 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
fa8abfdf-defd-4681-b653-79b28be56b6b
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

MAIN's closes now: `SET
UPDATE 1
1 2026-12-11 true 1000.00`

**MAIN's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '386d557d-7ddd-451f-9145-115c82da1284';
SQL
```

```
opening 1000.00
```

- held: 01:24 MAIN's first count: 1 000, by Оксана, on her page; a business day back

# Part 2. The outage: the API stopped; a sale on paper; the API started again

**The outage: the API stopped** — held (exit 0, 0.6 s)

```sh
docker compose stop api
```

```
Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-api-1 Stopped
```

Оксана's page with the API stopped: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S 6 M 8 L 6 XL 12 Лоран шоколад шоколад M 12 L 20 Марсель чорний чорний 48 4 50 4 52 4 Кошик порожній — знайдіть модель угорі.`

On paper, 01:24: Лоран бежевий M, 2 300, cash.

- DID NOT HOLD: her page says the server does not answer

> **Finding:** her page says the server does not answer


**The API started again** — held (exit 0, 0.2 s)

```sh
docker compose start api
```

```
Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-api-1 Started
```

Ready again at 01:25:19.

# Part 3. Before typing the paper, Оксана closes the drawer, counting 3 300

**MAIN's closes after the first** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '386d557d-7ddd-451f-9145-115c82da1284';
SQL
```

```
opening 1000.00, 3300.00 of 1000.00 (2300.00)
```

**The closes' reasons** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(c.number || ': ' || r.reason, '; ' ORDER BY c.number), '-') FROM cash_close_reason r JOIN cash_close c ON c.id = r.close_id;
SQL
```

```
2: Продаж під час збою
```

Her close: `Продаж Замовлення Каса Ще Каса Магазин на Ринку · Оксана Каса відкрита · останнє закриття 12.12, 01:24 · Оксана Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття ⟶ Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 3 300,00 грн Надлишок 2 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину ⟶ (the field: 'Продаж під час збою') ⟶ Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 3 300,00 грн Надлишок 2 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Причина: «Продаж під час збою» · Оксана Причину записано. Власник отримає повідомлення. Готово`

- DID NOT HOLD: the count's screen reminds her to type the paper first; the close: «Мало бути 1 000,00 грн», «Порахували 3 300,00 грн», over by 2 300 (`opening 1000.00, 3300.00 of 1000.00 (2300.00)`); one tap gives «Продаж під час збою», recorded (`2: Продаж під час збою`)

> **Finding:** the count's screen reminds her to type the paper first; the close: «Мало бути 1 000,00 грн», «Порахували 3 300,00 грн», over by 2 300 (`opening 1000.00, 3300.00 of 1000.00 (2300.00)`); one tap gives «Продаж під час збою», recorded (`2: Продаж під час збою`)


# Part 4. Оксана types the paper sale

**The paper sale: its mark, sum, way, period, when typed and when sold on paper** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT during_outage || ' ' || outage_first_days || ' ' || total::text || ' ' || payment_method || ' ' || drawer_period || ' ' || to_char(sold_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') || ' ' || to_char(outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') FROM sale WHERE during_outage;
SQL
```

```
true false 2300.00 CASH 3 13.12 01:25 13.12 01:24
```

It sent ['POST /api/v1/sales 201']; its receipt: `Продаж Замовлення Каса Ще Продаж записано Магазин на Ринку · Оксана Сьогодні ви продали 1 шт. Готівка Продано під час збою · за папером 13.12, 01:24 2 300,00 грн Лоран бежевий бежевий · M 1 × 2 300,00 грн Склад: Спільний склад Змінити спосіб оплати Помилилися з товаром чи ціною? Оформити повернення Новий продаж`

- held: recorded once, marked «продано під час збою» on the receipt; in the database: `true false 2300.00 CASH 3 13.12 01:25 13.12 01:24` — dated as typed, the paper's time kept beside it, its money in the period after the close (3)

The till after: `Продаж Замовлення Каса Ще Продаж записано Магазин на Ринку · Оксана Сьогодні ви продали 1 шт. Готівка Продано під час збою · за папером 13.12, 01:24 2 300,00 грн Лоран бежевий бежевий · M 1 × 2 300,00 грн Склад: Спільний склад Змінити спосіб оплати Помилилися з товаром чи ціною? Оформити повернення Новий продаж`

# Part 5. The next evening: Оксана counts 3 300 again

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
2 2026-12-11 false 3300.00
```

MAIN's closes now: `SET
UPDATE 2
1 2026-12-10 true 1000.00
2 2026-12-11 false 3300.00`

**MAIN's closes after the next** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '386d557d-7ddd-451f-9145-115c82da1284';
SQL
```

```
opening 1000.00, 3300.00 of 1000.00 (2300.00), 3300.00 of 5600.00 (-2300.00)
```

**The closes' reasons** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(c.number || ': ' || r.reason, '; ' ORDER BY c.number), '-') FROM cash_close_reason r JOIN cash_close c ON c.id = r.close_id;
SQL
```

```
2: Продаж під час збою; 3: Продаж під час збою
```

Her close: `Продаж Замовлення Каса Ще Каса Магазин на Ринку · Оксана Каса відкрита · останнє закриття 12.12, 01:25 · Оксана Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття ⟶ Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 5 600,00 грн Порахували 3 300,00 грн Нестача 2 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину ⟶ (the field: 'Продаж під час збою') ⟶ Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 5 600,00 грн Порахували 3 300,00 грн Нестача 2 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Причина: «Продаж під час збою» · Оксана Причину записано. Власник отримає повідомлення. Готово`

- held: the next close: «Мало бути 5 600,00 грн», «Порахували 3 300,00 грн», short by 2 300: the pair, +2 300 and −2 300 (`opening 1000.00, 3300.00 of 1000.00 (2300.00), 3300.00 of 5600.00 (-2300.00)`), each «Продаж під час збою» (`2: Продаж під час збою; 3: Продаж під час збою`)

The pages' console errors: {'oksana': []}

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- her page says the server does not answer
- the count's screen reminds her to type the paper first; the close: «Мало бути 1 000,00 грн», «Порахували 3 300,00 грн», over by 2 300 (`opening 1000.00, 3300.00 of 1000.00 (2300.00)`); one tap gives «Продаж під час збою», recorded (`2: Продаж під час збою`)
