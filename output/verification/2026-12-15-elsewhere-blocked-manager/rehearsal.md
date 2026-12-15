# Rehearsal: a payment taken in cash at another store but marked «Переказ», found at its close; the blocked store's own manager sets out to fix it

One server at main, `25a1291`; started 2026-12-15 22:23:56 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `25a1291`; Олена's debt at SECOND; each store's first count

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

**Install step 3, the images, at `25a1291`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `25a1291`** — held (exit 0, 10.3 s)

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
25a1291
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `25a1291`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.5 s)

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
2026-12-15 20:24:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=4b6de2d1-3c4c-439d-8d8e-43c532606db9 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-bbc06a5bdf10 Creating 
 Container birka-kept-check-api-run-bbc06a5bdf10 Created 
2026-12-15 20:24:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=a3242989-ed8c-4321-b564-08f52cb35399 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-32ee6071a244 Creating 
 Container birka-kept-check-api-run-32ee6071a244 Created 
2026-12-15 20:24:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=70520758-0067-4741-863a-0781bcbc7aa5 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-8f86d4df0b99 Creating 
 Container birka-kept-check-api-run-8f86d4df0b99 Created 
2026-12-15 20:24:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=2536431f-3424-482a-b37f-4ca1d41a88ce role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-a5378d63a30b Creating 
 Container birka-kept-check-api-run-a5378d63a30b Created 
2026-12-15 20:24:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=074e60b9-9a21-4d0d-8ef9-59daaa12279d role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-dec97d3f850b Creating 
 Container birka-kept-check-api-run-dec97d3f850b Created 
2026-12-15 20:24:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=ab139fd2-417f-492d-8b27-878a9d93fc92 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-8c19dff430c8 Creating 
 Container birka-kept-check-api-run-8c19dff430c8 Created 
2026-12-15 20:24:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=fd627f89-b4ee-40b7-9d89-cb3a954e98fa role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-9ff76ea1fac5 Creating 
 Container birka-kept-check-api-run-9ff76ea1fac5 Created 
2026-12-15 20:24:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=8a337853-b2d1-42f0-88a6-06617dcae6e1 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
64752c49-2c96-4da6-a760-b69ac50dc692
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-fa34218882fb Creating 
 Container birka-kept-check-api-run-fa34218882fb Created 
2026-12-15 20:24:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=ef9f2f7b-96af-4531-8639-baf60ddd36cb role=MANAGER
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
1 2026-12-14 true 500.00
1 2026-12-14 true 1000.00
```

The closes now: `SET
UPDATE 2
1 2026-12-14 true 500.00
1 2026-12-14 true 1000.00`

- held: Олена Винна owes SECOND 2000.00; 22:24 the first counts: SECOND 500, MAIN 1 000, a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 in cash at MAIN's till; Оксана taps «Переказ»

The block's answer: 200 {"id":"ecaaf5b6-cd42-4428-9add-245092c23ac0","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-15T20:24:27.361110Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-15T20:24:27.358343Z"}]}

It sent ['POST /api/v1/credits/e061cd8b-f5d6-4ca1-9e76-7657ea0b8b95/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Переказ Перевірте, що переказ надійшов 300,00 грн Внесок 300,00 грн прийнято переказом. Залишок боргу 1 700,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 700,00 грн Відкрити борг До боргів`

- held: SECOND blocked; at MAIN's till Оксана takes 300 for Олена Винна's debt of SECOND, marked «Переказ»: recorded once; Олена Винна owes 1700.00

**The 300's own id, as the drawer's list would carry it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text FROM credit_entry WHERE credit_id = 'e061cd8b-f5d6-4ca1-9e76-7657ea0b8b95' AND kind = 'PAYMENT' AND amount = 300;
SQL
```

```
3ca31fee-cb53-4378-b620-95f78e821b01
```

# Part 3. Оксана closes MAIN's drawer, counting 1 300, and writes why

**MAIN's close, its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' FROM cash_close WHERE store_id = '1c358523-e0f2-45ec-8d52-a5cdab3140a8' AND NOT is_opening;
SQL
```

```
50f0cee8-1ec6-485b-80dc-75ceb5d674f0 1300.00 of 1000.00 (300.00)
```

MAIN's close: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 15.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 300,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

After the reason: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 15.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 300,00 грн Причина: «Внесок прийняли готівкою, а позначили переказ» · Оксана Причину записано. Власник отримає повідомлення. Готово`

- held: MAIN's close: «Надлишок 300,00 грн», «Переказ 300,00 грн» beside the drawer; the reason written (`1300.00 of 1000.00 (300.00)`)

# Part 4. SECOND still blocked: Ліна, a manager of SECOND alone, opens her app; the change to cash sent as her phone would send it

Her app: `Магазин у ТЦ · Ліна Магазин заблоковано власником з 15.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

**Every correction made** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*)::text FROM payment_correction;
SQL
```

```
0
```

The change to cash, as Ліна: 403 {"code": "FORBIDDEN_STORE", "message": "You do not have access to this store", "details": {"store_id": "1c358523-e0f2-45ec-8d52-a5cdab3140a8"}}

Corrections made: `0`

- held: her app says «Магазин заблоковано власником…», no sections

- held: the change to cash, sent as Ліна: refused, 403 «FORBIDDEN_STORE», nothing recorded

# Part 5. The owner lets SECOND trade again. Ліна's «Гроші», «Каса · Магазин у ТЦ», «Змінити спосіб оплати»; the change sent again; MAIN's close, the payment, the debt

The owner lets SECOND trade again: 200 {"id":"ecaaf5b6-cd42-4428-9add-245092c23ac0","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-15T20:24:41.481944Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-15T20:24:41.479749Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

«Гроші» offers her: ['Звіт про продажі', 'Закриття · Магазин у ТЦ', 'Каса · Магазин у ТЦ']

«Змінити спосіб оплати» at «Магазин у ТЦ»: `Сьогодні Продаж Замовлення Гроші Ще ← Каса Змінити спосіб оплати Магазин у ТЦ · Ліна Сьогодні Вчора Інший день Продаж · 22:24 · Ліна 600,00 грн Марсель чорний чорний × 1 · закриття 14.12 Готівка`

- held: SECOND trades again; «Гроші» offers her SECOND's drawer alone, and its «Змінити спосіб оплати» does not hold the 300

**Every correction made** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*)::text FROM payment_correction;
SQL
```

```
0
```

**The 300's way of paying now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce((SELECT to_method FROM payment_correction WHERE credit_entry_id = '3ca31fee-cb53-4378-b620-95f78e821b01' ORDER BY seq DESC LIMIT 1), (SELECT payment_method FROM credit_entry WHERE id = '3ca31fee-cb53-4378-b620-95f78e821b01'))::text;
SQL
```

```
TRANSFER
```

The change to cash, as Ліна again: 403 {"code": "FORBIDDEN_STORE", "message": "You do not have access to this store", "details": {"store_id": "1c358523-e0f2-45ec-8d52-a5cdab3140a8"}}

Corrections made: `0`

MAIN's close through the API: {"difference": "300.00", "explained": "0.00", "unexplained": "300.00", "transfer": {"came_in": "300.00", "went_out": "0.00", "corrected": "0.00", "net": "300.00"}}

The 300's way: `TRANSFER`; Олена Винна owes 1700.00

- held: sent as Ліна again, SECOND trading: refused, 403 «FORBIDDEN_STORE»; nothing recorded; MAIN's close keeps its 300 unexplained, the payment «Переказ», Олена Винна owes 1 700

The pages' console errors: {'zoriana': [], 'oksana': [], 'lina': []}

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
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
