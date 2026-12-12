# Rehearsal: a blocked store, two more kinds — a return kept there, and a seller of both stores with a sale kept there

One server at main, `6b1642f`; started 2026-12-12 16:01:44 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `6b1642f`; goods in SECOND's own warehouse; Тетяна sells a Марсель 48 there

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

**Install step 3, the images, at `6b1642f`** — held (exit 0, 1.0 s)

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

**Install step 4 and 8's directory, at `6b1642f`** — held (exit 0, 10.3 s)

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
6b1642f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `6b1642f`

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
2026-12-12 14:02:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=48e12581-fb8c-42ab-9939-fb5dc99c0742 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-f96b05782382 Creating 
 Container birka-kept-check-api-run-f96b05782382 Created 
2026-12-12 14:02:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=f2e63441-52c8-4321-ac3a-948d82f3f6f5 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-af2249b3dda6 Creating 
 Container birka-kept-check-api-run-af2249b3dda6 Created 
2026-12-12 14:02:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=6833277f-b9ab-4e28-a470-9f7237a816d6 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-4379ec6842d7 Creating 
 Container birka-kept-check-api-run-4379ec6842d7 Created 
2026-12-12 14:02:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=ba12f2ad-e348-4ea4-b59f-68f095bb42e5 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-16c938f1d125 Creating 
 Container birka-kept-check-api-run-16c938f1d125 Created 
2026-12-12 14:02:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=6edb9118-7494-4ad3-aa6b-c350412a18f4 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-ce4d03267a59 Creating 
 Container birka-kept-check-api-run-ce4d03267a59 Created 
2026-12-12 14:02:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=89a005f0-23a0-41ea-afc5-1e4dd2084181 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-44e0b03634c2 Creating 
 Container birka-kept-check-api-run-44e0b03634c2 Created 
2026-12-12 14:02:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=4ae61929-0ff6-4bfd-92e5-ea70b3e51e57 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-0aa0b16297d9 Creating 
 Container birka-kept-check-api-run-0aa0b16297d9 Created 
2026-12-12 14:02:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=a82baff5-4ced-47c7-ab93-c765d049592a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
d477642a-ea1f-4683-9d17-b3dd6a4084c8
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-f5f4bcee05f7 Creating 
 Container birka-kept-check-api-run-f5f4bcee05f7 Created 
2026-12-12 14:02:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=4fa907ac-de6e-4e34-95cb-5be3cf8284b6 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 and two 50 into «Власний склад другого магазину».

**The ledger after her sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund;
SQL
```

```
sales|1
refunds|0
```

- held: Тетяна sells Марсель 48 from SECOND's own warehouse, 2 400: {'sales': 1, 'refunds': 0}

# Part 2. With no network: Тетяна's return of it, Марко's sale of a Марсель 50 in SECOND; the owner blocks SECOND

**The ledger with both kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund;
SQL
```

```
sales|1
refunds|0
```

- held: 16:02:12 kept: «Повернення ще не підтверджено» on Тетяна's page, «Продаж ще не підтверджено» on Марко's; the server holds neither: [['return-pending'], ['sale-pending']]

The block's answer: 200 {"id":"f8f5a46b-0a92-4cb8-a55b-283ed1ba5413","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T14:02:12.116794Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T14:02:12.113919Z"}]}

SECOND, as the server has it: BLOCKED

- held: the owner blocks SECOND, with a reason

# Part 3. Both pages back on the network; then opened again; Марко goes into MAIN

Тетяна's page left open, back on the network: ['POST /api/v1/sales/76b9ddf6-452f-47a9-b1d3-d6d88e5ae4dc/refunds 403']; it says ['- heading "Повернення" [level=1]', '- heading "Повернення ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- heading "Марсель чорний чорний · 48" [level=3]', '- status: "Цілі: 1"', '- status: "Пошкоджені: 0"']; keeps ['return-pending']

Марко's page left open, back on the network: ['POST /api/v1/sales 403']; it says ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:', '- alert:']; keeps ['sale-pending']

**The ledger after both pages** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund;
SQL
```

```
sales|1
refunds|0
```

- held: each sent once and refused (403): nothing recorded; sent ['POST /api/v1/sales/76b9ddf6-452f-47a9-b1d3-d6d88e5ae4dc/refunds 403'], ['POST /api/v1/sales 403']

- held: each phone keeps its own and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Повернення" [level=1]', '- heading "Повернення ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- heading "Марсель чорний чорний · 48" [level=3]']; ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

Тетяна's app opened again: `Магазин у ТЦ · Тетяна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Тетяна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the return

Марко's app opened again, before a store is chosen: `Де ви сьогодні? Продажі запишуться на той магазин, у якому ви зараз. Магазин на Ринку MAIN Магазин у ТЦ SECOND Заблоковано власником з 12.12.2026`

In MAIN: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Марко Змінити магазин Продати Повернути Внесок Завантажуємо склади… Вношу продаж з паперу`; sections ['Продаж', 'Замовлення', 'Каса', 'Ще']

**Марсель 48 in «Спільний склад» before his delivery** — held (exit 0, 0.4 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = 'f41e9261-7b73-4d71-aaa2-51771cdc8bc3' AND size_id = '9d25a1b6-5052-4e1e-b90f-3030c46dcf3e';
SQL
```

```
4
```

**Марсель 48 in «Спільний склад» after it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = 'f41e9261-7b73-4d71-aaa2-51771cdc8bc3' AND size_id = '9d25a1b6-5052-4e1e-b90f-3030c46dcf3e';
SQL
```

```
5
```

Марко's page after the delivery: `Продаж Замовлення Каса Ще ← Ще Прийшло 1 шт. · склад «Спільний склад» · Закупівля Магазин на Ринку · Марко Змінити магазин Марсель чорний чорний · 48 +1 · тепер на складі 5 Прийняти ще`

- held: Марко works in MAIN meanwhile: a delivery of one Марсель 48 into «Спільний склад» recorded (4 → 5); his phone still keeps SECOND's sale

# Part 4. The owner lets SECOND trade again; each app opened in SECOND

The answer: 200 {"id":"f8f5a46b-0a92-4cb8-a55b-283ed1ba5413","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T14:02:48.114365Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T14:02:48.111626Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

Тетяна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales/76b9ddf6-452f-47a9-b1d3-d6d88e5ae4dc/refunds 201']; it says `Продаж Замовлення Каса Ще Продаж Магазин у ТЦ · Тетяна Повернення записано один раз Готівка 2 400,00 грн Якщо гроші ще не повернули — поверніть покупцю 2 400,00 грн готівкою. Якщо вже повернули, поки сервер не відповідав, — не повертайте вдруге. Цілі: 1 шт. — на склад, з якого продали. Зрозуміло Продати Повернути Внесок Що повертають? СЬОГОДНІ Марсель чорний чорний · 48 · повернено 1 шт. 16:02 · 1 шт. Усе вже повернено`

Марко's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales 201']; it says `Продаж Замовлення Каса Ще Продаж Магазин у ТЦ · Марко Змінити магазин Продаж записано один раз Разом 2 500,00 грн готівкою. Зрозуміло Продати Повернути Внесок Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S Спільний склад 6 M Спільний склад 8 L Спільний склад 6 XL Спільний склад 12 Лоран шоколад шоколад M Спільний склад 12 L Спільний склад 20 Марсель чорний чорний 48 Власний склад другого магазину 2 48 Спільний склад 5 50 Власний склад другого магазину 1 50 Спільний склад 4 52 Спільний склад 4 Кошик порожній — знайдіть модель угорі.`

**The ledger after both** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund;
SQL
```

```
sales|2
refunds|1
```

- held: SECOND trades again; opened there, each app sends its own once by itself: «Повернення записано один раз», «Продаж записано один раз»; {'sales': 2, 'refunds': 1}; neither phone keeps anything

The pages' console errors: {'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'marko': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()']}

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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
