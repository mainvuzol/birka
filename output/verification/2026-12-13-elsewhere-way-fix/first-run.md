> **First run, kept as it was.** 6 of 7 checks held. The one that did not was the script's: it expected MAIN's close to say «Картка звірте з чеком терміналу 0,00 грн», as a close with no correction does. With the card corrected, the close says the card's line in full: «Картка оплати 300,00 грн · повернення 0,00 грн · виправлено −300,00 грн · звірте з чеком терміналу 0,00 грн». The app's figures were as expected: «Мало бути 1 300,00 грн», «Збіглося до копійки». The check was corrected and run again: [rehearsal.md](rehearsal.md).

# Rehearsal: a payment taken by card at another store, its way changed there while its store is blocked

One server at main, `1a8a2bb`; started 2026-12-13 01:49:52 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.6 s)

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
2026-12-12 23:50:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=d5ea7885-e9ca-4b68-8942-13e19c6be9ba role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-16746b2a03fa Creating 
 Container birka-kept-check-api-run-16746b2a03fa Created 
2026-12-12 23:50:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=def41f3e-7b5a-4a2b-af4a-b56a3ef2ebcc role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-8e3fd1cd15ea Creating 
 Container birka-kept-check-api-run-8e3fd1cd15ea Created 
2026-12-12 23:50:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=dab16a5a-9e6a-4001-8446-607b44f2ce5d role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-73121d7c3d86 Creating 
 Container birka-kept-check-api-run-73121d7c3d86 Created 
2026-12-12 23:50:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=7fe1c337-97cc-4a4a-81ea-96f9af6289e3 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-997950097227 Creating 
 Container birka-kept-check-api-run-997950097227 Created 
2026-12-12 23:50:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=91bab1bb-a74e-40dd-80a9-9f5333455b14 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-9c0add628ab8 Creating 
 Container birka-kept-check-api-run-9c0add628ab8 Created 
2026-12-12 23:50:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=595a50b0-f3c5-40f3-98cf-bc4f45e8aac2 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-61224102969f Creating 
 Container birka-kept-check-api-run-61224102969f Created 
2026-12-12 23:50:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=828198ae-8502-437d-90ed-5989d1a1e758 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-cba1dbb814fe Creating 
 Container birka-kept-check-api-run-cba1dbb814fe Created 
2026-12-12 23:50:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=9b8572ef-ea70-4fc2-a146-129820206df1 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
dff846f3-f091-4719-ac93-67dc7211350d
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-062fad275a45 Creating 
 Container birka-kept-check-api-run-062fad275a45 Created 
2026-12-12 23:50:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=8e699e40-aebc-4918-9e8e-94d74a99f59d role=MANAGER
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

- held: Олена Винна owes SECOND 2000.00; 01:50 the first counts: SECOND 500, MAIN 1 000, a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 by card at MAIN's till, to Оксана

The block's answer: 200 {"id":"522839c3-bee7-4a6b-a1dc-6ecd1720e526","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T23:50:23.140514Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T23:50:23.138023Z"}]}

- held: SECOND blocked; at MAIN's till Оксана takes 300 by card for Олена Винна's debt of SECOND: recorded once; Олена Винна owes 1700.00

# Part 3. SECOND still blocked: Оксана, MAIN's «Каса», «Змінити спосіб оплати», card to cash

**The correction: what it corrects, from and to, at whose drawer** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE WHEN c.credit_entry_id IS NOT NULL THEN 'PAYMENT' ELSE 'OTHER' END || ' ' || coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || s.code FROM payment_correction c JOIN store s ON s.id = c.store_id;
SQL
```

```
PAYMENT CARD CASH 300.00 MAIN
```

The list and the card: `01:50
Внесок
Марсель чорний чорний × 1 || ← Каса Змінити спосіб оплати Магазин на Ринку · Оксана Внесок · 01:50 300,00 грн Зараз: Картка Готівка Картка зараз Переказ Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Продаж Замовлення Каса Ще Каса Магазин на Ринку · Оксана Каса відкрита · останнє закриття 12.12, 01:50 · Оксана Спосіб оплати змінено: Картка → Готівка. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття`

- held: SECOND still blocked, the way changed once at MAIN's «Каса»: «Спосіб оплати змінено: Картка → Готівка.»; at MAIN's drawer (`PAYMENT CARD CASH 300.00 MAIN`)

The owner lets SECOND trade again: 200 {"id":"522839c3-bee7-4a6b-a1dc-6ecd1720e526","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T23:50:29.208829Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T23:50:29.207086Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

# Part 4. Оксана closes MAIN's drawer, counting 1 300; Зоряна closes SECOND's, counting 500

**MAIN's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '9c736c32-05d8-48f3-a13a-1c2fb27d0ba2';
SQL
```

```
opening 1000.00, 1300.00 of 1300.00 (0.00)
```

**SECOND's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '522839c3-bee7-4a6b-a1dc-6ecd1720e526';
SQL
```

```
opening 500.00, 500.00 of 500.00 (0.00)
```

MAIN's close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 300,00 грн Порахували 1 300,00 грн Збіглося до копійки Картка оплати 300,00 грн · повернення 0,00 грн · виправлено −300,00 грн · звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

SECOND's close: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Зоряна · закриття 12.12 Мало бути 500,00 грн Порахували 500,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- DID NOT HOLD: MAIN's close: «Мало бути 1 300,00 грн», «Збіглося до копійки», «Картка … 0,00 грн»: the 300 in its cash (`opening 1000.00, 1300.00 of 1300.00 (0.00)`)

> **Finding:** MAIN's close: «Мало бути 1 300,00 грн», «Збіглося до копійки», «Картка … 0,00 грн»: the 300 in its cash (`opening 1000.00, 1300.00 of 1300.00 (0.00)`)


- held: SECOND's close: «Мало бути 500,00 грн», «Збіглося до копійки»: nothing of it (`opening 500.00, 500.00 of 500.00 (0.00)`)

# Part 5. Today's «Звіт про продажі»: through the API, then on the owner's page

Through the API, by store: {"Магазин на Ринку": {"sales": 0, "debt_payments": "300.00", "corrected_into_till": "0.00", "money": "300.00"}, "Магазин у ТЦ": {"sales": 1, "debt_payments": "600.00", "corrected_into_till": "0.00", "money": "600.00"}}

On the owner's page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Сьогодні · 13.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» Усі разом ПРОДАЖІ Продажі 0,00 0 · 0 шт. 2 600,00 1 · 1 шт. 2 600,00 1 · 1 шт. Повернення 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. З урахуванням повернень 0,00 2 600,00 2 600,00 ГРОШІ Оплачено одразу повністю 0,00 0,00 0,00 Внески за борг 300,00 600,00 900,00 Віддано при поверненнях 0,00 0,00 0,00 Разом 300,00 600,00 900,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 300,00 600,00 900,00 Картка 0,00 0,00 0,00 Переказ 0,00 0,00 0,00 Виправлення способу оплати: картка −300,00 грн, готівка +300,00 грн («Магазин на Ринку») Моделі Продажі й повернення Як рахуємо`

- held: today's report: at «Магазин на Ринку» the 300 in «Готівка», «Картка» 0,00; «Магазин у ТЦ» only the 600 paid at its sale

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- MAIN's close: «Мало бути 1 300,00 грн», «Збіглося до копійки», «Картка … 0,00 грн»: the 300 in its cash (`opening 1000.00, 1300.00 of 1300.00 (0.00)`)
