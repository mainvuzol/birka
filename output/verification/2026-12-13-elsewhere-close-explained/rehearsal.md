# Rehearsal: a payment taken in cash at another store but marked «Картка», found at its close, fixed by the owner while its store is blocked

One server at main, `1a8a2bb`; started 2026-12-13 01:57:46 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 2.6 s)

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
2026-12-12 23:58:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=bab3255c-f265-4d56-a58e-d724e79e63b1 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-22020e293bc5 Creating 
 Container birka-kept-check-api-run-22020e293bc5 Created 
2026-12-12 23:58:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=39dd61e5-92e5-45bd-90cd-a9832c143e4c role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-6232c0186e3b Creating 
 Container birka-kept-check-api-run-6232c0186e3b Created 
2026-12-12 23:58:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=a7a629e2-0bac-4867-bab2-81da22e34b6c role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-980a80cd1a84 Creating 
 Container birka-kept-check-api-run-980a80cd1a84 Created 
2026-12-12 23:58:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=083097e4-c89a-4b1f-9a8a-d24227e89914 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-7c01e4565011 Creating 
 Container birka-kept-check-api-run-7c01e4565011 Created 
2026-12-12 23:58:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=3379a5ab-eb31-4ecb-8314-149507730345 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-d8d4bcea8b01 Creating 
 Container birka-kept-check-api-run-d8d4bcea8b01 Created 
2026-12-12 23:58:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=1189277f-ddf9-4d02-be6c-862a056c65a0 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-e30a8f881079 Creating 
 Container birka-kept-check-api-run-e30a8f881079 Created 
2026-12-12 23:58:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=5b8ae9a0-1f9c-40a5-9141-c847d764e4b2 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-8e0da1e74caf Creating 
 Container birka-kept-check-api-run-8e0da1e74caf Created 
2026-12-12 23:58:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=42f70340-f2a7-4e3c-8f89-a3000316800c role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
2e8a8af1-b354-4e15-b0aa-f69d40ce43fd
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-9fb07dd17654 Creating 
 Container birka-kept-check-api-run-9fb07dd17654 Created 
2026-12-12 23:58:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=64f6446a-6611-4341-8a2b-f7d1f7cac30d role=MANAGER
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

- held: Олена Винна owes SECOND 2000.00; 01:58 the first counts: SECOND 500, MAIN 1 000, a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 in cash at MAIN's till; Оксана taps «Картка»

The block's answer: 200 {"id":"aaf05cfc-31c4-4e8e-a097-637bb9f7c9bb","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T23:58:17.120399Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T23:58:17.117873Z"}]}

- held: SECOND blocked; at MAIN's till Оксана takes 300 for Олена Винна's debt of SECOND, marked «Картка»: recorded once; Олена Винна owes 1700.00

# Part 3. Оксана closes MAIN's drawer, counting 1 300, and writes why; then her «Змінити спосіб оплати»

**MAIN's close, its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' FROM cash_close WHERE store_id = 'dfc5409a-4074-48c3-af42-85e6cd37738b' AND NOT is_opening;
SQL
```

```
407e015d-61cc-4c17-8c18-f9ccdd444ff0 1300.00 of 1000.00 (300.00)
```

MAIN's close: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

After the reason: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн Причина: «Внесок прийняли готівкою, а позначили картку» · Оксана Причину записано. Власник отримає повідомлення. Готово`

Her «Змінити спосіб оплати» after the close: `Продаж Замовлення Каса Ще ← Каса Змінити спосіб оплати Магазин на Ринку · Оксана Після останнього закриття ви ще нічого не провели.`

- held: MAIN's close: «Мало бути 1 000,00 грн», «Надлишок 300,00 грн»; the reason written (`1300.00 of 1000.00 (300.00)`)

- held: after the close, Оксана's «Змінити спосіб оплати»: «Після останнього закриття ви ще нічого не провели.» — the fix is not hers to make

# Part 4. SECOND still blocked: the owner, «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», card to cash

**The correction: what it corrects, from and to, at whose drawer, the close it explains** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE WHEN c.credit_entry_id IS NOT NULL THEN 'PAYMENT' ELSE 'OTHER' END || ' ' || coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || s.code || ' ' || coalesce(c.explains_close_id::text, 'explains nothing') FROM payment_correction c JOIN store s ON s.id = c.store_id;
SQL
```

```
PAYMENT CARD CASH 300.00 MAIN 407e015d-61cc-4c17-8c18-f9ccdd444ff0
```

The day's operations: `Внесок · 01:58 · Оксана
300,00 грн
Марсель чорний чорний × 1 · закриття 12.12
Картка`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Власниця Внесок · 01:58 · Марсель чорний чорний × 1 · Оксана 300,00 грн Зараз: Картка Пояснить різницю закриття 12.12 Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Каса Магазин на Ринку · Власниця Змінити магазин Сьогодні закрито о 01:58 · Оксана Спосіб оплати змінено: Картка → Готівка. Пояснює різницю закриття 12.12. Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закриття й різниці`

- held: SECOND still blocked, the owner's fix: the card says «Пояснить різницю закриття …»; recorded once, at MAIN's drawer, explaining MAIN's close (`PAYMENT CARD CASH 300.00 MAIN 407e015d-61cc-4c17-8c18-f9ccdd444ff0`)

# Part 5. MAIN's close read again: through the API, then «Закриття» on the owner's page

Through the API: {"business_day": "2026-12-12", "expected": "1000.00", "counted": "1300.00", "difference": "300.00", "reason": "Внесок прийняли готівкою, а позначили картку", "explained": "300.00", "unexplained": "0.00", "card": {"came_in": "300.00", "went_out": "0.00", "corrected": "0.00", "net": "300.00"}, "explanations": [{"kind": "CORRECTION", "by": "Власниця"}]}

On the owner's page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Каса Закриття Магазин на Ринку · Власниця Змінити магазин 12.12 · Оксана Надлишок 300,00 грн 01:58 · порахували 1 300,00 · мало бути 1 000,00 · пояснено +300,00 11.12 · Оксана Перший підрахунок 01:58 · порахували 1 000,00`

- held: MAIN's close: its difference 300 explained by the owner's correction, nothing unexplained, her reason kept; «Закриття» says «Надлишок 300,00 грн» and «пояснено +300,00»

# Part 6. Today's «Звіт про продажі»: through the API, then on the owner's page; SECOND trades again

Through the API, by store: {"Магазин на Ринку": {"sales": 0, "debt_payments": "300.00", "corrected_into_till": "0.00", "money": "300.00"}, "Магазин у ТЦ": {"sales": 1, "debt_payments": "600.00", "corrected_into_till": "0.00", "money": "600.00"}}

On the owner's page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Сьогодні · 13.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» заблоковано Усі разом ПРОДАЖІ Продажі 0,00 0 · 0 шт. 2 600,00 1 · 1 шт. 2 600,00 1 · 1 шт. Повернення 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. З урахуванням повернень 0,00 2 600,00 2 600,00 ГРОШІ Оплачено одразу повністю 0,00 0,00 0,00 Внески за борг 300,00 600,00 900,00 Віддано при поверненнях 0,00 0,00 0,00 Разом 300,00 600,00 900,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 300,00 600,00 900,00 Картка 0,00 0,00 0,00 Переказ 0,00 0,00 0,00 Виправлення способу оплати: картка −300,00 грн, готівка +300,00 грн («Магазин на Ринку») Моделі Продажі й повернення Як рахуємо`

The owner lets SECOND trade again: 200 {"id":"aaf05cfc-31c4-4e8e-a097-637bb9f7c9bb","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T23:58:34.943539Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T23:58:34.929548Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

- held: today's report: at «Магазин на Ринку» the 300 in «Готівка», «Картка» 0,00; «Магазин у ТЦ» only the 600 paid at its sale; SECOND trades again

The pages' console errors: {'zoriana': [], 'oksana': [], 'owner': []}

**Removed** — ran (exit 0, 1.3 s)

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
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
