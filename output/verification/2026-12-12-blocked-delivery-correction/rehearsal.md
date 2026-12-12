# Rehearsal: a blocked store, a delivery and a correction kept there

One server at main, `3de95b8`; started 2026-12-12 22:02:32 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `3de95b8`; two Марсель 48 in SECOND's own warehouse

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

**Install step 3, the images, at `3de95b8`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `3de95b8`** — held (exit 0, 10.3 s)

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
3de95b8
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `3de95b8`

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
2026-12-12 20:02:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=8d1b90a6-cbcc-418d-9cd9-120757831657 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-010b90e63bc9 Creating 
 Container birka-kept-check-api-run-010b90e63bc9 Created 
2026-12-12 20:02:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=35e9ada5-f7a7-46bd-858c-4b8e04e0bf01 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-606dfce51d82 Creating 
 Container birka-kept-check-api-run-606dfce51d82 Created 
2026-12-12 20:02:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=2ec72fa5-95f3-4631-83ec-c62d6b51f074 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-1aa2ca77306a Creating 
 Container birka-kept-check-api-run-1aa2ca77306a Created 
2026-12-12 20:02:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=c9e6eb1d-9b5c-467a-bb3b-b4faaed4a4b4 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-386151725114 Creating 
 Container birka-kept-check-api-run-386151725114 Created 
2026-12-12 20:02:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=ecbae975-4d4b-4c2f-af21-6b8527d043b2 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-d17a3928c00c Creating 
 Container birka-kept-check-api-run-d17a3928c00c Created 
2026-12-12 20:02:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=c2d356a2-67b5-4952-87a6-d68f6b6a62d3 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-78f47e8e2cd6 Creating 
 Container birka-kept-check-api-run-78f47e8e2cd6 Created 
2026-12-12 20:02:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=38ea5465-ce8e-4840-b7f6-7382628145d8 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-af939f2a29ac Creating 
 Container birka-kept-check-api-run-af939f2a29ac Created 
2026-12-12 20:02:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=faece043-4b5b-4540-852f-d8864613df34 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
0fb914b2-2698-4a46-a3f3-629e15b1dc23
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-0e1c9f0f11e5 Creating 
 Container birka-kept-check-api-run-0e1c9f0f11e5 Created 
2026-12-12 20:02:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=81fe2dea-3de8-4b01-b5b2-19a78df8c8bd role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**Марсель 48 in SECOND's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '0fb914b2-2698-4a46-a3f3-629e15b1dc23' AND size_id = '065059e6-4480-423f-8b52-33fe61282b86';
SQL
```

```
2
```

**SECOND's deliveries and corrections** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM goods_receipt WHERE receiving_store_id = 'adaa2c63-aebf-40cc-8cfc-9841de720ee5') || ' ' || (SELECT count(*) FROM stock_adjustment WHERE acting_store_id = 'adaa2c63-aebf-40cc-8cfc-9841de720ee5');
SQL
```

```
1 0
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 into «Власний склад другого магазину».

- held: two Марсель 48 in SECOND's own warehouse; SECOND's deliveries and corrections: ('1', '0')

# Part 2. With no network: Зоряна's delivery of two, Ліна's correction of one lost; the owner blocks SECOND

**Марсель 48 there with both kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '0fb914b2-2698-4a46-a3f3-629e15b1dc23' AND size_id = '065059e6-4480-423f-8b52-33fe61282b86';
SQL
```

```
2
```

- held: 22:03:00 kept: «Приймання ще не підтверджено» on Зоряна's page, «Коригування ще не підтверджено» on Ліна's; the server holds neither: [('Зоряна', ['receipt-pending']), ('Ліна', ['adjustment-pending'])]

Зоряна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Продаж Замовлення Каса Ще ← Ще Прийшов товар Магазин у ТЦ · Зоряна Ще не підтверджено Приймання ще не підтверджено Невідомо, чи записано попередню поставку. Перевірте результат — та сама поставка не буде прийнята двічі. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 22:02. Запишіть цю операцію на папері з позначкою «у телефоні — Зоряна» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевіряємо кожні 20 с Перевірити результат приймання Поставка Власний склад другого магази`

Ліна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Продаж Магазин у ТЦ · Ліна Ще не підтверджено Коригування ще не підтверджено Невідомо, чи записано попереднє коригування залишку. Перевірте результат — те саме коригування не застосується двічі. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 22:02. Запишіть цю операцію на папері з позначкою «у телефоні — Ліна» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевіряємо кожні 20 с Перевірити результат коригування МАРСЕЛЬ ЧОРНИЙ ЧОРНИЙ Ці`

The block's answer: 200 {"id":"adaa2c63-aebf-40cc-8cfc-9841de720ee5","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T20:03:00.077591Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T20:03:00.072375Z"}]}

SECOND, as the server has it: BLOCKED

- held: the owner blocks SECOND, with a reason

# Part 3. Each page back on the network, then opened again

Зоряна's page left open, back on the network: ['POST /api/v1/inventory/receipts 403']; it says ['- heading "Прийшов товар" [level=1]', '- heading "Приймання ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:', '- heading "У поставці" [level=2]']; keeps ['receipt-pending']

**Марсель 48 there after Зоряна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '0fb914b2-2698-4a46-a3f3-629e15b1dc23' AND size_id = '065059e6-4480-423f-8b52-33fe61282b86';
SQL
```

```
2
```

- held: Зоряна's receipt sent once and refused (403): nothing recorded; sent ['POST /api/v1/inventory/receipts 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Прийшов товар" [level=1]', '- heading "Приймання ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

Зоряна's app opened again: `Магазин у ТЦ · Зоряна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Зоряна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the receipt

Ліна's page left open, back on the network: ['POST /api/v1/inventory/adjustments 403']; it says ['- heading "Марсель чорний чорний" [level=1]', '- heading "Коригування ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']; keeps ['adjustment-pending']

**Марсель 48 there after Ліна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '0fb914b2-2698-4a46-a3f3-629e15b1dc23' AND size_id = '065059e6-4480-423f-8b52-33fe61282b86';
SQL
```

```
2
```

- held: Ліна's adjustment sent once and refused (403): nothing recorded; sent ['POST /api/v1/inventory/adjustments 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Марсель чорний чорний" [level=1]', '- heading "Коригування ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

Ліна's app opened again: `Магазин у ТЦ · Ліна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Ліна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the adjustment

# Part 4. The owner lets SECOND trade again; each app opened in SECOND

The answer: 200 {"id":"adaa2c63-aebf-40cc-8cfc-9841de720ee5","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T20:03:20.539887Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T20:03:20.532667Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

Зоряна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/inventory/receipts 201']; it says `Продаж Замовлення Каса Ще ← Ще Прийшов товар Магазин у ТЦ · Зоряна Приймання записано один раз Зрозуміло Поставка Власний склад другого магазину Спільний склад Пошук у каталозі Як надійшов: Закупівля · ціна не вказана 0 шт. Записати прихід · 0 шт.`

Ліна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/inventory/adjustments 201']; it says `Сьогодні Продаж Замовлення Гроші Ще Коригування записано один раз Облік 4 → 3. Зрозуміло Сьогодні Субота, 12 грудня · Ліна Модель, покупець або ТТН СЬОГОДНІ ДОСІ наживо · 22:03 0,00 грн продано · 0 шт. Гроші 0,00 грн Каса ще не рахувалась Ніхто не винен Вас нічого не чекає.`

**Марсель 48 there after both apps** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '0fb914b2-2698-4a46-a3f3-629e15b1dc23' AND size_id = '065059e6-4480-423f-8b52-33fe61282b86';
SQL
```

```
3
```

**SECOND's deliveries and corrections after both apps** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM goods_receipt WHERE receiving_store_id = 'adaa2c63-aebf-40cc-8cfc-9841de720ee5') || ' ' || (SELECT count(*) FROM stock_adjustment WHERE acting_store_id = 'adaa2c63-aebf-40cc-8cfc-9841de720ee5');
SQL
```

```
2 1
```

Марсель 48 in SECOND's own warehouse: 3; SECOND's deliveries and corrections: ('2', '1')

- held: SECOND trades again; opened there, each app sends its own once by itself: the delivery of two and the correction of one, each recorded once, 3 there; the phones keep nothing: {'Зоряна': True, 'Ліна': True}

The pages' console errors: {'zoriana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()']}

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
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
