
02:32:30 Kyiv: waiting until 04:55 — to install before 05:05 and block before 06:00
# Rehearsal: a blocked store's close past a real 06:00 and the evening's close after it; a launch payload older than its hour

One server at main, `de9f78c`; started 2026-12-19 04:55:00 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of 2026-12-04 with `launched` and `reload`, copied into the work directory; on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version. The server's and the phones' clocks as they are.

# Part 1. Installed at main, `de9f78c`; SECOND's first count, a business day back; Тетяна sells for 1 500 in cash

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

**Install step 3, the images, at `de9f78c`** — held (exit 0, 4.8 s)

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

**Install step 4 and 8's directory, at `de9f78c`** — held (exit 0, 10.5 s)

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
de9f78c
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `de9f78c`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.9 s)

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
2026-12-19 02:55:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=8511a2ff-8f50-4e81-b822-4b6b4801a4d4 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-e6eb56a1e1f8 Creating 
 Container birka-kept-check-api-run-e6eb56a1e1f8 Created 
2026-12-19 02:55:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=65cfccfd-8dbf-40c3-8681-bcb3f99a8ea0 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-9cac814d1664 Creating 
 Container birka-kept-check-api-run-9cac814d1664 Created 
2026-12-19 02:55:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=92fbf525-8558-43f2-bb09-d5d91c051464 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-dd0da061e417 Creating 
 Container birka-kept-check-api-run-dd0da061e417 Created 
2026-12-19 02:55:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=fc47a786-51ce-4354-b2fb-2085d6d91fc3 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-1d841ba41e9e Creating 
 Container birka-kept-check-api-run-1d841ba41e9e Created 
2026-12-19 02:55:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=043768aa-170f-4c6e-9254-a6cb67110d55 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-6f51a1502a29 Creating 
 Container birka-kept-check-api-run-6f51a1502a29 Created 
2026-12-19 02:55:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=960ab4da-940b-4ea6-9cf5-8c166e5d5beb role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-a55318d92f09 Creating 
 Container birka-kept-check-api-run-a55318d92f09 Created 
2026-12-19 02:55:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=984d9fc2-ed05-4a40-be02-2e84ab59ee4e role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-29f531fec9b5 Creating 
 Container birka-kept-check-api-run-29f531fec9b5 Created 
2026-12-19 02:55:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=e502af73-9dbb-4a91-9f1d-b79c32792b8b role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
feca3b1a-2b7b-4b21-8c93-08ea95606407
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
1 2026-12-17 true 500.00
```

SECOND's closes now: `SET
UPDATE 1
1 2026-12-17 true 500.00`; Тетяна's sale at 04:55:30, the drawer's day 2026-12-18

- held: 04:55 SECOND's first count, 500, by Зоряна, a business day back; Тетяна sells for 1 500 in cash before 06:00

# C2. Оксана's app opened with a launch signed 55 minutes before; used past its hour; reloaded; a new launch

04:55:31: her app, launched as at 04:00:30, sent ['POST /api/v1/auth/telegram 200']

- held: a launch 55 minutes old signs her in: her sections shown

05:01:33, the launch 61.1 minutes old: «Каса» tapped; it asked ['GET /api/v1/cash/drawer 200']; her page: `Продаж Замовлення Каса Ще Каса Магазин на Ринку · Оксана Каса ще не рахувалась Перший підрахунок Запишемо, скільки в касі зараз Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття`

- held: past the launch's hour her session still answers: «Каса» read, nothing refused

**The API's log of that sign-in** — ran (exit 0, 0.2 s)

```sh
docker compose logs --since 2m api | grep -iE 'init_data|sign_in|expired' | tail -4
```

```
api-1  | {"logger": "app.modules.identity.service", "reason": "expired", "counted": true, "event": "identity.sign_in_refused", "level": "warning", "request_id": "5a0d091b-a1ea-4876-836b-30caada42811", "timestamp": "2026-12-19T03:01:33.801007Z"}
api-1  | {"logger": "app.main", "code": "INVALID_INIT_DATA", "status": 401, "event": "domain_error", "level": "warning", "request_id": "5a0d091b-a1ea-4876-836b-30caada42811", "timestamp": "2026-12-19T03:01:33.801178Z"}
```

Reloaded (05:01:40), the launch kept in its address: True; it sent ['POST /api/v1/auth/telegram 401']; her page: `Бірка Вхід через Telegram Відкрийте застосунок знову кнопкою в боті вашого магазину. Спробувати ще раз`

- held: reloaded with its launch past the hour: the sign-in sent again with it and refused (401); her sections are gone

- DID NOT HOLD: her page says «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті.»

> **Finding:** her page says «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті.»


- held: a new launch from the bot signs her in again

The API's lines: `api-1 | {"logger": "app.modules.identity.service", "reason": "expired", "counted": true, "event": "identity.sign_in_refused", "level": "warning", "request_id": "5a0d091b-a1ea-4876-836b-30caada42811", "timestamp": "2026-12-19T03:01:33.801007Z"} api-1 | {"logger": "app.main", "code": "INVALID_INIT_DATA", "status": 401, "event": "domain_error", "level": "warning", "request_id": "5a0d091b-a1ea-4876-836b-30caada42811", "timestamp": "2026-12-19T03:01:33.801178Z"}`

05:01:40 Kyiv: waiting until 05:44 — to count and block shortly before 06:00

# C1. Тетяна closes the drawer, 2 000, with no network; SECOND blocked across 06:00

**SECOND closes with it kept** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(number || ' ' || business_day || ' ' || is_opening || ' ' || counted || ' ' || coalesce(expected::text, '-'), ', ' ORDER BY number) FROM cash_close WHERE store_id = '310c2d91-d5d0-4fd9-86d1-75aa6294bc96';
SQL
```

```
1 2026-12-17 true 500.00 -
```

- held: 05:44:01 kept: Тетяна's close of 2 000, «Підрахунок ще не підтверджено» on her page; the server holds `1 2026-12-17 true 500.00 -`

Тетяна's page left open, back on the network: ['POST /api/v1/cash/closes 403']; it says ['- heading "Каса" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']; keeps ['cash-pending']

- held: SECOND blocked; her close sent once and refused (403); her phone keeps it: sent ['POST /api/v1/cash/closes 403']

05:44:05 Kyiv: waiting until 06:02 — the server's clock past 06:00

06:02:00: the owner lets SECOND trade again: 200 {"id":"310c2d91-d5d0-4fd9-86d1-75aa6294bc96","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-19T04:02:00.052179Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-19T04:02:00.047887Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

**SECOND's closes after Тетяна's app** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(number || ' ' || business_day || ' ' || is_opening || ' ' || counted || ' ' || coalesce(expected::text, '-'), ', ' ORDER BY number) FROM cash_close WHERE store_id = '310c2d91-d5d0-4fd9-86d1-75aa6294bc96';
SQL
```

```
1 2026-12-17 true 500.00 -
```

Тетяна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/cash/closes 422']; it says ['- heading "Каса" [level=1]', '- alert: "Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття."']; its words `Продаж Замовлення Каса Ще Каса Магазин у ТЦ · Тетяна Каса відкрита · останнє закриття 18.12, 04:55 · Зоряна Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття`

- held: SECOND trades again; opened there, her app sends the close once: refused (422) as too late, not recorded (`1 2026-12-17 true 500.00 -`)

- held: with both clocks past 06:00 her page says «Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття.»

# C1, the evening. Тетяна sells for 1 000 in cash, then closes the drawer counting 3 000

**SECOND's closes after the evening's** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(number || ' ' || business_day || ' ' || is_opening || ' ' || counted || ' ' || coalesce(expected::text, '-'), ', ' ORDER BY number) FROM cash_close WHERE store_id = '310c2d91-d5d0-4fd9-86d1-75aa6294bc96';
SQL
```

```
1 2026-12-17 true 500.00 -, 2 2026-12-19 false 3000.00 3000.00
```

**SECOND's sales: the sum, the drawer's day** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(total::text || ' ' || ((sold_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date, ', ' ORDER BY sold_at) FROM sale WHERE store_id = '310c2d91-d5d0-4fd9-86d1-75aa6294bc96';
SQL
```

```
1500.00 2026-12-18, 1000.00 2026-12-19
```

The new day's sale at 06:02:05; the close's words: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Тетяна · закриття 19.12 Мало бути 3 000,00 грн Порахували 3 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Не закрито: 18.12 — цей день увійшов у це закриття. Готово`; SECOND's closes: `1 2026-12-17 true 500.00 -, 2 2026-12-19 false 3000.00 3000.00`; its sales: `1500.00 2026-12-18, 1000.00 2026-12-19`

- held: the evening's close expects 3 000 — the first count's 500, the lost day's (2026-12-18) 1 500 and today's 1 000 — and is today's (2026-12-19); the lost day has no close of its own

The pages' console errors: {'zoriana': [], 'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 422 ()'], 'oksana': ['Failed to load resource: the server responded with a status of 401 ()']}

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- her page says «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті.»
