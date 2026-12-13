# Rehearsal: a blocked store's buyer paying at another store, and cash put in kept there

One server at main, `1a8a2bb`; started 2026-12-13 01:14:27 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Олена's debt at SECOND; SECOND's first count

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
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.3 s)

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
2026-12-12 23:14:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=0e2854c7-9d5f-4691-88f1-ade708ab02c3 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-bc48eaa5eb6f Creating 
 Container birka-kept-check-api-run-bc48eaa5eb6f Created 
2026-12-12 23:14:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=1e1db9bc-a13c-4e87-bd1b-d61fa3190693 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-6d13a3ff4073 Creating 
 Container birka-kept-check-api-run-6d13a3ff4073 Created 
2026-12-12 23:14:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=0b6c602c-e9c8-47d7-ac43-b62f86bc23bf role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-6c1ce2f6fad2 Creating 
 Container birka-kept-check-api-run-6c1ce2f6fad2 Created 
2026-12-12 23:14:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=1c6d6e76-bdf6-4308-bc44-8e9696fc3df0 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-f24eb142a75a Creating 
 Container birka-kept-check-api-run-f24eb142a75a Created 
2026-12-12 23:14:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=cb5b891c-882e-4c17-80ad-0674464127af role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-0b1022b00346 Creating 
 Container birka-kept-check-api-run-0b1022b00346 Created 
2026-12-12 23:14:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=e8b6b16c-f8ba-47a0-9468-29492bb39ab6 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-9fb58433b7f7 Creating 
 Container birka-kept-check-api-run-9fb58433b7f7 Created 
2026-12-12 23:14:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=5a7c556d-3e45-4d94-ac98-ef4b609f89a0 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-111801a3e9b0 Creating 
 Container birka-kept-check-api-run-111801a3e9b0 Created 
2026-12-12 23:14:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=a388982c-fd52-4d67-9df7-a4d88e29adea role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
bb09cf27-3898-43d6-80ff-835f47bf455d
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-115bfa1af300 Creating 
 Container birka-kept-check-api-run-115bfa1af300 Created 
2026-12-12 23:14:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=a0dd3282-e40d-4fbc-a458-0b29e0235f0f role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 into «Власний склад другого магазину» and sells one on credit to Олена Винна, 2 600, 600 paid now.

- held: Олена Винна owes SECOND 2000.00

**SECOND's movements** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(direction || ' ' || amount::text, ','), '') FROM cash_movement WHERE store_id = '4d4f1ab0-1241-472d-9733-7fe1be6bf836';
SQL
```

```
0
```

- held: 01:14 SECOND's first count: 500, by Зоряна, on her page; no movement

# Part 2. With no network: Ліна's 500 «Розмін»; the owner blocks SECOND

**What the server holds with it kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(direction || ' ' || amount::text, ','), '') FROM cash_movement WHERE store_id = '4d4f1ab0-1241-472d-9733-7fe1be6bf836';
SQL
```

```
0
```

- held: 01:14:57 kept: «Внесення ще не підтверджено» on Ліна's page; the server holds no movement: ['cash-pending']

Ліна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин у ТЦ · Ліна Сьогодні закрито о 01:14 · Зоряна Сервер не відповідає. Касу зараз не закрити: сервер не відповідає. Перерахуйте гроші й запишіть суму для себе. Якщо сервер відповість сьогодні — спершу внесіть усе з паперу, потім закрийте касу; якщо ні — закриєте наступного вечора. Спробувати ще раз Внести в касу Ще не підтверджено Внесення ще не підтверджено Внесення 500,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 01:14. Т`

The block's answer: 200 {"id":"4d4f1ab0-1241-472d-9733-7fe1be6bf836","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T23:14:57.177177Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T23:14:57.168129Z"}]}

SECOND, as the server has it: BLOCKED

- held: the owner blocks SECOND, with a reason

# Part 3. Ліна's page back on the network, then opened again

Ліна's page left open, back on the network: ['POST /api/v1/cash/movements 403']; it says ['- heading "Каса" [level=1]', '- alert:', '- heading "Внести в касу" [level=2]', '- heading "Внесення ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."']; keeps ['cash-pending']

**What the server holds after Ліна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(direction || ' ' || amount::text, ','), '') FROM cash_movement WHERE store_id = '4d4f1ab0-1241-472d-9733-7fe1be6bf836';
SQL
```

```
0
```

- held: Ліна's «Розмін» sent once and refused (403): nothing recorded; sent ['POST /api/v1/cash/movements 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Каса" [level=1]', '- alert:', '- heading "Внести в касу" [level=2]', '- heading "Внесення ще не підтверджено" [level=3]']

Ліна's app opened again: `Магазин у ТЦ · Ліна Магазин заблоковано власником з 13.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Ліна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the «Розмін»

# Part 4. While SECOND is blocked, Олена Винна pays 300 at MAIN's till, to Оксана

Оксана's till on the way: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Ім’я або телефон За цим номером у цьому магазині боргів немає. Внесок приймає магазин, де продали. Очистити Борг магазину, що зараз не працює? Шукати за цим номером ⟶ Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Ім’я або телефон МАГАЗИНИ, ЩО НЕ ПРАЦЮЮТЬ ← У цьому магазині ОВ Олена Винна 0671110007 · Марсель чорний чорний × 1 Магазин «Магазин у ТЦ» 2 000,00 грн`

It sent ['POST /api/v1/credits/d451059f-7f4c-4163-824b-ca8ae8750ad5/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 300,00 грн Внесок 300,00 грн прийнято готівкою. Залишок боргу 1 700,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 700,00 грн Відкрити борг До боргів`

**The payments taken by another store: the debt's store, the sum, the store that took it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.code || ' ' || e.amount::text || ' ' || t.code FROM credit_entry e
JOIN customer_credit c ON c.id = e.credit_id JOIN store s ON s.id = c.store_id
JOIN store t ON t.id = e.taken_at_store_id WHERE e.kind = 'PAYMENT';
SQL
```

```
SECOND 300.00 MAIN
```

- held: at MAIN's till Оксана finds Олена Винна's debt of SECOND by her whole phone, under «Магазини, що не працюють», and takes 300 in cash: recorded once (['POST /api/v1/credits/d451059f-7f4c-4163-824b-ca8ae8750ad5/payments 201']), taken by MAIN, the debt still SECOND's: `SECOND 300.00 MAIN`; Олена Винна owes 1700.00

# Part 5. The owner lets SECOND trade again; Ліна's app opened in SECOND

The answer: 200 {"id":"4d4f1ab0-1241-472d-9733-7fe1be6bf836","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T23:15:10.714036Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T23:15:10.712577Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

**SECOND's movements after Ліна's app** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(direction || ' ' || amount::text, ','), '') FROM cash_movement WHERE store_id = '4d4f1ab0-1241-472d-9733-7fe1be6bf836';
SQL
```

```
1 IN 500.00
```

Ліна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/cash/movements 201']; it says `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин у ТЦ · Ліна Сьогодні закрито о 01:14 · Зоряна Внесення записано один раз: 500,00 грн. Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закриття й різниці`

SECOND's movements: 1 IN 500.00

- held: SECOND trades again; opened there, Ліна's app sends the «Розмін» once by itself: 1 IN 500.00; her phone keeps nothing; Олена Винна still owes 1700.00

The pages' console errors: {'zoriana': [], 'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'oksana': []}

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
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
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
