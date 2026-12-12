# Rehearsal: a blocked store, an order's step kept there, and the blocked store chosen at the door

One server at main, `8ed6994`; started 2026-12-12 18:43:46 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `8ed6994`; goods in SECOND's own warehouse; Ліна's order of a Марсель 48 there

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

**Install step 3, the images, at `8ed6994`** — held (exit 0, 1.1 s)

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

**Install step 4 and 8's directory, at `8ed6994`** — held (exit 0, 10.3 s)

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
8ed6994
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `8ed6994`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.4 s)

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
2026-12-12 16:44:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=32c4f914-bd4d-4890-bbab-d04df7b71e79 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-aa4dafe84dd1 Creating 
 Container birka-kept-check-api-run-aa4dafe84dd1 Created 
2026-12-12 16:44:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=9de58b0e-bcce-4b40-b0bc-6d484dbce0ea role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-0a680d6aba37 Creating 
 Container birka-kept-check-api-run-0a680d6aba37 Created 
2026-12-12 16:44:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=782c9088-2ef3-4b4f-b1b2-66931433f08b role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-f06bb801d754 Creating 
 Container birka-kept-check-api-run-f06bb801d754 Created 
2026-12-12 16:44:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=5e897a51-393d-4b34-9a43-3542f87a74df role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-5af61f6d6823 Creating 
 Container birka-kept-check-api-run-5af61f6d6823 Created 
2026-12-12 16:44:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=480eadb4-ed98-4ee2-a073-c85ce796049f role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-ac97823c1762 Creating 
 Container birka-kept-check-api-run-ac97823c1762 Created 
2026-12-12 16:44:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=ba1ab4b4-39fa-4361-9305-193b12aa7256 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-a9827811f0ff Creating 
 Container birka-kept-check-api-run-a9827811f0ff Created 
2026-12-12 16:44:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=77c5bc57-85c7-4c3c-8a7a-036dfed9dead role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-2335ad61ee44 Creating 
 Container birka-kept-check-api-run-2335ad61ee44 Created 
2026-12-12 16:44:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=11044d5e-873f-4d25-bf36-2a2d4084ff9b role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
ac785a9d-c780-4da6-8381-9c3228c11e76
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-29da371fcd84 Creating 
 Container birka-kept-check-api-run-29da371fcd84 Created 
2026-12-12 16:44:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=4cb39f4d-6d70-4dd5-83ba-f070eb039062 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The order, as made** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = 'cbb121be-d174-4c94-b17c-a6352bd35ced';
SQL
```

```
READY_TO_DISPATCH
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 into «Власний склад другого магазину» and makes an order of one there.

- held: Ліна's order at SECOND waits to be sent: READY_TO_DISPATCH

# Part 2. With no network: Тетяна's «Відправлено»; the owner blocks SECOND

**The order with the step kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = 'cbb121be-d174-4c94-b17c-a6352bd35ced';
SQL
```

```
READY_TO_DISPATCH
```

- held: 18:44:13 kept: «Операцію «Відправлено» ще не підтверджено» on Тетяна's page; the server holds the order unsent: ['pending']

Тетяна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Продаж Замовлення Каса Ще ← До замовлень Марсель чорний чорний · 48 Магазин у ТЦ · Тетяна · замовлено 12.12 · № cbb121be Ще не підтверджено Операцію «Відправлено» ще не підтверджено Марсель чорний чорний · 48 · Нова пошта — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 18:44. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевіряємо кожні 20 с Перевірити результат замовлення До відправлення 12.12 Відправлено Прибув на пошту Клієнт забрав У ПОСИЛЦІ Марсел`

The block's answer: 200 {"id":"e93cd8ed-86a8-47ef-bbb3-18f814f52bbb","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T16:44:13.945579Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T16:44:13.942562Z"}]}

SECOND, as the server has it: BLOCKED

- held: the owner blocks SECOND, with a reason

# Part 3. Тетяна's page back on the network, then opened again; Марко chooses SECOND at the door

Тетяна's page left open, back on the network: ['POST /api/v1/orders/cbb121be-d174-4c94-b17c-a6352bd35ced/dispatch 403']; it says ['- heading "Марсель чорний чорний · 48" [level=1]', '- heading "Операцію «Відправлено» ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps ['pending']

**The order after her page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = 'cbb121be-d174-4c94-b17c-a6352bd35ced';
SQL
```

```
READY_TO_DISPATCH
```

- held: her step sent once and refused (403): nothing recorded; sent ['POST /api/v1/orders/cbb121be-d174-4c94-b17c-a6352bd35ced/dispatch 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Марсель чорний чорний · 48" [level=1]', '- heading "Операцію «Відправлено» ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

Тетяна's app opened again: `Магазин у ТЦ · Тетяна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Тетяна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the step

Марко's door: `Де ви сьогодні? Продажі запишуться на той магазин, у якому ви зараз. Магазин на Ринку MAIN Магазин у ТЦ SECOND Заблоковано власником з 12.12.2026`

SECOND chosen there: `Магазин у ТЦ · Марко Змінити магазин Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

His calls: ['POST /api/v1/auth/telegram 200']

- held: Марко's door names SECOND blocked; chosen there, it opens on the block's plate

# Part 4. The owner lets SECOND trade again; Тетяна's app opened in SECOND

The answer: 200 {"id":"e93cd8ed-86a8-47ef-bbb3-18f814f52bbb","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T16:44:34.266175Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T16:44:34.262314Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

**The order after her app** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = 'cbb121be-d174-4c94-b17c-a6352bd35ced';
SQL
```

```
DISPATCHED
```

**The order's commands that sent it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM order_command WHERE order_id = 'cbb121be-d174-4c94-b17c-a6352bd35ced' AND response_snapshot->>'status' = 'DISPATCHED';
SQL
```

```
1
```

Тетяна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/orders/cbb121be-d174-4c94-b17c-a6352bd35ced/dispatch 200']; it says `Продаж Замовлення Каса Ще ← До замовлень Марсель чорний чорний · 48 Магазин у ТЦ · Тетяна · замовлено 12.12 · № cbb121be Операцію «Відправлено» записано один раз До відправлення 12.12 Відправлено Прибув на пошту Клієнт забрав У ПОСИЛЦІ Марсель чорний чорний · 48 склад «Власний склад другого магазину» 2 400,00 грн Разом 2 400,00 грн ДОСТАВКА Нова пошта · ТТН ще немає Історія доставки ТТН ще немає — вписати Товар повернувся на склад Прибув на пошту`

The order: DISPATCHED; sent 1 time(s)

- held: SECOND trades again; opened there, her app sends the step once by itself: the order «Відправлено», once; her phone keeps nothing

The pages' console errors: {'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'marko': []}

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
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
