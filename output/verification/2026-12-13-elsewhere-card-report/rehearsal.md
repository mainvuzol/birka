# Rehearsal: a blocked store's debt paid by card at another store, and each store's money

One server at main, `1a8a2bb`; started 2026-12-13 01:34:43 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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
2026-12-12 23:35:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=0dbf6a13-ebaa-44ac-8bb5-26fcf30c2102 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-eb67f0d601ae Creating 
 Container birka-kept-check-api-run-eb67f0d601ae Created 
2026-12-12 23:35:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=99093aa9-0886-4217-9066-159331991caa role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-744c5ba9181e Creating 
 Container birka-kept-check-api-run-744c5ba9181e Created 
2026-12-12 23:35:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=62fe7e91-0c00-4c89-b263-3d3ba5cc870a role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-76b762617235 Creating 
 Container birka-kept-check-api-run-76b762617235 Created 
2026-12-12 23:35:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=5562c249-c890-4cbe-9283-9a14d9e82f0f role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-f279dc04cf2c Creating 
 Container birka-kept-check-api-run-f279dc04cf2c Created 
2026-12-12 23:35:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=9ec9a1a0-2991-4d36-a1df-96c3d0a55ce6 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-70a652e0bae9 Creating 
 Container birka-kept-check-api-run-70a652e0bae9 Created 
2026-12-12 23:35:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=1368232b-b5b2-4344-9258-b3fbf1063c21 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-d57259bdc843 Creating 
 Container birka-kept-check-api-run-d57259bdc843 Created 
2026-12-12 23:35:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=e819f936-a020-4770-b35d-271cbbe8ca79 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-37ca6ffdb02a Creating 
 Container birka-kept-check-api-run-37ca6ffdb02a Created 
2026-12-12 23:35:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=a2287824-0407-4535-8a10-935b12bcf635 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
84e92796-570f-441d-bbff-546dfba1128e
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-dce605c4fb46 Creating 
 Container birka-kept-check-api-run-dce605c4fb46 Created 
2026-12-12 23:35:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=05b53ca5-59fc-4500-85ef-d4d5c3fbefa6 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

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

- held: 01:35 the first counts: SECOND 500 by Зоряна, MAIN 1 000 by Оксана, on their pages; a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 by card at MAIN's till, to Оксана; SECOND trades again

The block's answer: 200 {"id":"7fb3ed26-8247-4c1f-a247-4cd36ab8b619","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T23:35:13.626232Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T23:35:13.623541Z"}]}

**The payments taken by another store: the debt's store, the sum, the way, the store that took it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.code || ' ' || e.amount::text || ' ' || e.payment_method || ' ' || t.code FROM credit_entry e
JOIN customer_credit c ON c.id = e.credit_id JOIN store s ON s.id = c.store_id
JOIN store t ON t.id = e.taken_at_store_id WHERE e.kind = 'PAYMENT';
SQL
```

```
SECOND 300.00 CARD MAIN
```

It sent ['POST /api/v1/credits/6510fe4e-410e-44c7-815f-5bfe97c8905b/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Картка Проведіть на терміналі 300,00 грн Внесок 300,00 грн прийнято карткою. Залишок боргу 1 700,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 700,00 грн Відкрити борг До боргів`

- held: SECOND blocked; at MAIN's till Оксана takes 300 by card for Олена Винна's debt of SECOND: recorded once, taken by MAIN (`SECOND 300.00 CARD MAIN`); Олена Винна owes 1700.00

The owner lets SECOND trade again: 200 {"id":"7fb3ed26-8247-4c1f-a247-4cd36ab8b619","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T23:35:16.931330Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T23:35:16.930034Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

# Part 3. Олена Винна pays 200 in cash at SECOND's till, to Зоряна

Зоряна's till: `Продаж Замовлення Каса Ще Внесок записано Магазин у ТЦ · Зоряна Готівка У касу 200,00 грн Внесок 200,00 грн прийнято готівкою. Залишок боргу 1 500,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 500,00 грн Усього винні магазину «Магазин у ТЦ» 1 500,00 грн Відкрити борг До боргів`

- held: SECOND trades again; Зоряна takes 200 in cash at its till: Олена Винна owes 1500.00

# Part 4. Оксана closes MAIN's drawer, counting 1 000; Зоряна closes SECOND's, counting 700

**MAIN's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '53d0aaf4-89f2-4b79-a9eb-955bc5e3204e';
SQL
```

```
opening 1000.00, 1000.00 of 1000.00 (0.00)
```

**SECOND's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '7fb3ed26-8247-4c1f-a247-4cd36ab8b619';
SQL
```

```
opening 500.00, 700.00 of 700.00 (0.00)
```

MAIN's close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн Готово`

SECOND's close: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Зоряна · закриття 12.12 Мало бути 700,00 грн Порахували 700,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: MAIN's close: «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком терміналу 300,00 грн»: the card beside the drawer, not in it (`opening 1000.00, 1000.00 of 1000.00 (0.00)`)

- held: SECOND's close: «Мало бути 700,00 грн», «Збіглося до копійки»: its own 200, not MAIN's 300 (`opening 500.00, 700.00 of 700.00 (0.00)`)

# Part 5. Today's «Звіт про продажі»: through the API, then on the owner's page

Through the API, by store: {"Магазин на Ринку": {"sales": 0, "sold": "0.00", "paid_in_full": "0.00", "debt_payments": "300.00", "money": "300.00", "cash": null, "card": null, "transfer": null}, "Магазин у ТЦ": {"sales": 1, "sold": "2600.00", "paid_in_full": "0.00", "debt_payments": "800.00", "money": "800.00", "cash": null, "card": null, "transfer": null}}

On the owner's page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Сьогодні · 13.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» Усі разом ПРОДАЖІ Продажі 0,00 0 · 0 шт. 2 600,00 1 · 1 шт. 2 600,00 1 · 1 шт. Повернення 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. З урахуванням повернень 0,00 2 600,00 2 600,00 ГРОШІ Оплачено одразу повністю 0,00 0,00 0,00 Внески за борг 300,00 800,00 1 100,00 Віддано при поверненнях 0,00 0,00 0,00 Разом 300,00 800,00 1 100,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 0,00 800,00 800,00 Картка 300,00 0,00 300,00 Переказ 0,00 0,00 0,00 Моделі Продажі й повернення Як рахуємо`

- held: today's report: «Внески за борг» 300 at «Магазин на Ринку», by card; 800 at «Магазин у ТЦ», the 600 paid at the sale and the 200, in cash; 1 100 together

The pages' console errors: {'zoriana': [], 'oksana': [], 'owner': []}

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
