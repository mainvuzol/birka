# Rehearsal: a payment taken in cash at another store but marked «Картка», fixed by the owner after that store's close: yesterday's «Звіт» and the next close

One server at main, `1a8a2bb`; started 2026-12-13 02:23:09 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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
2026-12-13 00:23:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=f3ccc5ec-5cda-478d-8ab0-bc9d391c34d6 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-814a5cc42b0c Creating 
 Container birka-kept-check-api-run-814a5cc42b0c Created 
2026-12-13 00:23:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=39edda37-b242-4cc6-af39-2bd01aedca2e role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-2a70e767c020 Creating 
 Container birka-kept-check-api-run-2a70e767c020 Created 
2026-12-13 00:23:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=301c8c5d-cab7-469d-9663-ea339274a1c7 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-a75f83e68a20 Creating 
 Container birka-kept-check-api-run-a75f83e68a20 Created 
2026-12-13 00:23:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=98935b50-717a-4342-8470-5d5f0555949a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-fdb690357885 Creating 
 Container birka-kept-check-api-run-fdb690357885 Created 
2026-12-13 00:23:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=c9387d53-9597-4f26-9532-ab9748d5d73c role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-c11075e3139c Creating 
 Container birka-kept-check-api-run-c11075e3139c Created 
2026-12-13 00:23:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=49c3f261-721e-4053-be3d-36aa2ae376a7 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-dfff027baf47 Creating 
 Container birka-kept-check-api-run-dfff027baf47 Created 
2026-12-13 00:23:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=0266da4c-bb62-4a8b-b910-986e16d76d4c role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-8fec4caf4ead Creating 
 Container birka-kept-check-api-run-8fec4caf4ead Created 
2026-12-13 00:23:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=e7ca9661-2d9c-49d9-98e7-de149119ceec role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
6f9cf3cb-7a07-446e-ad23-29b6074dc248
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-96372430a611 Creating 
 Container birka-kept-check-api-run-96372430a611 Created 
2026-12-13 00:23:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=f08e8492-4734-445e-afe0-9fa1e2b5c798 role=MANAGER
granted: 700000405 is MANAGER in SECOND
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
1 2026-12-11 true 500.00
1 2026-12-11 true 1000.00
```

The closes now: `SET
UPDATE 2
1 2026-12-11 true 500.00
1 2026-12-11 true 1000.00`

- held: Олена Винна owes SECOND 2000.00; 02:23 the first counts: SECOND 500, MAIN 1 000, a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 in cash at MAIN's till; Оксана taps «Картка»

The block's answer: 200 {"id":"e3734f04-ab7e-40aa-a8c6-098d900d3bef","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-13T00:23:39.541850Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-13T00:23:39.539327Z"}]}

It sent ['POST /api/v1/credits/2dc7a536-e120-4e34-8155-b8994a511b75/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Картка Проведіть на терміналі 300,00 грн Внесок 300,00 грн прийнято карткою. Залишок боргу 1 700,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 700,00 грн Відкрити борг До боргів`

- held: SECOND blocked; at MAIN's till Оксана takes 300 for Олена Винна's debt, marked «Картка»: recorded once; Олена Винна owes 1700.00

# Part 3. Оксана closes MAIN's drawer, counting 1 300, and writes why

**MAIN's close, its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' FROM cash_close WHERE store_id = 'bb9848d2-4c97-4e1c-9306-2138bfb732a7' AND NOT is_opening;
SQL
```

```
b48fc5c3-fdf4-44dc-9e4a-cbafbb636172 1300.00 of 1000.00 (300.00)
```

MAIN's close: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

- held: MAIN's close: «Надлишок 300,00 грн», the reason written (`1300.00 of 1000.00 (300.00)`)

# Part 4. The owner, «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», card to cash; today's «Звіт» through the API

**The correction: from and to, the close it explains** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(from_method, '-') || ' ' || to_method || ' ' || amount::text || ' ' || coalesce(explains_close_id::text, 'explains nothing') FROM payment_correction;
SQL
```

```
CARD CASH 300.00 b48fc5c3-fdf4-44dc-9e4a-cbafbb636172
```

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Власниця Внесок · 02:23 · Марсель чорний чорний × 1 · Оксана 300,00 грн Зараз: Картка Пояснить різницю закриття 12.12 Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Каса Магазин на Ринку · Власниця Змінити магазин Сьогодні закрито о 02:23 · Оксана Спосіб оплати змінено: Картка → Готівка. Пояснює різницю закриття 12.12. Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оп`

Today's «Звіт» at Магазин на Ринку, through the API: {"debt_payments": "300.00", "corrected_into_till": "0.00", "money": "300.00", "CASH": {"came_in": "0.00", "corrected": "300.00", "net": "300.00"}, "CARD": {"came_in": "300.00", "corrected": "-300.00", "net": "0.00"}}

- held: the owner's fix recorded once, explaining MAIN's close (`CARD CASH 300.00 b48fc5c3-fdf4-44dc-9e4a-cbafbb636172`); today's «Звіт»: the payment 300, the card's net 0, the cash's 300

# Part 5. Staged: the payment moved one calendar day back, as if taken yesterday and fixed today; yesterday's «Звіт» and today's, through the API

**Staged: the payment taken at MAIN moved one calendar day back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE credit_entry SET created_at = created_at - interval '1 day' WHERE kind = 'PAYMENT' AND taken_at_store_id = 'bb9848d2-4c97-4e1c-9306-2138bfb732a7';
SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') FROM credit_entry WHERE kind = 'PAYMENT' AND taken_at_store_id = 'bb9848d2-4c97-4e1c-9306-2138bfb732a7';
SQL
```

```
SET
UPDATE 1
2026-12-12 02:23
```

The payment now: `2026-12-12 02:23`

Yesterday's «Звіт» at Магазин на Ринку: {"debt_payments": "300.00", "corrected_into_till": "0.00", "money": "300.00", "CASH": {"came_in": "0.00", "corrected": "0.00", "net": "0.00"}, "CARD": {"came_in": "300.00", "corrected": "0.00", "net": "300.00"}}

Today's: {"debt_payments": "0.00", "corrected_into_till": "0.00", "money": "0.00", "CASH": {"came_in": "0.00", "corrected": "300.00", "net": "300.00"}, "CARD": {"came_in": "0.00", "corrected": "-300.00", "net": "-300.00"}}

- held: yesterday's «Звіт»: the payment 300 by card, as it was taken; the fix moved nothing there

- held: today's «Звіт»: the fix on its own day, card −300, cash +300, the till's sum unchanged

# Part 6. The next evening: Оксана counts 1 300 again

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
UPDATE 3
1 2026-12-10 true 500.00
1 2026-12-10 true 1000.00
2 2026-12-11 false 1300.00
```

The closes now: `SET
UPDATE 3
1 2026-12-10 true 500.00
1 2026-12-10 true 1000.00
2 2026-12-11 false 1300.00`

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 300,00 грн Порахували 1 300,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

Through the API: {"number": 3, "expected": "1300.00", "counted": "1300.00", "difference": "0.00", "card": {"came_in": "0.00", "went_out": "0.00", "corrected": "0.00", "net": "0.00"}, "reason_required": false}

- held: the next close: «Мало бути 1 300,00 грн», «Збіглося до копійки», the card 0; nothing asked — the fix, explaining the close before, is not counted again

The pages' console errors: {'zoriana': [], 'oksana': [], 'owner': []}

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
