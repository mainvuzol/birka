# Rehearsal: a drawer close kept while its store is blocked, under ten minutes and past 06:00

One server at main, `1a8a2bb`; started 2026-12-13 01:16:54 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of 2026-12-04 with one more command, `clock`, copied into the work directory; on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; SECOND's first count, a business day back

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.8 s)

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
2026-12-12 23:17:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=dcd9fe7f-2469-4079-b2fb-6c03e54a64c2 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-1ac241dbc0f0 Creating 
 Container birka-kept-check-api-run-1ac241dbc0f0 Created 
2026-12-12 23:17:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=a92cf1be-ed40-4d9a-9666-ebcb2a6a7861 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-9f5e78ba26fa Creating 
 Container birka-kept-check-api-run-9f5e78ba26fa Created 
2026-12-12 23:17:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=403c7d71-86c3-4f7b-b0e6-d245c8fbb37c role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-f0ae16d4f760 Creating 
 Container birka-kept-check-api-run-f0ae16d4f760 Created 
2026-12-12 23:17:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=6a804974-ff04-459a-b518-55c701668cbb role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-11acbd5855cd Creating 
 Container birka-kept-check-api-run-11acbd5855cd Created 
2026-12-12 23:17:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=04d06cd0-5d11-48ee-8b25-87ccf391a183 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-b0b170ef89a6 Creating 
 Container birka-kept-check-api-run-b0b170ef89a6 Created 
2026-12-12 23:17:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=cd748e1e-b525-4951-bed0-ba1d5a6282ec role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-2581a1c7ae11 Creating 
 Container birka-kept-check-api-run-2581a1c7ae11 Created 
2026-12-12 23:17:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=d36b6d14-c359-4a6f-8a6c-8f5717e1b5d2 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-bfda63426a98 Creating 
 Container birka-kept-check-api-run-bfda63426a98 Created 
2026-12-12 23:17:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=1414e93a-3c9a-4051-992b-566f46b6c75e role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
c0e52d30-4f60-40bb-9ed8-7bd1408219f8
```

**Staged: the first count moved one business day back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT number || ' ' || business_day || ' ' || is_opening || ' ' || counted FROM cash_close ORDER BY number;
SQL
```

```
SET
UPDATE 1
1 2026-12-11 true 500.00
```

SECOND's closes now: `SET
UPDATE 1
1 2026-12-11 true 500.00`

**SECOND's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || count(*) FILTER (WHERE NOT is_opening) || ' ' || coalesce(max(counted) FILTER (WHERE NOT is_opening)::text, '-') FROM cash_close WHERE store_id = '48b73508-1aeb-4663-9a85-1518b934498c';
SQL
```

```
1 0 -
```

- held: 01:17 SECOND's first count: 500, by Зоряна, on her page; a business day back

# Part 2. A block shorter than ten minutes: Зоряна's close kept, SECOND blocked and let trade again

**What the server holds with it kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || count(*) FILTER (WHERE NOT is_opening) || ' ' || coalesce(max(counted) FILTER (WHERE NOT is_opening)::text, '-') FROM cash_close WHERE store_id = '48b73508-1aeb-4663-9a85-1518b934498c';
SQL
```

```
1 0 -
```

- held: 01:17:21 kept: Зоряна's close of 500, «Підрахунок ще не підтверджено» on her page; the server holds none: ['cash-pending']

The block's answer: 200 {"id":"48b73508-1aeb-4663-9a85-1518b934498c","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T23:17:21.959503Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T23:17:21.957081Z"}]}

Зоряна's page left open, back on the network: ['POST /api/v1/cash/closes 403']; it says ['- heading "Каса" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']; keeps ['cash-pending']

**What the server holds after her page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || count(*) FILTER (WHERE NOT is_opening) || ' ' || coalesce(max(counted) FILTER (WHERE NOT is_opening)::text, '-') FROM cash_close WHERE store_id = '48b73508-1aeb-4663-9a85-1518b934498c';
SQL
```

```
1 0 -
```

- held: SECOND blocked; Зоряна's close sent once and refused (403): nothing recorded; sent ['POST /api/v1/cash/closes 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Каса" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

The owner lets SECOND trade again, 4 s after her count: 200 {"id":"48b73508-1aeb-4663-9a85-1518b934498c","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T23:17:26.140445Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T23:17:26.138712Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

**SECOND's closes after Зоряна's app** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || count(*) FILTER (WHERE NOT is_opening) || ' ' || coalesce(max(counted) FILTER (WHERE NOT is_opening)::text, '-') FROM cash_close WHERE store_id = '48b73508-1aeb-4663-9a85-1518b934498c';
SQL
```

```
2 1 500.00
```

Зоряна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/cash/closes 201']; it says ['- heading "Касу закрито" [level=1]', '- status: Підрахунок записано один раз.']; its words `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Зоряна · закриття 12.12 Мало бути 500,00 грн Порахували 500,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Підрахунок записано один раз. Готово`

- held: SECOND trades again; opened there, 8 s after her count, Зоряна's app sends her close once by itself: recorded (2 1 500.00); her phone keeps nothing ([])

- held: her page says nothing of a count come too late

# Part 3. A block that outlasts 06:00: Тетяна's close kept, SECOND blocked, her phone's clock past 06:00, SECOND let trade again

**Staged: the closes moved one business day back again** — held (exit 0, 0.1 s)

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
1 2026-12-10 true 500.00
2 2026-12-11 false 500.00
```

SECOND's closes now: `SET
UPDATE 2
1 2026-12-10 true 500.00
2 2026-12-11 false 500.00`

**What the server holds with it kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || count(*) FILTER (WHERE NOT is_opening) || ' ' || coalesce(max(counted) FILTER (WHERE NOT is_opening)::text, '-') FROM cash_close WHERE store_id = '48b73508-1aeb-4663-9a85-1518b934498c';
SQL
```

```
2 1 500.00
```

- held: 01:17:31 kept: Тетяна's close of 500, «Підрахунок ще не підтверджено» on her page; the server holds only the earlier ones: ['cash-pending']

The block's answer: 200 {"id":"48b73508-1aeb-4663-9a85-1518b934498c","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T23:17:31.565221Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T23:17:31.563603Z"},{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","

Тетяна's page left open, back on the network: ['POST /api/v1/cash/closes 403']; it says ['- heading "Каса" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']; keeps ['cash-pending']

**What the server holds after her page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || count(*) FILTER (WHERE NOT is_opening) || ' ' || coalesce(max(counted) FILTER (WHERE NOT is_opening)::text, '-') FROM cash_close WHERE store_id = '48b73508-1aeb-4663-9a85-1518b934498c';
SQL
```

```
2 1 500.00
```

- held: SECOND blocked; Тетяна's close sent once and refused (403): nothing recorded; sent ['POST /api/v1/cash/closes 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Каса" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

Staged: Тетяна's phone's clock moved to 2026-12-13 06:05 Kyiv; her page's clock now reads `Sun Dec 13 2026 06:05:00 GMT+0200 (за східноєвропейським стандартним часом)`. The server's clock: 2026-12-13 01:17:35 Kyiv, as it is.

The owner lets SECOND trade again: 200 {"id":"48b73508-1aeb-4663-9a85-1518b934498c","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T23:17:35.720936Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T23:17:35.719116Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

**SECOND's closes after Тетяна's app** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || count(*) FILTER (WHERE NOT is_opening) || ' ' || coalesce(max(counted) FILTER (WHERE NOT is_opening)::text, '-') FROM cash_close WHERE store_id = '48b73508-1aeb-4663-9a85-1518b934498c';
SQL
```

```
2 1 500.00
```

Тетяна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/cash/closes 422']; it says ['- heading "Каса" [level=1]', '- alert: "Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття."']; its words `Продаж Замовлення Каса Ще Каса Магазин у ТЦ · Тетяна Каса відкрита · останнє закриття 12.12, 01:17 · Зоряна Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття`

Her page's clock: `Sun Dec 13 2026 06:05:05 GMT+0200 (за східноєвропейським стандартним часом)`

- held: SECOND trades again; opened there, Тетяна's app sends her close once: refused (422, `COUNT_IS_STALE`), not recorded (2 1 500.00), let go ([])

- held: her page says «Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття.», not to count again now

«Закрити касу» on her screen after the refusal: 1

The pages' console errors: {'zoriana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 422 ()']}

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
