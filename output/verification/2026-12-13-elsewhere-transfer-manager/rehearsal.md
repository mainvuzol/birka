# Rehearsal: a payment taken in cash at another store but marked «Переказ», found at its close, fixed by that store's manager while its store is blocked

One server at main, `1a8a2bb`; started 2026-12-13 02:14:17 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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
2026-12-13 00:14:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=5758fcea-f7ff-4777-9bac-65df2c7845bb role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-a19cc7b46513 Creating 
 Container birka-kept-check-api-run-a19cc7b46513 Created 
2026-12-13 00:14:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=3ef140b0-6b27-4f2c-9df7-545de804d3d5 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-23e3d5fc70ee Creating 
 Container birka-kept-check-api-run-23e3d5fc70ee Created 
2026-12-13 00:14:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=bac88ddc-4b46-4f7b-9561-df1dad338937 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-26ab1de2ca68 Creating 
 Container birka-kept-check-api-run-26ab1de2ca68 Created 
2026-12-13 00:14:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=10c5254e-bd4e-4be4-911b-4fa84f2af78e role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-e241e34ed4b3 Creating 
 Container birka-kept-check-api-run-e241e34ed4b3 Created 
2026-12-13 00:14:37 [info     ] people.granted                 [app.modules.identity.people] membership_id=43930488-18e9-4c81-9458-5500cb1ff7e2 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-4a576cac210c Creating 
 Container birka-kept-check-api-run-4a576cac210c Created 
2026-12-13 00:14:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=a4439033-e27c-458e-927b-74abeb9eb224 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-7f21c956c8f7 Creating 
 Container birka-kept-check-api-run-7f21c956c8f7 Created 
2026-12-13 00:14:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=6e464cff-8503-49e1-b8ae-3797c826667a role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-7637ea9a7b97 Creating 
 Container birka-kept-check-api-run-7637ea9a7b97 Created 
2026-12-13 00:14:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=0d63dffa-f165-4775-8c6c-2aac2aecfa42 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
3593f62c-e0d6-43b7-905f-7a8a3f866976
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-c0f0b52033f6 Creating 
 Container birka-kept-check-api-run-c0f0b52033f6 Created 
2026-12-13 00:14:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=1d1e3fee-9cdf-4d89-ac5a-d56038c885e8 role=MANAGER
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

- held: Олена Винна owes SECOND 2000.00; 02:14 the first counts: SECOND 500, MAIN 1 000, a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 in cash at MAIN's till; Оксана taps «Переказ»

The block's answer: 200 {"id":"3aa5dfbe-87a1-4946-b48e-dd684fc7dd95","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-13T00:14:48.585840Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-13T00:14:48.583437Z"}]}

It sent ['POST /api/v1/credits/81e891ae-9bba-4192-96a2-868285cb558e/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Переказ Перевірте, що переказ надійшов 300,00 грн Внесок 300,00 грн прийнято переказом. Залишок боргу 1 700,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 700,00 грн Відкрити борг До боргів`

- held: SECOND blocked; at MAIN's till Оксана takes 300 for Олена Винна's debt of SECOND, marked «Переказ»: recorded once; Олена Винна owes 1700.00

# Part 3. Оксана closes MAIN's drawer, counting 1 300, and writes why

**MAIN's close, its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' FROM cash_close WHERE store_id = '905ee62b-b449-41ea-a4a6-5dda69901354' AND NOT is_opening;
SQL
```

```
5dc885d3-7ca4-4dbd-ba92-ecf44a5e1ac7 1300.00 of 1000.00 (300.00)
```

MAIN's close: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 300,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

After the reason: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 300,00 грн Причина: «Внесок прийняли готівкою, а позначили переказ» · Оксана Причину записано. Власник отримає повідомлення. Готово`

- held: MAIN's close: «Мало бути 1 000,00 грн», «Надлишок 300,00 грн», «Переказ 300,00 грн» beside the drawer, the card 0; the reason written (`1300.00 of 1000.00 (300.00)`)

# Part 4. SECOND still blocked: Лариса, a manager of MAIN, «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», transfer to cash

**The correction: what it corrects, from and to, at whose drawer, the close it explains, by whom** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE WHEN c.credit_entry_id IS NOT NULL THEN 'PAYMENT' ELSE 'OTHER' END || ' ' || coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || s.code || ' ' || coalesce(c.explains_close_id::text, 'explains nothing') || ' ' || u.display_name FROM payment_correction c JOIN store s ON s.id = c.store_id JOIN app_user u ON u.id = c.actor_user_id;
SQL
```

```
PAYMENT TRANSFER CASH 300.00 MAIN 5dc885d3-7ca4-4dbd-ba92-ecf44a5e1ac7 Лариса
```

The day's operations: `Внесок · 02:14 · Оксана
300,00 грн
Марсель чорний чорний × 1 · закриття 12.12
Переказ`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Лариса Внесок · 02:14 · Марсель чорний чорний × 1 · Оксана 300,00 грн Зараз: Переказ Пояснить різницю закриття 12.12 Готівка Картка Переказ зараз Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Лариса Сьогодні закрито о 02:14 · Оксана Спосіб оплати змінено: Переказ → Готівка. Пояснює різницю закриття 12.12. Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закриття й різниці`

- held: SECOND still blocked, Лариса's fix: the card says «Зараз: Переказ», «Пояснить різницю закриття …»; recorded once, at MAIN's drawer, explaining MAIN's close, by her (`PAYMENT TRANSFER CASH 300.00 MAIN 5dc885d3-7ca4-4dbd-ba92-ecf44a5e1ac7 Лариса`)

# Part 5. MAIN's close read again, through the API and in «Закриття» on Лариса's page; today's «Звіт про продажі»; SECOND trades again

Through the API: {"business_day": "2026-12-12", "expected": "1000.00", "counted": "1300.00", "difference": "300.00", "reason": "Внесок прийняли готівкою, а позначили переказ", "explained": "300.00", "unexplained": "0.00", "transfer": {"came_in": "300.00", "went_out": "0.00", "corrected": "0.00", "net": "300.00"}, "explanations": [{"kind": "CORRECTION", "by": "Лариса"}]}

On Лариса's page: `Сьогодні Продаж Замовлення Гроші Ще ← Каса Закриття Магазин на Ринку · Лариса 12.12 · Оксана Надлишок 300,00 грн 02:14 · порахували 1 300,00 · мало бути 1 000,00 · пояснено +300,00 11.12 · Оксана Перший підрахунок 02:14 · порахували 1 000,00`

- held: MAIN's close: its 300 explained by Лариса's correction, nothing unexplained; «Закриття» says «Надлишок 300,00 грн» and «пояснено +300,00»

Through the API, by store: {"Магазин на Ринку": {"sales": 0, "debt_payments": "300.00", "corrected_into_till": "0.00", "money": "300.00"}, "Магазин у ТЦ": {"sales": 1, "debt_payments": "600.00", "corrected_into_till": "0.00", "money": "600.00"}}

On the owner's page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Сьогодні · 13.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» заблоковано Усі разом ПРОДАЖІ Продажі 0,00 0 · 0 шт. 2 600,00 1 · 1 шт. 2 600,00 1 · 1 шт. Повернення 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. З урахуванням повернень 0,00 2 600,00 2 600,00 ГРОШІ Оплачено одразу повністю 0,00 0,00 0,00 Внески за борг 300,00 600,00 900,00 Віддано при поверненнях 0,00 0,00 0,00 Разом 300,00 600,00 900,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 300,00 600,00 900,00 Картка 0,00 0,00 0,00 Переказ 0,00 0,00 0,00 Виправлення способу оплати: переказ −300,00 грн, готівка +300,00 грн («Магазин на Ринку») Моделі Продажі й повернення Як рахуємо`

The owner lets SECOND trade again: 200 {"id":"3aa5dfbe-87a1-4946-b48e-dd684fc7dd95","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-13T00:15:03.257137Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-13T00:15:03.253144Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

- held: today's report: at «Магазин на Ринку» the 300 in «Готівка», «Переказ» 0,00; SECOND trades again

The pages' console errors: {'zoriana': [], 'oksana': [], 'larysa': [], 'owner': []}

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
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
