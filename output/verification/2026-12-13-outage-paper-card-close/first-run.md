> **First run, kept as it was.** 5 of 6 checks held. The one that did not was the script's: the receipt begins the line with a capital, «Оплату провели під час збою, на терміналі не проводьте ще раз.», and the check looked for it in lower case. Everything it checked besides held: recorded once, never «Проведіть на терміналі», by card in the period after the close. The check was corrected and run again: [rehearsal.md](rehearsal.md).

# Rehearsal: a card sale and a transfer payment of an outage, typed from paper after the drawer's close

One server at main, `1a8a2bb`; started 2026-12-13 02:04:56 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.0 s)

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
2026-12-13 00:05:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=13087355-6a90-4906-9875-d3f3659d960b role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-585ccdb00e9e Creating 
 Container birka-kept-check-api-run-585ccdb00e9e Created 
2026-12-13 00:05:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=86f185c5-23b4-4041-ab18-b1bbbb508d1c role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-4fe3e346a50b Creating 
 Container birka-kept-check-api-run-4fe3e346a50b Created 
2026-12-13 00:05:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=05b7e6fc-5964-4cda-8312-89954148d418 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-9699b1be2696 Creating 
 Container birka-kept-check-api-run-9699b1be2696 Created 
2026-12-13 00:05:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=0060a6aa-a652-4981-bbb3-adcc219bc3e1 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-371b52e424c3 Creating 
 Container birka-kept-check-api-run-371b52e424c3 Created 
2026-12-13 00:05:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=50677951-5a3d-4148-b8ee-67b6c60263e8 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-8940442dc497 Creating 
 Container birka-kept-check-api-run-8940442dc497 Created 
2026-12-13 00:05:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=c0977f29-a05e-4ca1-a33e-6ce9b134e10e role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-114071518143 Creating 
 Container birka-kept-check-api-run-114071518143 Created 
2026-12-13 00:05:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=27dfa1ea-9a1c-4845-9fb6-8a059de2c7d6 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-eb6b80d2f42a Creating 
 Container birka-kept-check-api-run-eb6b80d2f42a Created 
2026-12-13 00:05:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=778180f9-b24b-47b0-a38d-bbb278843ab8 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
10157776-2eab-48d0-bf38-90c6a2276ac5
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

- held: Ірина Боржник owes 1500.00; 02:05 MAIN's first count, 1 000, a business day back

# Part 2. On paper during an outage at 01:50: «Лоран бежевий» M, 2 300, by card, charged on the terminal; Ірина Боржник pays 300 by transfer. Nothing typed yet.

# Part 3. Before typing the paper, Оксана closes the drawer, counting 1 000

**MAIN's closes after the first evening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '2a36c1a4-5b65-4204-b490-159b860cbc10';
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
true 2300.00 CARD 3 01:50
```

**The paper payment: its mark, sum, way, the paper's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT during_outage || ' ' || amount::text || ' ' || payment_method || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM credit_entry WHERE kind = 'PAYMENT' AND during_outage;
SQL
```

```
true 300.00 TRANSFER 01:50
```

It sent ['POST /api/v1/sales 201', 'POST /api/v1/credits/cec3d3d7-f9e7-4ab6-9183-ded6698db55f/payments 201']

The sale's receipt: `Продаж Замовлення Каса Ще Продаж записано Магазин на Ринку · Оксана Сьогодні ви продали 1 шт. Картка Продано під час збою · за папером 13.12, 01:50 Оплату провели під час збою, на терміналі не проводьте ще раз. 2 300,00 грн Лоран бежевий бежевий · M 1 × 2 300,00 грн Склад: Спільний склад Змінити спосіб оплати Помилилися з товаром чи ціною? Оформити повернення Новий продаж`

The payment, before the press: `рія · 1 Внесок з паперу Вношу внесок з паперу Сервер не відповідав Хто прийняв: не вказано Час з паперу Це було вчора Сума, грн Увесь залишок 1 500,00 грн 1 2 3 4 5 6 7 8 9 , 0 Сума, грн: 300 З паперу · Готівка З паперу · Картка З паперу · Переказ Хто прийняв: не вказано · за папером сьогодні, 01:50`; after: `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Внесок під час збою · за папером 13.12, 01:50 Уже взяли під час збою 300,00 грн Внесок 300,00 грн з паперу записано: переказом — отримано під час збою, звірте з папером. Залишок боргу 1 200,00 грн. Лоран шоколад шоколад × 1 Усього винні магазину «Магазин на Ринку» 1 200,00 грн Відкрити борг До боргів`

- DID NOT HOLD: the card sale recorded once, «оплату провели під час збою, на терміналі не проводьте ще раз», never «Проведіть на терміналі»; in the period after the close (`true 2300.00 CARD 3 01:50`)

> **Finding:** the card sale recorded once, «оплату провели під час збою, на терміналі не проводьте ще раз», never «Проведіть на терміналі»; in the period after the close (`true 2300.00 CARD 3 01:50`)


- held: the transfer recorded once, «отримано під час збою, звірте з папером» (`true 300.00 TRANSFER 01:50`); Ірина Боржник owes 1200.00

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
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '2a36c1a4-5b65-4204-b490-159b860cbc10';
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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the card sale recorded once, «оплату провели під час збою, на терміналі не проводьте ще раз», never «Проведіть на терміналі»; in the period after the close (`true 2300.00 CARD 3 01:50`)
