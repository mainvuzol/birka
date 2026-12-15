# Rehearsal: a payment taken in cash at another store but marked «Переказ», found at its close; the blocked store's own manager sets out to fix it

One server at main, `25a1291`; started 2026-12-15 22:22:37 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 4 and 8's directory, at `25a1291`** — held (exit 0, 10.4 s)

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
2026-12-15 20:22:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=eb3c876b-139d-4476-8b38-70520ca3f518 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-3385abd04950 Creating 
 Container birka-kept-check-api-run-3385abd04950 Created 
2026-12-15 20:22:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=7207d20e-4635-4655-83a8-0351f9490d94 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-32f5aa5c0755 Creating 
 Container birka-kept-check-api-run-32f5aa5c0755 Created 
2026-12-15 20:22:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=b08e87d3-6cb0-4eb5-b2a6-7f557b20ca9f role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-bc597e9c2315 Creating 
 Container birka-kept-check-api-run-bc597e9c2315 Created 
2026-12-15 20:22:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=f39a4fdb-e463-482d-9aaa-a50c67280cc0 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-1d15ae72d525 Creating 
 Container birka-kept-check-api-run-1d15ae72d525 Created 
2026-12-15 20:22:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=ce2964ff-6753-464b-8143-ad6f89bfcb7e role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e21d857131d2 Creating 
 Container birka-kept-check-api-run-e21d857131d2 Created 
2026-12-15 20:22:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=67fca19a-6837-4e19-9673-5c9bc06b35c1 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-99638755c798 Creating 
 Container birka-kept-check-api-run-99638755c798 Created 
2026-12-15 20:22:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=6f475f71-5262-4b57-9114-1a606ee12af2 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-43f948d0a46f Creating 
 Container birka-kept-check-api-run-43f948d0a46f Created 
2026-12-15 20:22:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=094ec7b0-84e1-425a-801e-859c6e342917 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
e6dd758d-e615-4489-9b25-8a3e33364ddd
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-a6013a549c6f Creating 
 Container birka-kept-check-api-run-a6013a549c6f Created 
2026-12-15 20:23:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=65150ef6-a663-45dc-844b-454a397a6757 role=MANAGER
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

- held: Олена Винна owes SECOND 2000.00; 22:23 the first counts: SECOND 500, MAIN 1 000, a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 in cash at MAIN's till; Оксана taps «Переказ»

The block's answer: 200 {"id":"ddf4bd35-7aa8-43ff-82ef-eb4dff8c52e7","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-15T20:23:07.470818Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-15T20:23:07.468142Z"}]}

It sent ['POST /api/v1/credits/73980051-58ae-44fd-b8ea-38f2d9d65fd4/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Переказ Перевірте, що переказ надійшов 300,00 грн Внесок 300,00 грн прийнято переказом. Залишок боргу 1 700,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 700,00 грн Відкрити борг До боргів`

- held: SECOND blocked; at MAIN's till Оксана takes 300 for Олена Винна's debt of SECOND, marked «Переказ»: recorded once; Олена Винна owes 1700.00

**The 300's own id, as the drawer's list would carry it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text FROM credit_entry WHERE credit_id = '73980051-58ae-44fd-b8ea-38f2d9d65fd4' AND kind = 'PAYMENT' AND amount = 300;
SQL
```

```
3d9ab484-4802-46db-a05c-3f112054da4d
```

# Part 3. Оксана closes MAIN's drawer, counting 1 300, and writes why

**MAIN's close, its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' FROM cash_close WHERE store_id = '40e17500-637c-4ff5-beeb-9a82fbaa5f8e' AND NOT is_opening;
SQL
```

```
325c03bd-88ce-4bb2-b8b1-0258601b8d3f 1300.00 of 1000.00 (300.00)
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

The change to cash, as Ліна: 403 {"code": "FORBIDDEN_STORE", "message": "You do not have access to this store", "details": {"store_id": "40e17500-637c-4ff5-beeb-9a82fbaa5f8e"}}

Corrections made: `0`

- held: her app says «Магазин заблоковано власником…», no sections

- DID NOT HOLD: the change to cash, sent as Ліна: refused, 403 «PERMISSION_DENIED», nothing recorded

> **Finding:** the change to cash, sent as Ліна: refused, 403 «PERMISSION_DENIED», nothing recorded


# Part 5. The owner lets SECOND trade again. Ліна's «Гроші», «Каса · Магазин у ТЦ», «Змінити спосіб оплати»; the change sent again; MAIN's close, the payment, the debt

The owner lets SECOND trade again: 200 {"id":"ddf4bd35-7aa8-43ff-82ef-eb4dff8c52e7","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-15T20:23:21.529162Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-15T20:23:21.526293Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

«Гроші» offers her: ['Звіт про продажі', 'Закриття · Магазин у ТЦ', 'Каса · Магазин у ТЦ']

«Змінити спосіб оплати» at «Магазин у ТЦ»: `Сьогодні Продаж Замовлення Гроші Ще ← Каса Змінити спосіб оплати Магазин у ТЦ · Ліна Сьогодні Вчора Інший день Продаж · 22:23 · Ліна 600,00 грн Марсель чорний чорний × 1 · закриття 14.12 Готівка`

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
SELECT coalesce((SELECT to_method FROM payment_correction WHERE credit_entry_id = '3d9ab484-4802-46db-a05c-3f112054da4d' ORDER BY seq DESC LIMIT 1), (SELECT payment_method FROM credit_entry WHERE id = '3d9ab484-4802-46db-a05c-3f112054da4d'))::text;
SQL
```

```
TRANSFER
```

The change to cash, as Ліна again: 403 {"code": "FORBIDDEN_STORE", "message": "You do not have access to this store", "details": {"store_id": "40e17500-637c-4ff5-beeb-9a82fbaa5f8e"}}

Corrections made: `0`

MAIN's close through the API: {"difference": "300.00", "explained": "0.00", "unexplained": "300.00", "transfer": {"came_in": "300.00", "went_out": "0.00", "corrected": "0.00", "net": "300.00"}}

The 300's way: `TRANSFER`; Олена Винна owes 1700.00

- held: sent as Ліна again, SECOND trading: refused, 403; nothing recorded; MAIN's close keeps its 300 unexplained, the payment «Переказ», Олена Винна owes 1 700

The pages' console errors: {'zoriana': [], 'oksana': [], 'lina': []}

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
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the change to cash, sent as Ліна: refused, 403 «PERMISSION_DENIED», nothing recorded
