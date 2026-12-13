# Rehearsal: a payment taken by card at another store, its way changed there while its store is blocked

One server at main, `1a8a2bb`; started 2026-12-13 01:51:38 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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
2026-12-12 23:51:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=a1f73e49-655c-4096-9dc6-855b7c105c0c role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-1c85eb113186 Creating 
 Container birka-kept-check-api-run-1c85eb113186 Created 
2026-12-12 23:51:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=29d751bc-da95-49c1-9bf5-a12ec9b7d2f6 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-202415145a14 Creating 
 Container birka-kept-check-api-run-202415145a14 Created 
2026-12-12 23:51:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=c3e2e1fa-4939-4b63-a7e7-94d0b33d5745 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-789c067fd06e Creating 
 Container birka-kept-check-api-run-789c067fd06e Created 
2026-12-12 23:51:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=1b43de1e-44bb-4cf5-9e12-448121ceb9fb role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-5f6ae91f8d44 Creating 
 Container birka-kept-check-api-run-5f6ae91f8d44 Created 
2026-12-12 23:51:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=d32d9f0d-2e50-46e7-90ac-cafbd55cc205 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-f3984ea17efe Creating 
 Container birka-kept-check-api-run-f3984ea17efe Created 
2026-12-12 23:51:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=8af43f68-f546-4997-8637-1fe5abb1979d role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-37ef0a4a2d2b Creating 
 Container birka-kept-check-api-run-37ef0a4a2d2b Created 
2026-12-12 23:51:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=f8909c4a-fe77-4e93-bbb0-e3266912e6ca role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-2e9d3f30378e Creating 
 Container birka-kept-check-api-run-2e9d3f30378e Created 
2026-12-12 23:52:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=e05c6dce-61a3-4db0-9f1b-99d0d83814ff role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
c977e277-ce0e-4846-b7f6-62d042f8daae
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-43e7c8799984 Creating 
 Container birka-kept-check-api-run-43e7c8799984 Created 
2026-12-12 23:52:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=fa4b7f94-2aa7-4460-b1ee-c79e08249cce role=MANAGER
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

- held: Олена Винна owes SECOND 2000.00; 01:52 the first counts: SECOND 500, MAIN 1 000, a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 by card at MAIN's till, to Оксана

The block's answer: 200 {"id":"ce6f6991-9159-4932-b399-3621c4700003","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T23:52:08.029345Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T23:52:08.027327Z"}]}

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

The list and the card: `01:52
Внесок
Марсель чорний чорний × 1 || ← Каса Змінити спосіб оплати Магазин на Ринку · Оксана Внесок · 01:52 300,00 грн Зараз: Картка Готівка Картка зараз Переказ Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Продаж Замовлення Каса Ще Каса Магазин на Ринку · Оксана Каса відкрита · останнє закриття 12.12, 01:52 · Оксана Спосіб оплати змінено: Картка → Готівка. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття`

- held: SECOND still blocked, the way changed once at MAIN's «Каса»: «Спосіб оплати змінено: Картка → Готівка.»; at MAIN's drawer (`PAYMENT CARD CASH 300.00 MAIN`)

The owner lets SECOND trade again: 200 {"id":"ce6f6991-9159-4932-b399-3621c4700003","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T23:52:14.010618Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T23:52:14.008775Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

# Part 4. Оксана closes MAIN's drawer, counting 1 300; Зоряна closes SECOND's, counting 500

**MAIN's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '3df720bf-98b1-4b7c-bc0e-7cc1720daa11';
SQL
```

```
opening 1000.00, 1300.00 of 1300.00 (0.00)
```

**SECOND's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = 'ce6f6991-9159-4932-b399-3621c4700003';
SQL
```

```
opening 500.00, 500.00 of 500.00 (0.00)
```

MAIN's close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 300,00 грн Порахували 1 300,00 грн Збіглося до копійки Картка оплати 300,00 грн · повернення 0,00 грн · виправлено −300,00 грн · звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

SECOND's close: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Зоряна · закриття 12.12 Мало бути 500,00 грн Порахували 500,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: MAIN's close: «Мало бути 1 300,00 грн», «Збіглося до копійки», «Картка оплати 300,00 грн · повернення 0,00 грн · виправлено −300,00 грн · звірте з чеком терміналу 0,00 грн»: the 300 in its cash (`opening 1000.00, 1300.00 of 1300.00 (0.00)`)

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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
