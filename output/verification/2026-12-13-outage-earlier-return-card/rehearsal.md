# Rehearsal: a sale and its return of the evening before from paper, and a payment from paper by card

One server at main, `1a8a2bb`; started 2026-12-13 01:44:30 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Ірина Боржник's debt; «Звіт» of 12.12 and 13.12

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
2026-12-12 23:44:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=ebe00937-2452-49d7-b70b-ac73a73015dc role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-09dcc47f5d45 Creating 
 Container birka-kept-check-api-run-09dcc47f5d45 Created 
2026-12-12 23:44:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=c3899121-9ff1-4a58-828b-fb9af458ed36 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-f32834370a78 Creating 
 Container birka-kept-check-api-run-f32834370a78 Created 
2026-12-12 23:44:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=d207f938-55b0-4cf2-a956-93ce9c1bc73f role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-7fbf582d3c77 Creating 
 Container birka-kept-check-api-run-7fbf582d3c77 Created 
2026-12-12 23:44:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=8ccaf0b6-8765-40fe-9dda-3a1620a94ddf role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-be41a41b0625 Creating 
 Container birka-kept-check-api-run-be41a41b0625 Created 
2026-12-12 23:44:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=7837dd1d-132d-4638-b345-0491facbfcca role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-7bff8aa48d77 Creating 
 Container birka-kept-check-api-run-7bff8aa48d77 Created 
2026-12-12 23:44:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=a247922d-b2e8-44e6-a6fc-1dcda19b6d08 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-bd2155114ef9 Creating 
 Container birka-kept-check-api-run-bd2155114ef9 Created 
2026-12-12 23:44:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=377e9d18-f3ce-4d27-b18b-4915dba31bcd role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-66e061e06c6b Creating 
 Container birka-kept-check-api-run-66e061e06c6b Created 
2026-12-12 23:44:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=c89626c8-b389-4ea8-bf5a-8447677ec959 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
2fe334c8-4ef5-4225-8d8e-6feee9f42555
```

MAIN's report before: {"2026-12-12": {"sales": 0, "sold": "0.00", "returns": 0, "returned": "0.00", "paid_in_full": "0.00", "debt_payments": "0.00", "paid_back": "0.00", "money": "0.00"}, "2026-12-13": {"sales": 1, "sold": "2000.00", "returns": 0, "returned": "0.00", "paid_in_full": "0.00", "debt_payments": "500.00", "paid_back": "0.00", "money": "500.00"}}

- held: 01:44: nothing at MAIN yesterday; today the credit sale alone; Ірина Боржник owes 1500.00

# Part 2. Оксана types from paper a sale of 12.12 19:00, then its return of 20:30

**The return: its mark, sum, the day typed and the paper's day and time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT during_outage || ' ' || total_amount::text || ' ' || to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM') || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') FROM refund;
SQL
```

```
true 1800.00 13.12 12.12 20:30
```

It sent ['POST /api/v1/sales 201', 'POST /api/v1/sales/7071dcb7-594d-455b-a358-a83c7b35d850/refunds 201']; the return says `Продаж Замовлення Каса Ще Повернення записано Магазин на Ринку · Оксана Повернено під час збою · за папером 12.12, 20:30 Уже повернули під час збою 1 800,00 грн 1 800,00 грн готівкою повернули під час збою — вдруге не повертайте. Лоран бежевий бежевий · M × 1 Цілі: 1 шт. — на склад, з якого продали. Помилилися з поверненням? Продайте ці речі знову на касі. Ще повернення Новий продаж`

- held: the sale and its return each recorded once; the return says «Повернено під час збою … за папером 12.12, 20:30»; the database: typed 13.12, the paper's 12.12 20:30 beside it (`true 1800.00 13.12 12.12 20:30`)

# Part 3. Оксана types from paper Ірина Боржник's payment of 12.12 20:45, 300, by card

**The payment: its mark, sum, way, the day typed and the paper's day and time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT during_outage || ' ' || amount::text || ' ' || payment_method || ' ' || to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM') || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') FROM credit_entry WHERE kind = 'PAYMENT' AND during_outage;
SQL
```

```
true 300.00 CARD 13.12 12.12 20:45
```

It sent ['POST /api/v1/credits/6e013ce1-e1e0-407b-8d07-ed5036338dfe/payments 201']; the payment says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Внесок під час збою · за папером 12.12, 20:45 Уже взяли під час збою 300,00 грн Внесок 300,00 грн з паперу записано: карткою — оплату провели під час збою, на терміналі не проводьте ще раз. Залишок боргу 1 200,00 грн. Лоран шоколад шоколад × 1 Усього винні магазину «Магазин на Ринку» 1 200,00 грн Відкрити борг До боргів`

- held: recorded once; the page says «Уже взяли під час збою», nothing of the terminal; the database: by card, typed 13.12, the paper's 12.12 20:45 (`true 300.00 CARD 13.12 12.12 20:45`); Ірина Боржник owes 1200.00

# Part 4. The reports after

MAIN's report after: {"2026-12-12": {"sales": 0, "sold": "0.00", "returns": 0, "returned": "0.00", "paid_in_full": "0.00", "debt_payments": "0.00", "paid_back": "0.00", "money": "0.00"}, "2026-12-13": {"sales": 2, "sold": "3800.00", "returns": 1, "returned": "1800.00", "paid_in_full": "1800.00", "debt_payments": "800.00", "paid_back": "1800.00", "money": "800.00"}}

- held: 12.12's report as it was; 13.12's holds the paper sale and its return, 1 800, and the payment beside the 500 paid at the credit sale, 800

# Part 5. On the owner's page: «Гроші» › «Звіт про продажі» › «Продажі й повернення»

The report: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Сьогодні · 13.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» Усі разом ПРОДАЖІ Продажі 3 800,00 2 · 2 шт. 0,00 0 · 0 шт. 3 800,00 2 · 2 шт. Повернення −1 800,00 1 · 1 шт. 0,00 0 · 0 шт. −1 800,00 1 · 1 шт. З урахуванням повернень 2 000,00 0,00 2 000,00 ГРОШІ Оплачено одразу повністю 1 800,00 0,00 1 800,00 Внески за борг 800,00 0,00 800,00 Віддано при поверненнях −1 800,00 0,00 −1 800,00 Разом 800,00 0,00 800,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 500,00 0,00 500,00 Картка 300,00 0,00 300,00 Переказ 0,00 0,00 0,00 Моделі Продажі й повернення Як рахуємо`

Its «Продажі й повернення»: `13.12
Повернення
−1 800,00 грн
01:45 · Оксана · Лоран бежевий бежевий, M × 1
віддано 1 800,00 грн готівкою · «Магазин на Ринку»
Повернено під час збою · за папером 12.12, 20:30 · внесено: Оксана
−1 800,00 грн
13.12
Продаж
1 800,00 грн
01:44 · Оксана · Лоран бежевий бежевий, M × 1
оплачено повністю готівкою · «Магазин на Ринку»
Продано під час збою · за папером 12.12, 19:00 · внесено: Оксана
1 800,00 грн
13.12
Продаж
2 000,00 грн
01:44 · Власниця · Лоран шоколад шоколад, L × 1
частинами, внесено 500,00 грн готівкою · «Магазин на Ринку»
2 000,00 грн`

- held: today's list on the owner's page: the return «Повернено під час збою · за папером 12.12, 20:30 · внесено: Оксана», and its sale with the paper's 19:00

The pages' console errors: {'oksana': [], 'owner': []}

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
