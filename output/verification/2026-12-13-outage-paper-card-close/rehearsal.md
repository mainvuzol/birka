# Rehearsal: a card sale and a transfer payment of an outage, typed from paper after the drawer's close

One server at main, `1a8a2bb`; started 2026-12-13 02:05:58 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Ірина Боржник's debt; MAIN's first count, a business day back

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.1 s)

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
2026-12-13 00:06:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=05409e58-c1a6-4355-8a61-dd184d64bfc6 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-0b0f53ae1bcc Creating 
 Container birka-kept-check-api-run-0b0f53ae1bcc Created 
2026-12-13 00:06:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=a8e6bc88-6307-4ed1-9129-4037291f7f20 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-6490280be379 Creating 
 Container birka-kept-check-api-run-6490280be379 Created 
2026-12-13 00:06:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=3362b48f-35bb-4a5d-b607-3fbb6df56c17 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-4e765af3557d Creating 
 Container birka-kept-check-api-run-4e765af3557d Created 
2026-12-13 00:06:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=33ee2c06-f539-40b9-b2e4-52f9788374c7 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-9fc32f98110e Creating 
 Container birka-kept-check-api-run-9fc32f98110e Created 
2026-12-13 00:06:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=848ad0d6-1d51-4487-90a4-4acaae7d1082 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e99511cefc25 Creating 
 Container birka-kept-check-api-run-e99511cefc25 Created 
2026-12-13 00:06:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=2448d88f-5176-414a-8e6a-e25314b54e98 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-29351f1b9aa1 Creating 
 Container birka-kept-check-api-run-29351f1b9aa1 Created 
2026-12-13 00:06:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=73dd4784-b259-459b-aa34-85a797afe071 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-6b91c8d13532 Creating 
 Container birka-kept-check-api-run-6b91c8d13532 Created 
2026-12-13 00:06:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=349a74a5-b498-4510-8f38-f5e3cfe6f074 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
a016c5d1-8d99-4016-8725-8e3e3708b226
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
1 2026-12-11 true 1000.00
```

The closes now: `SET
UPDATE 1
1 2026-12-11 true 1000.00`

- held: Ірина Боржник owes 1500.00; 02:06 MAIN's first count, 1 000, a business day back

# Part 2. On paper during an outage at 01:51: «Лоран бежевий» M, 2 300, by card, charged on the terminal; Ірина Боржник pays 300 by transfer. Nothing typed yet.

# Part 3. Before typing the paper, Оксана closes the drawer, counting 1 000

**MAIN's closes after the first evening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '7938aaad-d9c1-415e-9a25-c71c5eab949a';
SQL
```

```
opening 1000.00, 1000.00 of 1000.00 (0.00)
```

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

Through the API: {"number": 2, "business_day": "2026-12-12", "expected": "1000.00", "counted": "1000.00", "difference": "0.00", "card": {"came_in": "0.00", "went_out": "0.00", "corrected": "0.00", "net": "0.00"}, "transfer": {"came_in": "0.00", "went_out": "0.00", "corrected": "0.00", "net": "0.00"}, "reason_required": false}

- held: the close before the paper: «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком терміналу 0,00 грн», «Переказ 0,00 грн»; nothing asked (`opening 1000.00, 1000.00 of 1000.00 (0.00)`) — the terminal's slip has 2 300

# Part 4. Оксана types the paper: the card sale, then the transfer

**The paper sale: its mark, sum, way, period, the paper's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT during_outage || ' ' || total::text || ' ' || payment_method || ' ' || drawer_period || ' ' || to_char(outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM sale WHERE during_outage;
SQL
```

```
true 2300.00 CARD 3 01:51
```

**The paper payment: its mark, sum, way, the paper's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT during_outage || ' ' || amount::text || ' ' || payment_method || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM credit_entry WHERE kind = 'PAYMENT' AND during_outage;
SQL
```

```
true 300.00 TRANSFER 01:51
```

It sent ['POST /api/v1/sales 201', 'POST /api/v1/credits/7afcda57-a429-4eb9-8981-5bf16bd8e3fd/payments 201']

The sale's receipt: `Продаж Замовлення Каса Ще Продаж записано Магазин на Ринку · Оксана Сьогодні ви продали 1 шт. Картка Продано під час збою · за папером 13.12, 01:51 Оплату провели під час збою, на терміналі не проводьте ще раз. 2 300,00 грн Лоран бежевий бежевий · M 1 × 2 300,00 грн Склад: Спільний склад Змінити спосіб оплати Помилилися з товаром чи ціною? Оформити повернення Новий продаж`

The payment, before the press: `рія · 1 Внесок з паперу Вношу внесок з паперу Сервер не відповідав Хто прийняв: не вказано Час з паперу Це було вчора Сума, грн Увесь залишок 1 500,00 грн 1 2 3 4 5 6 7 8 9 , 0 Сума, грн: 300 З паперу · Готівка З паперу · Картка З паперу · Переказ Хто прийняв: не вказано · за папером сьогодні, 01:51`; after: `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Внесок під час збою · за папером 13.12, 01:51 Уже взяли під час збою 300,00 грн Внесок 300,00 грн з паперу записано: переказом — отримано під час збою, звірте з папером. Залишок боргу 1 200,00 грн. Лоран шоколад шоколад × 1 Усього винні магазину «Магазин на Ринку» 1 200,00 грн Відкрити борг До боргів`

- held: the card sale recorded once, «оплату провели під час збою, на терміналі не проводьте ще раз», never «Проведіть на терміналі»; in the period after the close (`true 2300.00 CARD 3 01:51`)

- held: the transfer recorded once, «отримано під час збою, звірте з папером» (`true 300.00 TRANSFER 01:51`); Ірина Боржник owes 1200.00

# Part 5. The next evening: Оксана counts 1 000 again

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
1 2026-12-10 true 1000.00
2 2026-12-11 false 1000.00
```

MAIN's closes now: `SET
UPDATE 2
1 2026-12-10 true 1000.00
2 2026-12-11 false 1000.00`

**MAIN's closes after the next evening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '7938aaad-d9c1-415e-9a25-c71c5eab949a';
SQL
```

```
opening 1000.00, 1000.00 of 1000.00 (0.00), 1000.00 of 1000.00 (0.00)
```

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 2 300,00 грн Переказ 300,00 грн Готово`

Through the API: {"number": 3, "business_day": "2026-12-12", "expected": "1000.00", "counted": "1000.00", "difference": "0.00", "card": {"came_in": "2300.00", "went_out": "0.00", "corrected": "0.00", "net": "2300.00"}, "transfer": {"came_in": "300.00", "went_out": "0.00", "corrected": "0.00", "net": "300.00"}, "reason_required": false}

- held: the next close: «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком терміналу 2 300,00 грн», «Переказ 300,00 грн»; nothing asked (`opening 1000.00, 1000.00 of 1000.00 (0.00), 1000.00 of 1000.00 (0.00)`) — that day's slip has none of it

The pages' console errors: {'oksana': [], 'owner': []}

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
