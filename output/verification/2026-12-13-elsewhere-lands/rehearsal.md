# Rehearsal: where a blocked store's debt paid at another store's till lands

One server at main, `1a8a2bb`; started 2026-12-13 01:20:50 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Олена's debt at SECOND; each store's first count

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.4 s)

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
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Starting 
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
1a8a2bb
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1a8a2bb`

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
2026-12-12 23:21:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=4c4c5743-3d55-492d-aad4-00297240ffed role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-764f9db38aea Creating 
 Container birka-kept-check-api-run-764f9db38aea Created 
2026-12-12 23:21:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=5f83fbbd-74c4-44d8-8688-32d257a949b6 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-15cd724822b5 Creating 
 Container birka-kept-check-api-run-15cd724822b5 Created 
2026-12-12 23:21:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=751b38a2-dc41-4786-845e-f13df5caaf46 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-2213d7949120 Creating 
 Container birka-kept-check-api-run-2213d7949120 Created 
2026-12-12 23:21:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=e9c2c3be-e7f4-4a71-ad60-1e29a418e4b0 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-e538fa63c8ee Creating 
 Container birka-kept-check-api-run-e538fa63c8ee Created 
2026-12-12 23:21:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=1de6fa7d-ebda-4815-8630-59cae976aace role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-1c564c9a32b8 Creating 
 Container birka-kept-check-api-run-1c564c9a32b8 Created 
2026-12-12 23:21:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=b4adc44c-a79a-44f6-abcc-b4533eb51937 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-3f2ac38c8ddb Creating 
 Container birka-kept-check-api-run-3f2ac38c8ddb Created 
2026-12-12 23:21:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=fa83bf26-48cc-461c-82d3-72ed4d7e78ed role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-e21f33cc3e04 Creating 
 Container birka-kept-check-api-run-e21f33cc3e04 Created 
2026-12-12 23:21:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=37d309a8-6b06-4c41-9b8d-5db584bba562 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
d51869e8-60fd-4ded-8307-84f797db9df2
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-4606d7d61959 Creating 
 Container birka-kept-check-api-run-4606d7d61959 Created 
2026-12-12 23:21:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=60da9ea2-ebbd-494a-8d39-801e1411bc51 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 into «Власний склад другого магазину» and sells one on credit to Олена Винна, 2 600, 600 paid now.

- held: Олена Винна owes SECOND 2000.00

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
1 2026-12-11 true 500.00
1 2026-12-11 true 1000.00
```

The closes now: `SET
UPDATE 2
1 2026-12-11 true 500.00
1 2026-12-11 true 1000.00`

**SECOND's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = 'c08e334a-8faf-4898-93cc-c57ac9d3414e';
SQL
```

```
opening 500.00
```

**MAIN's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = 'b9d63e40-b088-45f3-af08-b7ecd60e4ee2';
SQL
```

```
opening 1000.00
```

- held: 01:21 the first counts: SECOND 500 by Зоряна, MAIN 1 000 by Оксана, on their pages; a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 at MAIN's till, to Оксана; SECOND trades again

The block's answer: 200 {"id":"c08e334a-8faf-4898-93cc-c57ac9d3414e","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T23:21:20.207680Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T23:21:20.205385Z"}]}

Оксана's till on the way: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Ім’я або телефон За цим номером у цьому магазині боргів немає. Внесок приймає магазин, де продали. Очистити Борг магазину, що зараз не працює? Шукати за цим номером ⟶ Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Ім’я або телефон МАГАЗИНИ, ЩО НЕ ПРАЦЮЮТЬ ← У цьому магазині ОВ Олена Винна 0671110007 · Марсель чорний чорний × 1 Магазин «Магазин у ТЦ» 2 000,00 грн`

It sent ['POST /api/v1/credits/fbca122d-7226-4ec1-bc53-ca40da24086a/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 300,00 грн Внесок 300,00 грн прийнято готівкою. Залишок боргу 1 700,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 700,00 грн Відкрити борг До боргів`

**The payments taken by another store: the debt's store, the sum, the store that took it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.code || ' ' || e.amount::text || ' ' || t.code FROM credit_entry e
JOIN customer_credit c ON c.id = e.credit_id JOIN store s ON s.id = c.store_id
JOIN store t ON t.id = e.taken_at_store_id WHERE e.kind = 'PAYMENT';
SQL
```

```
SECOND 300.00 MAIN
```

- held: SECOND blocked; at MAIN's till Оксана takes 300 in cash for Олена Винна's debt of SECOND: recorded once, taken by MAIN (`SECOND 300.00 MAIN`); Олена Винна owes 1700.00

The owner lets SECOND trade again: 200 {"id":"c08e334a-8faf-4898-93cc-c57ac9d3414e","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T23:21:23.595918Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T23:21:23.594238Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

- held: SECOND trades again

# Part 3. Оксана closes MAIN's drawer, counting 1 300

MAIN's «Каса» before the close: `Продаж Замовлення Каса Ще Каса Магазин на Ринку · Оксана Каса відкрита · останнє закриття 12.12, 01:21 · Оксана Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття`

**MAIN's closes after hers** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = 'b9d63e40-b088-45f3-af08-b7ecd60e4ee2';
SQL
```

```
opening 1000.00, 1300.00 of 1300.00 (0.00)
```

Oksana's close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 300,00 грн Порахували 1 300,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: MAIN's close: «Мало бути 1 300,00 грн», «Збіглося до копійки»: the 300 taken for SECOND's debt is MAIN's drawer's: `opening 1000.00, 1300.00 of 1300.00 (0.00)`

# Part 4. Зоряна closes SECOND's drawer, counting 500

**SECOND's closes after hers** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = 'c08e334a-8faf-4898-93cc-c57ac9d3414e';
SQL
```

```
opening 500.00, 500.00 of 500.00 (0.00)
```

Зоряна's close: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Зоряна · закриття 12.12 Мало бути 500,00 грн Порахували 500,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: SECOND's close: «Мало бути 500,00 грн», «Збіглося до копійки»: the 300 is not SECOND's drawer's: `opening 500.00, 500.00 of 500.00 (0.00)`

# Part 5. Ліна, «Ще» › «Покупці», Олена Винна's card

SECOND's «Покупці»: `Сьогодні Продаж Замовлення Гроші Ще ← Ще Покупці Ті, хто купує частинами Ім’я або телефон Винні зараз Сплачені Списані МАГАЗИНУ «МАГАЗИН У ТЦ» ВИННІ 1 700,00 грн 1 покупець · 1 борг ОВ Олена Винна 0671110007 · Марсель чорний чорний × 1 · останній внесок 13.12 1 700,00 грн Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.`

Олена Винна's card: `Сьогодні Продаж Замовлення Гроші Ще ← Покупці Олена Винна Магазин у ТЦ · Ліна ОВ 0671110007 Скопіювати МАГАЗИНУ «МАГАЗИН У ТЦ» ВИННІ 1 700,00 грн Марсель чорний чорний × 1 · з 13.12 · останній внесок 13.12 Сплачено 900,00 грн з 2 600,00 грн ІСТОРІЯ 13.12 «Магазин у ТЦ» Внесок · готівка 01:21 · Оксана · прийняв магазин «Магазин на Ринку» · Марсель чорний чорний × 1 300,00 грн 13.12 «Магазин у ТЦ» Внесок · готівка 01:21 · Ліна · Марсель чорний чорний × 1 600,00 грн 13.12 «Магазин у ТЦ» Частинами 01:21 · Марсель чорний чорний × 1 2 600,00 грн Ім’я й телефон зберігаємо, поки є борг, і ще рік після того, як його закрито (3 роки — після списання). Внесок`

Its history: `13.12
«Магазин у ТЦ»
Внесок · готівка
01:21 · Оксана · прийняв магазин «Магазин на Ринку» · Марсель чорний чорний × 1
300,00 грн
13.12
«Магазин у ТЦ»
Внесок · готівка
01:21 · Ліна · Марсель чорний чорний × 1
600,00 грн
13.12
«Магазин у ТЦ»
Частинами
01:21 · Марсель чорний чорний × 1
2 600,00 грн`

- held: Олена Винна's card in SECOND names the 300 «прийняв магазин «Магазин на Ринку»», and 1 700 owed

The pages' console errors: {'zoriana': [], 'lina': [], 'oksana': []}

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
