> **First run, kept as it ran (2026-12-13 01:12).** Four checks failed on the script, not the app: psql drops the trailing space of «0 », so «no movement» read «0» where the check looked for «0 » (three checks); the till's heading «Магазини, що не працюють» reads in capitals in the page's words (`t-label`). The facts each one names held, as the queries and words below show. The second run, with the checks fixed, is [rehearsal.md](rehearsal.md).

# Rehearsal: a blocked store's buyer paying at another store, and cash put in kept there

One server at main, `1a8a2bb`; started 2026-12-13 01:12:51 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 7.2 s)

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

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.5 s)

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
2026-12-12 23:13:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=7bb3873d-c6d8-44eb-ab04-b86a46729a55 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-dbf9960f8473 Creating 
 Container birka-kept-check-api-run-dbf9960f8473 Created 
2026-12-12 23:13:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=a4c5bee0-6ea8-4133-a141-1e1863ca2612 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-00997283c4b4 Creating 
 Container birka-kept-check-api-run-00997283c4b4 Created 
2026-12-12 23:13:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=762233c4-e46b-495b-b6ff-0e7b317daa8d role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-5eb677da4469 Creating 
 Container birka-kept-check-api-run-5eb677da4469 Created 
2026-12-12 23:13:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=66bfe9e6-f504-462e-a08f-c7af5954f86e role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-5aa0f166bdec Creating 
 Container birka-kept-check-api-run-5aa0f166bdec Created 
2026-12-12 23:13:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=245c7ed8-6581-45ba-b109-2e358d6368a9 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-6f183b8b34fa Creating 
 Container birka-kept-check-api-run-6f183b8b34fa Created 
2026-12-12 23:13:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=f9ab7be9-6e0e-4480-97c6-89848a5f2985 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-5c87dd6f4d13 Creating 
 Container birka-kept-check-api-run-5c87dd6f4d13 Created 
2026-12-12 23:13:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=ad402ba1-044a-4c63-930d-f6ec1419ed10 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-f385991ff8ab Creating 
 Container birka-kept-check-api-run-f385991ff8ab Created 
2026-12-12 23:13:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=0ce99186-5f3a-411f-ac3a-c76d6d81187d role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
c0cca137-4928-46ea-a6a1-66c0776d974a
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-4dbe7abe8eda Creating 
 Container birka-kept-check-api-run-4dbe7abe8eda Created 
2026-12-12 23:13:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=2fcaf51c-096c-4ac6-bd01-63755ab40ca5 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 into «Власний склад другого магазину» and sells one on credit to Олена Винна, 2 600, 600 paid now.

- held: Олена Винна owes SECOND 2000.00

**SECOND's movements** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(direction || ' ' || amount::text, ','), '') FROM cash_movement WHERE store_id = '6faab9ac-6e46-4756-a103-c8ffead8fa7d';
SQL
```

```
0
```

- DID NOT HOLD: 01:13 SECOND's first count: 500, by Зоряна, on her page; no movement

> **Finding:** 01:13 SECOND's first count: 500, by Зоряна, on her page; no movement


# Part 2. With no network: Ліна's 500 «Розмін»; the owner blocks SECOND

**What the server holds with it kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(direction || ' ' || amount::text, ','), '') FROM cash_movement WHERE store_id = '6faab9ac-6e46-4756-a103-c8ffead8fa7d';
SQL
```

```
0
```

- DID NOT HOLD: 01:13:27 kept: «Внесення ще не підтверджено» on Ліна's page; the server holds no movement: ['cash-pending']

> **Finding:** 01:13:27 kept: «Внесення ще не підтверджено» on Ліна's page; the server holds no movement: ['cash-pending']


Ліна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин у ТЦ · Ліна Сьогодні закрито о 01:13 · Зоряна Сервер не відповідає. Касу зараз не закрити: сервер не відповідає. Перерахуйте гроші й запишіть суму для себе. Якщо сервер відповість сьогодні — спершу внесіть усе з паперу, потім закрийте касу; якщо ні — закриєте наступного вечора. Спробувати ще раз Внести в касу Ще не підтверджено Внесення ще не підтверджено Внесення 500,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 01:13. Т`

The block's answer: 200 {"id":"6faab9ac-6e46-4756-a103-c8ffead8fa7d","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T23:13:27.725569Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T23:13:27.722871Z"}]}

SECOND, as the server has it: BLOCKED

- held: the owner blocks SECOND, with a reason

# Part 3. Ліна's page back on the network, then opened again

Ліна's page left open, back on the network: ['POST /api/v1/cash/movements 403']; it says ['- heading "Каса" [level=1]', '- alert:', '- heading "Внести в касу" [level=2]', '- heading "Внесення ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."']; keeps ['cash-pending']

**What the server holds after Ліна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(direction || ' ' || amount::text, ','), '') FROM cash_movement WHERE store_id = '6faab9ac-6e46-4756-a103-c8ffead8fa7d';
SQL
```

```
0
```

- DID NOT HOLD: Ліна's «Розмін» sent once and refused (403): nothing recorded; sent ['POST /api/v1/cash/movements 403']

> **Finding:** Ліна's «Розмін» sent once and refused (403): nothing recorded; sent ['POST /api/v1/cash/movements 403']


- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Каса" [level=1]', '- alert:', '- heading "Внести в касу" [level=2]', '- heading "Внесення ще не підтверджено" [level=3]']

Ліна's app opened again: `Магазин у ТЦ · Ліна Магазин заблоковано власником з 13.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Ліна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the «Розмін»

# Part 4. While SECOND is blocked, Олена Винна pays 300 at MAIN's till, to Оксана

Оксана's till on the way: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Ім’я або телефон За цим номером у цьому магазині боргів немає. Внесок приймає магазин, де продали. Очистити Борг магазину, що зараз не працює? Шукати за цим номером ⟶ Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Ім’я або телефон МАГАЗИНИ, ЩО НЕ ПРАЦЮЮТЬ ← У цьому магазині ОВ Олена Винна 0671110007 · Марсель чорний чорний × 1 Магазин «Магазин у ТЦ» 2 000,00 грн`

It sent ['POST /api/v1/credits/f9f87ca8-96a1-4124-a3b1-5ae8a89cfb99/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 300,00 грн Внесок 300,00 грн прийнято готівкою. Залишок боргу 1 700,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 700,00 грн Відкрити борг До боргів`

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

- DID NOT HOLD: at MAIN's till Оксана finds Олена Винна's debt of SECOND by her whole phone, under «Магазини, що не працюють», and takes 300 in cash: recorded once (['POST /api/v1/credits/f9f87ca8-96a1-4124-a3b1-5ae8a89cfb99/payments 201']), taken by MAIN, the debt still SECOND's: `SECOND 300.00 MAIN`; Олена Винна owes 1700.00

> **Finding:** at MAIN's till Оксана finds Олена Винна's debt of SECOND by her whole phone, under «Магазини, що не працюють», and takes 300 in cash: recorded once (['POST /api/v1/credits/f9f87ca8-96a1-4124-a3b1-5ae8a89cfb99/payments 201']), taken by MAIN, the debt still SECOND's: `SECOND 300.00 MAIN`; Олена Винна owes 1700.00


# Part 5. The owner lets SECOND trade again; Ліна's app opened in SECOND

The answer: 200 {"id":"6faab9ac-6e46-4756-a103-c8ffead8fa7d","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T23:13:41.210114Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T23:13:41.208505Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

**SECOND's movements after Ліна's app** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(direction || ' ' || amount::text, ','), '') FROM cash_movement WHERE store_id = '6faab9ac-6e46-4756-a103-c8ffead8fa7d';
SQL
```

```
1 IN 500.00
```

Ліна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/cash/movements 201']; it says `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин у ТЦ · Ліна Сьогодні закрито о 01:13 · Зоряна Внесення записано один раз: 500,00 грн. Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закриття й різниці ВИДАНО Й ВНЕСЕНО ПІСЛЯ ЗАКРИТТЯ 01:13 Внесено · розмін Ліна +500,00 грн`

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- 01:13 SECOND's first count: 500, by Зоряна, on her page; no movement
- 01:13:27 kept: «Внесення ще не підтверджено» on Ліна's page; the server holds no movement: ['cash-pending']
- Ліна's «Розмін» sent once and refused (403): nothing recorded; sent ['POST /api/v1/cash/movements 403']
- at MAIN's till Оксана finds Олена Винна's debt of SECOND by her whole phone, under «Магазини, що не працюють», and takes 300 in cash: recorded once (['POST /api/v1/credits/f9f87ca8-96a1-4124-a3b1-5ae8a89cfb99/payments 201']), taken by MAIN, the debt still SECOND's: `SECOND 300.00 MAIN`; Олена Винна owes 1700.00
