# Rehearsal: a part of each of a buyer's two debts paid from her card in «Покупці», both left open

One server at main, `25a1291`; started 2026-12-15 22:21:25 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `25a1291`; Ірина Боржник's two debts; MAIN's first count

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

**Install step 3, the images, at `25a1291`** — held (exit 0, 7.5 s)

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

**Install step 4 and 8's directory, at `25a1291`** — held (exit 0, 10.6 s)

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
25a1291
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `25a1291`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.8 s)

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
2026-12-15 20:21:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=1f04ee90-860b-4795-a4b0-6b796f41f4bd role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-5196ede3cbb7 Creating 
 Container birka-kept-check-api-run-5196ede3cbb7 Created 
2026-12-15 20:21:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=079d1025-ee5d-4382-a9cf-e569a235c13c role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-16caee016195 Creating 
 Container birka-kept-check-api-run-16caee016195 Created 
2026-12-15 20:21:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=9e9c37b9-25c7-4486-8efe-64b93875aaa7 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-104f78efc183 Creating 
 Container birka-kept-check-api-run-104f78efc183 Created 
2026-12-15 20:21:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=f4c1feee-79af-4a2a-9c0f-82e01b601d29 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-4454c68d2807 Creating 
 Container birka-kept-check-api-run-4454c68d2807 Created 
2026-12-15 20:21:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=418a222e-0a4e-4a82-b273-b371cf812da9 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-1ec58896988c Creating 
 Container birka-kept-check-api-run-1ec58896988c Created 
2026-12-15 20:21:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=31b708ee-313d-4b91-a4d4-64c7e5d8cf22 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-fdfd958c71a9 Creating 
 Container birka-kept-check-api-run-fdfd958c71a9 Created 
2026-12-15 20:21:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=16d8d1ca-eb34-4482-b159-c53d3f9a9cd2 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-df31cea4b084 Creating 
 Container birka-kept-check-api-run-df31cea4b084 Created 
2026-12-15 20:21:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=aca012b1-585a-4924-be68-85a50a0ecbc0 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
dceb55b7-a5fc-4ccb-840e-3c15b1eee8ac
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
1 2026-12-14 true 1000.00
```

The closes now: `SET
UPDATE 1
1 2026-12-14 true 1000.00`

- held: two debts of Ірина Боржник: 1 500 and 1 000 owed; 22:21 MAIN's first count, 1 000, a business day back

# Part 2. Оксана, «Ще» › «Покупці», Ірина Боржник's card: «Внесок», 600 of «Лоран шоколад»; «Внесок» again, 400 of «Лоран бежевий»

Her card: `Продаж Замовлення Каса Ще ← Покупці Ірина Боржник Магазин на Ринку · Оксана ІБ 0671234567 Скопіювати МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 2 500,00 грн Лоран бежевий бежевий × 1 Сплачено 800,00 грн з 1 800,00 грн 1 000,00 грн Лоран шоколад шоколад × 1 Сплачено 500,00 грн з 2 000,00 грн 1 500,00 грн ІСТОРІЯ 15.12 «Магазин на Ринку» Внесок · готівка 22:21 · Власниця · Лоран бежевий бежевий × 1 800,00 грн 15.12 «Магазин на Ринку» Частинами 22:21 · Лоран бежевий бежевий × 1 1 800,00 грн 15.12 «Магазин на Ринку» Внесок · готівка 22:21 · Власниця · Лоран шоколад шоколад × 1 500,00 грн 15.12 «Магазин на Ринку» Частинами 22:21 · Лоран шоколад шоколад × 1 2 000,00 грн Ім’я й телефон зберігаємо, поки є борг, і ще рік після того, як його закрито (3 роки — після списання). Внесок`

«На який борг вносить?»: `Лоран бежевий бежевий × 1
з 15.12 · останній внесок 15.12
1 000,00 грн
Лоран шоколад шоколад × 1
з 15.12 · останній внесок 15.12
1 500,00 грн`

The first paid: `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 600,00 грн Внесок 600,00 грн прийнято готівкою. Залишок боргу 900,00 грн. Лоран шоколад шоколад × 1 Залишок боргу 900,00 грн Усього винні магазину «Магазин на Ринку» 1 900,00 грн Відкрити борг Ірина Боржник`

Back on her card: `Продаж Замовлення Каса Ще ← Покупці Ірина Боржник Магазин на Ринку · Оксана ІБ 0671234567 Скопіювати МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 1 900,00 грн Лоран бежевий бежевий × 1 Сплачено 800,00 грн з 1 800,00 грн 1 000,00 грн Лоран шоколад шоколад × 1 Сплачено 1 100,00 грн з 2 000,00 грн 900,00 грн ІСТОРІЯ 15.12 «Магазин на Ринку» Внесок · готівка 22:22 · Оксана · Лоран шоколад шоколад × 1 600,00 грн 15.12 «Магазин на Ринку» Внесок · готівка 22:21 · Власниця · Лоран бежевий бежевий × 1 800,00 грн 15.12 «Магазин на Ринку» Частинами 22:21 · Лоран бежевий бежевий × 1 1 800,00 грн 15.12 «Магазин на Ринку» Внесок · готівка 22:21 · Власниця · Лоран шоколад шоколад × 1 500,00 грн 15.12 «Магазин на Ринку» Частинами 22:21 · Лоран шоколад шоколад × 1 2 000,00 грн Ім’я й телефон зберігаємо, поки є борг, і ще рік після того, як його закрито (3 роки — після списання). Внесок`

«Внесок» again: `Лоран бежевий бежевий × 1
з 15.12 · останній внесок 15.12
1 000,00 грн
Лоран шоколад шоколад × 1
з 15.12 · останній внесок 15.12
900,00 грн`

The second paid: `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 400,00 грн Внесок 400,00 грн прийнято готівкою. Залишок боргу 600,00 грн. Лоран бежевий бежевий × 1 Залишок боргу 600,00 грн Усього винні магазину «Магазин на Ринку» 1 500,00 грн Відкрити борг Ірина Боржник`

Back on her card: `Продаж Замовлення Каса Ще ← Покупці Ірина Боржник Магазин на Ринку · Оксана ІБ 0671234567 Скопіювати МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 1 500,00 грн Лоран бежевий бежевий × 1 Сплачено 1 200,00 грн з 1 800,00 грн 600,00 грн Лоран шоколад шоколад × 1 Сплачено 1 100,00 грн з 2 000,00 грн 900,00 грн ІСТОРІЯ 15.12 «Магазин на Ринку» Внесок · готівка 22:22 · Оксана · Лоран бежевий бежевий × 1 400,00 грн 15.12 «Магазин на Ринку» Внесок · готівка 22:22 · Оксана · Лоран шоколад шоколад × 1 600,00 грн 15.12 «Магазин на Ринку» Внесок · готівка 22:21 · Власниця · Лоран бежевий бежевий × 1 800,00 грн 15.12 «Магазин на Ринку» Частинами 22:21 · Лоран бежевий бежевий × 1 1 800,00 грн 15.12 «Магазин на Ринку» Внесок · готівка 22:21 · Власниця · Лоран шоколад шоколад × 1 500,00 грн 15.12 «Магазин на Ринку» Частинами 22:21 · Лоран шоколад шоколад × 1 2 000,00 грн Ім’я й телефон зберігаємо, поки є борг, і ще`

It sent ['POST /api/v1/credits/8aea15fc-bbc3-46cb-96d4-6be6a89bdcab/payments 201', 'POST /api/v1/credits/5dbd33ab-3af3-4230-a548-142be712f9c3/payments 201']

- held: «Внесок» with two debts: «На який борг вносить?», both offered, nothing chosen: `Лоран бежевий бежевий × 1
з 15.12 · останній внесок 15.12
1 000,00 грн
Лоран шоколад шоколад × 1
з 15.12 · останній внесок 15.12
1 500,00 грн`

- held: 600 of «Лоран шоколад»: «Залишок боргу 900,00 грн»; back on her card, «Внесок» asks again, both still offered, 900 and 1 000

- held: 400 of «Лоран бежевий»: «Залишок боргу 600,00 грн»; two payments recorded, one each

**Her debts and their payments** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(c.status || ' ' || e.amount::text, ', ' ORDER BY e.amount DESC) FROM customer_credit c JOIN credit_entry e ON e.credit_id = c.id AND e.kind = 'PAYMENT' WHERE c.id IN ('8aea15fc-bbc3-46cb-96d4-6be6a89bdcab', '5dbd33ab-3af3-4230-a548-142be712f9c3') AND e.amount IN (600, 400);
SQL
```

```
OPEN 600.00, OPEN 400.00
```

The database: `OPEN 600.00, OPEN 400.00`; owed, through the API: ['900.00', '600.00']

- held: each debt paid by its own payment, both open: 900 and 600 owed (`OPEN 600.00, OPEN 400.00`)

# Part 3. «Покупці»: «Винні зараз», «Сплачені»

«Винні зараз»: `Продаж Замовлення Каса Ще ← Ще Покупці Ті, хто купує частинами Ім’я або телефон Винні зараз Сплачені Списані МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 1 500,00 грн 1 покупець · 2 борги ІБ Ірина Боржник 0671234567 · 2 борги · останній внесок 15.12 1 500,00 грн Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.`

«Сплачені»: `Продаж Замовлення Каса Ще ← Ще Покупці Ті, хто купує частинами Ім’я або телефон Винні зараз Сплачені Списані МАГАЗИН «МАГАЗИН НА РИНКУ» Сплачених боргів тут немає. Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.`

- held: Ірина Боржник under «Винні зараз», 1 500 on one row, two debts; not under «Сплачені»

# Part 4. Оксана closes MAIN's drawer counting 2 000

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 15.12 Мало бути 2 000,00 грн Порахували 2 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: the close: «Мало бути 2 000,00 грн» — the first count's 1 000 and both parts — «Збіглося до копійки»

The pages' console errors: {'oksana': []}

**Removed** — ran (exit 0, 1.2 s)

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
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
