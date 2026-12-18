# Rehearsal: a sale at MAIN and a return taken at SECOND, of days before the stores' first counts, each fixed by its store's manager on «Інший день»

One server at main, `1aa95ba`; started 2026-12-18 00:34:51 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1aa95ba`; Ліна, SECOND's manager; before any count, Оксана's sale of 1 200 marked «Картка», and a sale of 900 taken back at SECOND, the refund marked «Картка»; then each store's first count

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

**Install step 3, the images, at `1aa95ba`** — held (exit 0, 1.2 s)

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

**Install step 4 and 8's directory, at `1aa95ba`** — held (exit 0, 10.4 s)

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
1aa95ba
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1aa95ba`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.8 s)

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
2026-12-17 22:35:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=1c49a6e2-3eaf-489b-897e-563e4b7f63b0 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-be0e06b0b3a8 Creating 
 Container birka-kept-check-api-run-be0e06b0b3a8 Created 
2026-12-17 22:35:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=3155738c-c1bb-42bb-9b3a-4b00855f990d role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-b3c691973c26 Creating 
 Container birka-kept-check-api-run-b3c691973c26 Created 
2026-12-17 22:35:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=7cb44ccc-289b-4c2e-a4ba-00c5cad886f0 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-602cb946b95e Creating 
 Container birka-kept-check-api-run-602cb946b95e Created 
2026-12-17 22:35:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=8c20bfde-06bc-42d9-be8f-ac48d9bbf220 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-9d50e6c69f83 Creating 
 Container birka-kept-check-api-run-9d50e6c69f83 Created 
2026-12-17 22:35:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=47f45bcd-5f5d-4824-933b-accfaf9434db role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-fdfe06d57874 Creating 
 Container birka-kept-check-api-run-fdfe06d57874 Created 
2026-12-17 22:35:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=400b09fc-1fad-4239-aa61-de1867f65dba role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-949ef7fb7fa9 Creating 
 Container birka-kept-check-api-run-949ef7fb7fa9 Created 
2026-12-17 22:35:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=31f74895-1362-4453-ba08-1e398affabad role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-4edb89a994ed Creating 
 Container birka-kept-check-api-run-4edb89a994ed Created 
2026-12-17 22:35:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=7cd0afc3-45cf-424b-9b91-14a9c8f9facd role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-ad5e5effeebe Creating 
 Container birka-kept-check-api-run-ad5e5effeebe Created 
2026-12-17 22:35:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=139994c1-14e4-43fb-8cd1-3f8dd495a5fc role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
cd271976-df1d-421a-a23c-2cfc7fba96b0
```

**The sales and refunds: way, the drawer that took the money, its period** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(what, ', ' ORDER BY at) FROM (SELECT s.sold_at AS at, 'sale ' || s.total::text || ' ' || s.payment_method || ' at ' || CASE s.store_id WHEN 'a702e6b4-0d47-4c59-b140-cb6a0f60efa0' THEN 'MAIN' WHEN 'fd81a515-aa4f-423e-8a26-2f114bc15485' THEN 'SECOND' END || ' period ' || s.drawer_period AS what FROM sale s UNION ALL SELECT r.created_at, 'refund ' || r.total_amount::text || ' ' || r.payment_method || ' at ' || CASE coalesce(r.taken_at_store_id, r.store_id) WHEN 'a702e6b4-0d47-4c59-b140-cb6a0f60efa0' THEN 'MAIN' WHEN 'fd81a515-aa4f-423e-8a26-2f114bc15485' THEN 'SECOND' END || ' period ' || r.drawer_period FROM refund r) x;
SQL
```

```
sale 1200.00 CARD at MAIN period 1, sale 900.00 CASH at MAIN period 1, refund 900.00 CARD at SECOND period 1
```

**The closes: store, number, opening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(CASE store_id WHEN 'a702e6b4-0d47-4c59-b140-cb6a0f60efa0' THEN 'MAIN' WHEN 'fd81a515-aa4f-423e-8a26-2f114bc15485' THEN 'SECOND' END || ' ' || number || ' ' || is_opening, ', ' ORDER BY store_id = 'fd81a515-aa4f-423e-8a26-2f114bc15485' DESC) FROM cash_close;
SQL
```

```
SECOND 1 true, MAIN 1 true
```

**The first counts' ids** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE store_id WHEN 'a702e6b4-0d47-4c59-b140-cb6a0f60efa0' THEN 'MAIN' WHEN 'fd81a515-aa4f-423e-8a26-2f114bc15485' THEN 'SECOND' END || ' ' || id FROM cash_close WHERE is_opening;
SQL
```

```
SECOND cc881503-0896-48ca-94ba-14a9173b067e
MAIN bf03101d-8a35-4637-be55-fcb5f01d5fab
```

SECOND's first count: `Продаж Замовлення Каса Ще Перший підрахунок записано Магазин у ТЦ · Зоряна · закриття 17.12 Порахували 500,00 грн З цієї суми почнемо наступного разу. Картка оплати 0,00 грн · повернення 900,00 грн · звірте з чеком терміналу −900,00 грн Переказ 0,00 грн Готово`

MAIN's: `Продаж Замовлення Каса Ще Перший підрахунок записано Магазин на Ринку · Оксана · закриття 17.12 Порахували 1 000,00 грн З цієї суми почнемо наступного разу. Картка звірте з чеком терміналу 1 200,00 грн Переказ 0,00 грн Готово`

The money rows: `sale 1200.00 CARD at MAIN period 1, sale 900.00 CASH at MAIN period 1, refund 900.00 CARD at SECOND period 1`; the closes: `SECOND 1 true, MAIN 1 true`

- held: before any count, the sale by «Картка» and the sale in cash at MAIN, the return taken at SECOND by «Картка», in SECOND's drawer; each store's first count is its close № 1, and each row is in its own drawer's first period (`sale 1200.00 CARD at MAIN period 1, sale 900.00 CASH at MAIN period 1, refund 900.00 CARD at SECOND period 1`)

# Part 2. Staged: the first sale three calendar days back, the second and its return two, both first counts one business day back

**Staged: the sale three days back, the returned sale and its refund two; their drawer's days** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE sale SET sold_at = sold_at - interval '3 days', created_at = created_at - interval '3 days' WHERE id = '9900e9c6-2f99-4ebd-aea9-6972f6cab852';
UPDATE sale SET sold_at = sold_at - interval '2 days', created_at = created_at - interval '2 days' WHERE id = '9000a324-eb8a-45f5-9cf7-d9b547fec0ed';
UPDATE refund SET created_at = created_at - interval '2 days' WHERE id = '5061b366-5cac-44e1-8459-fc37d1fd4cd2';
SELECT to_char(sold_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || ((sold_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date FROM sale WHERE id = '9900e9c6-2f99-4ebd-aea9-6972f6cab852' UNION ALL SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || ((created_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date FROM refund WHERE id = '5061b366-5cac-44e1-8459-fc37d1fd4cd2';
SQL
```

```
SET
UPDATE 1
UPDATE 1
UPDATE 1
2026-12-15 00:35 2026-12-14
2026-12-16 00:35 2026-12-15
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
1 2026-12-16 true 500.00
1 2026-12-16 true 1000.00
```

**The first counts' business days now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE store_id WHEN 'a702e6b4-0d47-4c59-b140-cb6a0f60efa0' THEN 'MAIN' WHEN 'fd81a515-aa4f-423e-8a26-2f114bc15485' THEN 'SECOND' END || ' ' || business_day FROM cash_close WHERE is_opening;
SQL
```

```
SECOND 2026-12-16
MAIN 2026-12-16
```

The sale now: `2026-12-15 00:35`, the drawer's day 2026-12-14; the refund: `2026-12-16 00:35`, the drawer's day 2026-12-15; the closes: `SET
UPDATE 2
1 2026-12-16 true 500.00
1 2026-12-16 true 1000.00`

- held: the sale of 2026-12-14, before MAIN's first count of 2026-12-16; the return of 2026-12-15, before SECOND's first count of 2026-12-16

# Part 3. Лариса, MAIN's manager: «Інший день», 2026-12-14, the sale, «Готівка». Ліна, SECOND's manager: «Інший день», 2026-12-15, the return, «Готівка». The first counts read after

«Продаж» at Магазин на Ринку, 2026-12-14. The day's operations: `Продаж · 00:35 · Оксана
1 200,00 грн
Лоран шоколад шоколад × 1 · перший підрахунок 16.12
Картка`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Лариса Продаж · 00:35 · Лоран шоколад шоколад × 1 · Оксана 1 200,00 грн Зараз: Картка Це було до першого підрахунку 16.12 — суму в касі не змінить Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Лариса Каса відкрита · останнє закриття 17.12, 00:35 · Оксана Спосіб оплати змінено: Картка → Готівка. Це було до першого підрахунку 16.12 — суму в касі не змінює. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, буд`

«Повернення» at Магазин у ТЦ, 2026-12-15. The day's operations: `Повернення · 00:35 · Зоряна
900,00 грн
Лоран шоколад шоколад × 1 · перший підрахунок 16.12
Картка`

The card: `← Каса Змінити спосіб оплати Магазин у ТЦ · Ліна Повернення · 00:35 · Лоран шоколад шоколад × 1 · Зоряна 900,00 грн Зараз: Картка Це було до першого підрахунку 16.12 — суму в касі не змінить Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин у ТЦ · Ліна Каса відкрита · останнє закриття 17.12, 00:35 · Зоряна Спосіб оплати змінено: Картка → Готівка. Це було до першого підрахунку 16.12 — суму в касі не змінює. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який`

**The corrections: from and to, direction, the drawer, the close each explains, by whom** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || c.direction || ' at ' || CASE c.store_id WHEN 'a702e6b4-0d47-4c59-b140-cb6a0f60efa0' THEN 'MAIN' WHEN 'fd81a515-aa4f-423e-8a26-2f114bc15485' THEN 'SECOND' END || ' explains ' || coalesce(CASE k.store_id WHEN 'a702e6b4-0d47-4c59-b140-cb6a0f60efa0' THEN 'MAIN' WHEN 'fd81a515-aa4f-423e-8a26-2f114bc15485' THEN 'SECOND' END || ' ' || k.number || ' ' || k.is_opening, 'nothing') || ' ' || u.display_name, ', ' ORDER BY c.created_at) FROM payment_correction c JOIN app_user u ON u.id = c.actor_user_id LEFT JOIN cash_close k ON k.id = c.explains_close_id;
SQL
```

```
CARD CASH 1200.00 IN at MAIN explains MAIN 1 true Лариса, CARD CASH 900.00 OUT at SECOND explains SECOND 1 true Ліна
```

The corrections: `CARD CASH 1200.00 IN at MAIN explains MAIN 1 true Лариса, CARD CASH 900.00 OUT at SECOND explains SECOND 1 true Ліна`

- held: Лариса's «Продаж»: listed in her store's first count's period («перший підрахунок 16.12»), changeable; the card and the answer say it was before the first count and moves no sum in the drawer, nothing of a difference; recorded once

- held: Ліна's «Повернення»: listed in her store's first count's period («перший підрахунок 16.12»), changeable; the card and the answer say it was before the first count and moves no sum in the drawer, nothing of a difference; recorded once

- held: the sale's fix by Лариса at MAIN's drawer, naming MAIN's first count; the return's by Ліна at SECOND's, the drawer that paid it back, naming SECOND's first count (`CARD CASH 1200.00 IN at MAIN explains MAIN 1 true Лариса, CARD CASH 900.00 OUT at SECOND explains SECOND 1 true Ліна`)

The first counts through the API: {"MAIN": {"opening": true, "business_day": "2026-12-16", "counted": "1000.00", "expected": null, "difference": null, "explained": "1200.00", "unexplained": null, "explanations": [{"kind": "CORRECTION", "by": "Лариса", "cash": "1200.00"}]}, "SECOND": {"opening": true, "business_day": "2026-12-16", "counted": "500.00", "expected": null, "difference": null, "explained": "-900.00", "unexplained": null, "explanations": [{"kind": "CORRECTION", "by": "Ліна", "cash": "-900.00"}]}}

«Закриття · Магазин у ТЦ»: `16.12 · Зоряна
Перший підрахунок
00:35 · порахували 500,00`

SECOND's first count opened: `Сьогодні Продаж Замовлення Гроші Ще ← Закриття Перший підрахунок 16.12 Магазин у ТЦ · 00:35 · Зоряна Порахували 500,00 грн Картка оплати 0,00 грн · повернення 900,00 грн · звірте з чеком терміналу −900,00 грн Переказ 0,00 грн 00:35 Виправлення способу оплати Картка → Готівка Ліна −900,00 грн`

Its lists, as a reader hears them: ['- list "Картка й переказ":', '- list "Що змінили після підрахунку":']

- held: both first counts: no expected sum, no difference, nothing unexplained; SECOND's opened by Ліна lists the return's fix as changed after the count, nothing of a difference

# Part 4. Оксана closes MAIN counting 1 000, Зоряна SECOND counting 500; the reports, through the API

MAIN's close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 17.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

SECOND's close: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Зоряна · закриття 17.12 Мало бути 500,00 грн Порахували 500,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: today's closes: MAIN «Мало бути 1 000,00 грн», SECOND «Мало бути 500,00 грн», each its first count's, both «Збіглося до копійки»: the fixes moved no expected cash

The reports, by way:

- MAIN today: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '1200.00'}, 'CARD': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '-1200.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}
- SECOND today: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '-900.00'}, 'CARD': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '900.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}
- MAIN 2026-12-15: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '1200.00', 'went_out': '0.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}
- MAIN 2026-12-16: {'CASH': {'came_in': '900.00', 'went_out': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}
- SECOND 2026-12-16: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '0.00', 'went_out': '900.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}

- held: today's report: MAIN cash +1 200, card −1 200; SECOND, whose drawer paid the return, cash −900, card +900; the sale's day keeps it by card, the return's day its refund by card at SECOND, unchanged

The pages' console errors: {'oksana': [], 'zoriana': [], 'larysa': [], 'lina': []}

**Removed** — ran (exit 0, 1.3 s)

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
