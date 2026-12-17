# Rehearsal: a sale and a return of days before the store's first count, fixed by the owner choosing their days on «Інший день»

One server at main, `f29ba82`; started 2026-12-17 23:23:30 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `f29ba82`; before any count, Оксана's sale of 1 200 marked «Картка», and a sale of 800 returned, the refund marked «Картка»; then MAIN's first count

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

**Install step 3, the images, at `f29ba82`** — held (exit 0, 10.7 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.0s done
#16 DONE 0.2s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `f29ba82`** — held (exit 0, 10.6 s)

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
f29ba82
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `f29ba82`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.0 s)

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
2026-12-17 21:23:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=dcd0a9b3-df07-4c8a-a8d3-5e02e738a2bf role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-cdc744d50d96 Creating 
 Container birka-kept-check-api-run-cdc744d50d96 Created 
2026-12-17 21:23:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=1c4d1647-b120-469d-b298-30258f1f0e72 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-474152abea88 Creating 
 Container birka-kept-check-api-run-474152abea88 Created 
2026-12-17 21:23:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=2ba12573-8c40-4ae9-95e0-90c4ffa72066 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-5e6a637ee534 Creating 
 Container birka-kept-check-api-run-5e6a637ee534 Created 
2026-12-17 21:24:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=4a06cafe-e1bf-497d-87d0-c3e3de3a5f03 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-506c8aa8e8c4 Creating 
 Container birka-kept-check-api-run-506c8aa8e8c4 Created 
2026-12-17 21:24:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=2e4e7827-fd37-438a-9f56-e27f2b5c4eb2 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-8020c6bf378b Creating 
 Container birka-kept-check-api-run-8020c6bf378b Created 
2026-12-17 21:24:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=2c5df24d-6807-49a6-af92-250741ef61b2 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-b78ab894eac8 Creating 
 Container birka-kept-check-api-run-b78ab894eac8 Created 
2026-12-17 21:24:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=6b8a687f-b27a-4084-bd61-ca8f8f0dc121 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-100908c56183 Creating 
 Container birka-kept-check-api-run-100908c56183 Created 
2026-12-17 21:24:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=387880c9-e4d2-4c3b-8a65-5da121a80963 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
95b0b736-8121-4e48-a281-910b00cb0428
```

**MAIN's sales and refunds: way and drawer period** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(what, ', ' ORDER BY at) FROM (SELECT s.sold_at AS at, 'sale ' || s.total::text || ' ' || s.payment_method || ' period ' || s.drawer_period AS what FROM sale s WHERE s.store_id = '50f41aaa-43ed-424c-a2d8-2c8563037e4c' UNION ALL SELECT r.created_at, 'refund ' || r.total_amount::text || ' ' || r.payment_method || ' period ' || r.drawer_period FROM refund r WHERE r.store_id = '50f41aaa-43ed-424c-a2d8-2c8563037e4c') x;
SQL
```

```
sale 1200.00 CARD period 1, sale 800.00 CASH period 1, refund 800.00 CARD period 1
```

**MAIN's closes: id, number, opening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id || ' ' || number || ' ' || is_opening FROM cash_close WHERE store_id = '50f41aaa-43ed-424c-a2d8-2c8563037e4c';
SQL
```

```
79c8dc8d-d686-4236-bdf0-80bf067ba440 1 true
```

The first count: `Продаж Замовлення Каса Ще Перший підрахунок записано Магазин на Ринку · Оксана · закриття 17.12 Порахували 1 000,00 грн З цієї суми почнемо наступного разу. Картка оплати 1 200,00 грн · повернення 800,00 грн · звірте з чеком терміналу 400,00 грн Переказ 0,00 грн Готово`

MAIN's money rows: `sale 1200.00 CARD period 1, sale 800.00 CASH period 1, refund 800.00 CARD period 1`; MAIN's closes: `79c8dc8d-d686-4236-bdf0-80bf067ba440 1 true`

- held: before any count, the sale by «Картка», the sale in cash and its refund by «Картка» recorded; MAIN's first count, 1 000, is close № 1, and all three are in its period (`sale 1200.00 CARD period 1, sale 800.00 CASH period 1, refund 800.00 CARD period 1`)

# Part 2. Staged: the first sale three calendar days back, the second and its return two, the first count one business day back

**Staged: the sale three days back, the returned sale and its refund two; their drawer's days** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE sale SET sold_at = sold_at - interval '3 days', created_at = created_at - interval '3 days' WHERE id = '3a41e4b5-bfa4-4026-8b21-34e0f83c59ed';
UPDATE sale SET sold_at = sold_at - interval '2 days', created_at = created_at - interval '2 days' WHERE id = '9d44e517-569f-48cd-9910-2b85d847d4db';
UPDATE refund SET created_at = created_at - interval '2 days' WHERE id = 'ecadee0f-df51-4358-85ba-a406f8223bb0';
SELECT to_char(sold_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || ((sold_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date FROM sale WHERE id = '3a41e4b5-bfa4-4026-8b21-34e0f83c59ed' UNION ALL SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || ((created_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date FROM refund WHERE id = 'ecadee0f-df51-4358-85ba-a406f8223bb0';
SQL
```

```
SET
UPDATE 1
UPDATE 1
UPDATE 1
2026-12-14 23:24 2026-12-14
2026-12-15 23:24 2026-12-15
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
1 2026-12-16 true 1000.00
```

**The first count's business day now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT business_day FROM cash_close WHERE id = '79c8dc8d-d686-4236-bdf0-80bf067ba440';
SQL
```

```
2026-12-16
```

The sale now: `2026-12-14 23:24`, the drawer's day 2026-12-14; the refund: `2026-12-15 23:24`, the drawer's day 2026-12-15; the closes: `SET
UPDATE 1
1 2026-12-16 true 1000.00`

- held: the sale of 2026-12-14 and the refund of 2026-12-15: days before the first count's 2026-12-16

# Part 3. The owner: «Змінити спосіб оплати», «Інший день», 2026-12-14, the sale, «Готівка»; then 2026-12-15, the return, «Готівка»; the first count read after

«Продаж», 2026-12-14. The day's operations: `Продаж · 23:24 · Оксана
1 200,00 грн
Лоран шоколад шоколад × 1 · перший підрахунок 16.12
Картка`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Власниця Продаж · 23:24 · Лоран шоколад шоколад × 1 · Оксана 1 200,00 грн Зараз: Картка Це було до першого підрахунку 16.12 — суму в касі не змінить Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Каса Магазин на Ринку · Власниця Змінити магазин Каса відкрита · останнє закриття 16.12, 23:24 · Оксана Спосіб оплати змінено: Картка → Готівка. Це було до першого підрахунку 16.12 — суму в касі не змінює. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити `

«Повернення», 2026-12-15. The day's operations: `Повернення · 23:24 · Оксана
800,00 грн
Лоран шоколад шоколад × 1 · перший підрахунок 16.12
Картка
Продаж · 23:24 · Оксана
800,00 грн
Лоран шоколад шоколад × 1 · перший підрахунок 16.12
Готівка`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Власниця Повернення · 23:24 · Лоран шоколад шоколад × 1 · Оксана 800,00 грн Зараз: Картка Це було до першого підрахунку 16.12 — суму в касі не змінить Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Каса Магазин на Ринку · Власниця Змінити магазин Каса відкрита · останнє закриття 16.12, 23:24 · Оксана Спосіб оплати змінено: Картка → Готівка. Це було до першого підрахунку 16.12 — суму в касі не змінює. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити `

**The corrections: from and to, direction, the close each explains, by whom** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || c.direction || ' ' || coalesce(c.explains_close_id::text, 'explains nothing') || ' ' || u.display_name, ', ' ORDER BY c.created_at) FROM payment_correction c JOIN app_user u ON u.id = c.actor_user_id;
SQL
```

```
CARD CASH 1200.00 IN 79c8dc8d-d686-4236-bdf0-80bf067ba440 Власниця, CARD CASH 800.00 OUT 79c8dc8d-d686-4236-bdf0-80bf067ba440 Власниця
```

The corrections: `CARD CASH 1200.00 IN 79c8dc8d-d686-4236-bdf0-80bf067ba440 Власниця, CARD CASH 800.00 OUT 79c8dc8d-d686-4236-bdf0-80bf067ba440 Власниця`

- held: the sale on 2026-12-14: listed in the first count's period («перший підрахунок 16.12»), changeable; the card and the answer say it was before the first count and moves no sum in the drawer, nothing of a difference; recorded once

- held: the return on 2026-12-15: listed in the first count's period, changeable; the same words; recorded once

- held: both recorded by the owner, the sale's money in and the refund's out, each naming the first count, the close of its period (`CARD CASH 1200.00 IN 79c8dc8d-d686-4236-bdf0-80bf067ba440 Власниця, CARD CASH 800.00 OUT 79c8dc8d-d686-4236-bdf0-80bf067ba440 Власниця`)

The first count through the API: {"opening": true, "business_day": "2026-12-16", "counted": "1000.00", "expected": null, "difference": null, "explained": "400.00", "unexplained": null, "explanations": [{"kind": "CORRECTION", "by": "Власниця", "cash": "1200.00"}, {"kind": "CORRECTION", "by": "Власниця", "cash": "-800.00"}]}

«Закриття · Магазин на Ринку»: `16.12 · Оксана
Перший підрахунок
23:24 · порахували 1 000,00`

The first count opened: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Закриття Перший підрахунок 16.12 Магазин на Ринку · 23:24 · Оксана Змінити магазин Порахували 1 000,00 грн Картка оплати 1 200,00 грн · повернення 800,00 грн · звірте з чеком терміналу 400,00 грн Переказ 0,00 грн 23:24 Виправлення способу оплати Картка → Готівка Власниця +1 200,00 грн 23:24 Виправлення способу оплати Картка → Готівка Власниця −800,00 грн`

Its lists, as a reader hears them: ['- list "Картка й переказ":', '- list "Що змінили після підрахунку":']

- held: the first count: no expected sum, no difference, nothing unexplained, 1 000 counted; opened, the fixes under it are what was changed after the count, never what explains a difference

# Part 4. Оксана closes MAIN's drawer counting 1 000; today's report and the two days', through the API

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 17.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: today's close: «Мало бути 1 000,00 грн», the first count's, «Збіглося до копійки»: the fixes moved no expected cash

Today's report at MAIN, by way: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '400.00'}, 'CARD': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '-400.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}

The report of 2026-12-14, the sale's day: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '1200.00', 'went_out': '0.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}

The report of 2026-12-15, the return's day: {'CASH': {'came_in': '800.00', 'went_out': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '0.00', 'went_out': '800.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}

- held: today's report: cash +1 200 − 800 = 400, card the opposite; the sale's day keeps it by card, the return's day its refund by card, unchanged

The pages' console errors: {'oksana': [], 'owner': []}

**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
