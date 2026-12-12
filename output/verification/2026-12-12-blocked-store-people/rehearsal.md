# Rehearsal: a blocked store's own people on their phones, and a payment cancelled on a phone

One server at main, `1f6ef6f`; started 2026-12-12 13:29:20 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1f6ef6f`; SECOND's goods; its borrowed sold and marked sold; Ліна pays 1 000 at SECOND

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

**Install step 3, the images, at `1f6ef6f`** — held (exit 0, 2.6 s)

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

**Install step 4 and 8's directory, at `1f6ef6f`** — held (exit 0, 10.3 s)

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
1f6ef6f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1f6ef6f`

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
2026-12-12 11:29:37 [info     ] people.granted                 [app.modules.identity.people] membership_id=d2b5eeb6-8945-48b3-bea5-37a6b6e36b91 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-247ff1f39dfa Creating 
 Container birka-kept-check-api-run-247ff1f39dfa Created 
2026-12-12 11:29:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=7cc4dedb-79a7-4287-a1ce-4d193fe9fa75 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-36ae8f8037b2 Creating 
 Container birka-kept-check-api-run-36ae8f8037b2 Created 
2026-12-12 11:29:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=ac138552-0260-442d-9fbc-9bfe730fa4cf role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-5a9d6dcec4ea Creating 
 Container birka-kept-check-api-run-5a9d6dcec4ea Created 
2026-12-12 11:29:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=0b22f94a-fc71-4bee-9807-40771828c11a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-fecb7c05063a Creating 
 Container birka-kept-check-api-run-fecb7c05063a Created 
2026-12-12 11:29:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=e9b243f7-95ae-4d00-bdb6-4ee8b6171d77 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-f98e12e78db5 Creating 
 Container birka-kept-check-api-run-f98e12e78db5 Created 
2026-12-12 11:29:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=adb58d9a-61a6-4bd2-8d67-947dd056b811 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-7a1bb03ac072 Creating 
 Container birka-kept-check-api-run-7a1bb03ac072 Created 
2026-12-12 11:29:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=c8c6b38e-6ae3-40b2-afa1-dac67ee4946f role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-fc56c53dbe7c Creating 
 Container birka-kept-check-api-run-fc56c53dbe7c Created 
2026-12-12 11:29:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=e795d397-4455-440e-b702-ab1accbc2b6a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-0002ccd7600e Creating 
 Container birka-kept-check-api-run-0002ccd7600e Created 
2026-12-12 11:29:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=81cebf11-adea-499b-bafe-e7936d624629 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
9923ee74-b7ce-4674-a2c4-5c23b87c1bc1
```

Ліна marks the two borrowed sold: 201 {"id":"42231c37-a5f6-4ceb-9d80-245a98442686","store_id":"2843ef7c-8a9b-44ed-91b8-740faa185d32","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"78cca6d8-0feb-4a36-bfb1-2ed615be10e3","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"0.00","set_off":"0.00","written_off":"0.00","owed":"4000.00","by":"Ліна",

Ліна pays 1 000 at SECOND: 201 {"id":"42231c37-a5f6-4ceb-9d80-245a98442686","store_id":"2843ef7c-8a9b-44ed-91b8-740faa185d32","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"78cca6d8-0feb-4a36-bfb1-2ed615be10e3","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"1000.00","set_off":"0.00","written_off":"0.00","owed":"3000.00","by":"Лін

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
2
```

- held: Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, and two Марсель 50 of the shop's own into SECOND's own warehouse; Тетяна sells both 52; Ліна marks them sold: an invoice of 4 000; she pays 1 000 of it at SECOND: 3 000 owed

# Case B. Тетяна sells a Марсель 50 with no network; the owner blocks SECOND

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
2
```

- held: 13:29:48 kept: «Продаж ще не підтверджено» on Тетяна's page, ['sale-pending']; the server holds the two sales of before

The block's answer: 200 {"id":"2843ef7c-8a9b-44ed-91b8-740faa185d32","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T11:29:48.747477Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T11:29:48.744011Z"}]}

SECOND, as the server has it: BLOCKED

Тетяна's page left open, back on the network: ['POST /api/v1/sales 403']; it says ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:', '- alert:']; keeps ['sale-pending']

Тетяна's page: `Продаж Замовлення Каса Ще Продаж Магазин у ТЦ · Тетяна Ще не підтверджено Продаж ще не підтверджено Продаж на 2 600,00 грн · Готівка — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 13:29. Запишіть цю операцію на папері з позначкою «у телефоні — Тетяна» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевірити результат продажу Магазин заблоковано власником: операції в ньому зупинено. Продати Повернути Внесок Сервер знову відповідає: продажі з паперу можна вносити. Внесіть їх до закриття каси. Вношу продаж з паперу Пізніше Магазин заблоковано власником: операції в ньому зупинено. Спробувати ще раз Склад «Спільний склад» ще чекає початкових залишків: його товар продавайте на папері. Знайти модель Вношу продаж з паперу Магазин заблоковано власником: операції в ньому `

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
2
```

- held: SECOND blocked; her sale sent once and refused, nothing recorded; her phone keeps it: sent ['POST /api/v1/sales 403'], it says ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."']

Тетяна's app opened again: `Магазин у ТЦ · Тетяна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

Ліна's app opened again: `Магазин у ТЦ · Ліна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: opened again while SECOND is blocked, each says «Магазин заблоковано власником…»; Тетяна's phone still keeps the sale

# Case X. Лариса cancels Ліна's 1 000 on her phone, through MAIN, SECOND blocked

Its card: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Сусідня крамниця Магазин на Ринку · Лариса Записано 12.12, 13:29 · Ліна За продане позичене: Марсель чорний чорний, 52 × 2. Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ». Винні 3 000,00 грн Сплачено 1 000,00 грн з 4 000,00 грн · остання оплата 12.12 ІСТОРІЯ Скасувати: 12.12 Оплата 1 000,00 грн Ліна 1 000,00 грн Сплатити`

Its history: `Скасувати: 12.12 Оплата 1 000,00 грн Ліна 1 000,00 грн`

The sheet: `Скасувати: оплата 1 000,00 грн Оплата 1 000,00 грн записано помилково? Борг зросте на цю суму. Чому скасовуємо Так, скасувати Не скасовувати`

The card after: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Сусідня крамниця Магазин на Ринку · Лариса Записано 12.12, 13:29 · Ліна За продане позичене: Марсель чорний чорний, 52 × 2. Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ». Оплату 1 000,00 грн скасовано. Залишок 4 000,00 грн. Винні 4 000,00 грн Сплачено 0,00 грн з 4 000,00 грн ІСТОРІЯ 12.12 Оплата 1 000,00 грн Ліна Скасовано 12.12 · Оплату внесли помилково · Лариса 1 000,00 грн Сплатити`

The invoice, as the server has it: OPEN, owed 4000.00; Ліна's payment: {'id': 'bdb6bde7-fd2a-4c91-b366-e99ede86c17b', 'kind': 'PAYMENT', 'amount': '1000.00', 'at': '2026-12-12T11:29:45.172932Z', 'by': 'Ліна', 'note': None, 'paid_at': None, 'supplier_return_id': None, 'cancelled': {'reason': 'Оплату внесли помилково', 'by': 'Лариса', 'at': '2026-12-12T11:30:09.067306Z'}}

- held: case X: on Лариса's phone the card says «Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ».»; Ліна's payment in its history, pressed, asks «Скасувати: оплата 1 000,00 грн»; with its reason, «Так, скасувати»: cancelled, 4 000 owed again

# SECOND trades again: the owner lets it; Тетяна opens the app again

The answer: 200 {"id":"2843ef7c-8a9b-44ed-91b8-740faa185d32","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T11:30:12.007154Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T11:30:12.002863Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

Тетяна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales 201']; it says `Продаж Замовлення Каса Ще Продаж Магазин у ТЦ · Тетяна Продаж записано один раз Разом 2 600,00 грн готівкою. Зрозуміло Продати Повернути Внесок Склад «Спільний склад» ще чекає початкових залишків: його товар продавайте на папері. Знайти модель Вношу продаж з паперу Марсель чорний чорний 50 Власний склад другого магазину 1 Кошик порожній — знайдіть модель угорі.`

**Every sale** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
3
```

- held: SECOND trades again; Тетяна's app opened there sends the sale once by itself: «Продаж записано один раз», three sales, her phone keeps nothing

The pages' console errors: {'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'lina': [], 'larysa': []}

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
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
