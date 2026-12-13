# Rehearsal: a return and a debt payment of an outage typed from paper after the drawer's close

One server at main, `1a8a2bb`; started 2026-12-13 01:27:34 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; a cash sale and a debt; MAIN's first count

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 2.6 s)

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
2026-12-12 23:27:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=2a6809f2-d9d6-45c2-8cf1-f94668b898e7 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-71a8337dfdd6 Creating 
 Container birka-kept-check-api-run-71a8337dfdd6 Created 
2026-12-12 23:27:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=6111862d-b749-419b-acf8-78469d76f34e role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-0e368e570f4c Creating 
 Container birka-kept-check-api-run-0e368e570f4c Created 
2026-12-12 23:27:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=62d98fb7-9ed8-447f-b6a9-3f3d8fab2f74 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-2e03bc90acef Creating 
 Container birka-kept-check-api-run-2e03bc90acef Created 
2026-12-12 23:27:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=e8553647-ce2f-49c9-b202-ca55916a5273 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-842ac83f8d64 Creating 
 Container birka-kept-check-api-run-842ac83f8d64 Created 
2026-12-12 23:27:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=ae2ac862-dddf-42e6-9589-59f053eece1b role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-7f2c51d7323b Creating 
 Container birka-kept-check-api-run-7f2c51d7323b Created 
2026-12-12 23:27:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=ee368d12-8a80-4dce-8a81-72bdab7a5e2b role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-419602250252 Creating 
 Container birka-kept-check-api-run-419602250252 Created 
2026-12-12 23:27:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=d00bdb42-63a3-4ff6-96fe-e22b28a8262e role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-9bc4062398af Creating 
 Container birka-kept-check-api-run-9bc4062398af Created 
2026-12-12 23:27:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=af58fd9e-2f1c-4ae0-902e-4e96924a3c13 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
b455d16d-6c87-4919-b689-1d8b8f6447e5
```

Through the API, by Оксана: Лоран бежевий бежевий M sold for 2 500 in cash; Марсель 48 sold on credit to Ірина Боржник, 3 000, 1 000 paid now.

- held: Ірина Боржник owes MAIN 2000.00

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
1 2026-12-11 true 5000.00
```

MAIN's closes now: `SET
UPDATE 1
1 2026-12-11 true 5000.00`

**MAIN's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '3400ba09-607f-4fd8-9705-1a0dec8ee19e';
SQL
```

```
opening 5000.00
```

- held: 01:28 MAIN's first count: 5 000, by Оксана, on her page; a business day back

# Part 2. The outage: the API stopped; a return and a payment on paper; the API started again

**The outage: the API stopped** — held (exit 0, 0.6 s)

```sh
docker compose stop api
```

```
Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-api-1 Stopped
```

Оксана's app opened with the API stopped: `Бірка Вхід через Telegram Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Спробувати ще раз`

On paper, 01:28: 2 500 handed back for Лоран бежевий бежевий M; 400 taken from Ірина Боржник, in cash.

- held: her app says the server does not answer

**The API started again** — held (exit 0, 0.2 s)

```sh
docker compose start api
```

```
Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-api-1 Started
```

Ready again at 01:28:05.

# Part 3. Before typing the paper, Оксана closes the drawer, counting 2 900

**MAIN's closes after the first** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '3400ba09-607f-4fd8-9705-1a0dec8ee19e';
SQL
```

```
opening 5000.00, 2900.00 of 5000.00 (-2100.00)
```

**The closes' reasons** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(c.number || ': ' || r.reason, '; ' ORDER BY c.number), '-') FROM cash_close_reason r JOIN cash_close c ON c.id = r.close_id;
SQL
```

```
2: Повернення чи внесок під час збою
```

Her close: `← Каса Підрахунок каси Магазин на Ринку · Оксана · 01:28 Спершу запишіть видане з каси Поки рахуєте, не продавайте. Спершу внесіть усе з паперу й перевірте, чи нічого не чекає на інших телефонах. Скільки готівки в касі зараз 1 2 3 4 5 6 7 8 9 , 0 Закрити касу ⟶ Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 5 000,00 грн Порахували 2 900,00 грн Нестача 2 100,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину ⟶ (the field: 'Повернення чи внесок під час збою') ⟶ Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 5 000,00 грн Порахували 2 900,00 грн Нестача 2 100,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Причина: «Повернення чи внесок під час збою» · Оксана Причину записано. Власник отримає повідомлення. Готово`

- held: the close: «Мало бути 5 000,00 грн», «Порахували 2 900,00 грн», short by 2 100 (`opening 5000.00, 2900.00 of 5000.00 (-2100.00)`); one tap gives «Повернення чи внесок під час збою», recorded (`2: Повернення чи внесок під час збою`)

# Part 4. Оксана types the return and the payment from paper

**The return and the payment typed: their mark, sum, period and the paper's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'refund ' || during_outage || ' ' || total_amount::text || ' ' || drawer_period || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM refund
UNION ALL SELECT 'payment ' || during_outage || ' ' || amount::text || ' ' || drawer_period || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM credit_entry WHERE during_outage
ORDER BY 1;
SQL
```

```
payment true 400.00 3 01:28
refund true 2500.00 3 01:28
```

It sent ['POST /api/v1/sales/2975d505-5488-48d6-8bdb-8c722c5d1ff0/refunds 201', 'POST /api/v1/credits/647ad880-8a03-414c-bdca-243d6172601f/payments 201']

The return's result: `Продаж Замовлення Каса Ще Повернення записано Магазин на Ринку · Оксана Повернено під час збою · за папером 13.12, 01:28 Уже повернули під час збою 2 500,00 грн 2 500,00 грн готівкою повернули під час збою — вдруге не повертайте. Лоран бежевий бежевий · M × 1 Цілі: 1 шт. — на склад, з якого продали. Помилилися з поверненням? Продайте ці речі знову на касі. Ще повернення Новий продаж`

The payment's: `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Внесок під час збою · за папером 13.12, 01:28 Уже взяли під час збою 400,00 грн Внесок 400,00 грн з паперу записано: готівкою. Залишок боргу 1 600,00 грн. Марсель чорний чорний × 1 Усього винні магазину «Магазин на Ринку» 1 600,00 грн Відкрити борг До боргів`

- held: each recorded once, marked as of the outage, the paper's time kept, its money in the period after the close (3): `payment true 400.00 3 01:28
refund true 2500.00 3 01:28`; Ірина Боржник owes 1600.00

# Part 5. The next evening: Оксана counts 2 900 again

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
1 2026-12-10 true 5000.00
2 2026-12-11 false 2900.00
```

MAIN's closes now: `SET
UPDATE 2
1 2026-12-10 true 5000.00
2 2026-12-11 false 2900.00`

**MAIN's closes after the next** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '3400ba09-607f-4fd8-9705-1a0dec8ee19e';
SQL
```

```
opening 5000.00, 2900.00 of 5000.00 (-2100.00), 2900.00 of 800.00 (2100.00)
```

**The closes' reasons** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(c.number || ': ' || r.reason, '; ' ORDER BY c.number), '-') FROM cash_close_reason r JOIN cash_close c ON c.id = r.close_id;
SQL
```

```
2: Повернення чи внесок під час збою; 3: Повернення чи внесок під час збою
```

Her close: `← Каса Підрахунок каси Магазин на Ринку · Оксана · 01:28 Спершу запишіть видане з каси Поки рахуєте, не продавайте. Спершу внесіть усе з паперу й перевірте, чи нічого не чекає на інших телефонах. Скільки готівки в касі зараз 1 2 3 4 5 6 7 8 9 , 0 Закрити касу ⟶ Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 800,00 грн Порахували 2 900,00 грн Надлишок 2 100,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину ⟶ (the field: 'Повернення чи внесок під час збою') ⟶ Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 800,00 грн Порахували 2 900,00 грн Надлишок 2 100,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Причина: «Повернення чи внесок під час збою» · Оксана Причину записано. Власник отримає повідомлення. Готово`

- held: the next close: «Мало бути 800,00 грн», «Порахували 2 900,00 грн», over by 2 100: the pair, −2 100 and +2 100 (`opening 5000.00, 2900.00 of 5000.00 (-2100.00), 2900.00 of 800.00 (2100.00)`), each «Повернення чи внесок під час збою» (`2: Повернення чи внесок під час збою; 3: Повернення чи внесок під час збою`)

The pages' console errors: {'oksana': ['Failed to load resource: the server responded with a status of 502 ()']}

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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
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
