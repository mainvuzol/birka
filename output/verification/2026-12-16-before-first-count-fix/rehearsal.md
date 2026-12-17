# Rehearsal: a payment of a day before the store's first count, fixed by a manager choosing that day on «Інший день»

One server at main, `c5f0aa7`; started 2026-12-16 22:00:31 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `c5f0aa7`; Ірина Боржник's debt; before any count, 300 in cash marked «Картка»; then MAIN's first count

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

**Install step 3, the images, at `c5f0aa7`** — held (exit 0, 1.4 s)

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

**Install step 4 and 8's directory, at `c5f0aa7`** — held (exit 0, 10.3 s)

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
c5f0aa7
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `c5f0aa7`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.7 s)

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
2026-12-16 20:00:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=5bc11ad3-3257-400a-8823-359b0e825baa role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-0c851f96f6a4 Creating 
 Container birka-kept-check-api-run-0c851f96f6a4 Created 
2026-12-16 20:00:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=3b5884cc-2d69-4fb6-ab57-3463aa15c87a role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-aaff2cdcd381 Creating 
 Container birka-kept-check-api-run-aaff2cdcd381 Created 
2026-12-16 20:00:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=0296abd8-54b5-414c-a8d0-b222bd430bb8 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-1aff69090243 Creating 
 Container birka-kept-check-api-run-1aff69090243 Created 
2026-12-16 20:00:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=03753c3f-a20a-41f6-9a0d-27e0202ef310 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-4b1a1655692c Creating 
 Container birka-kept-check-api-run-4b1a1655692c Created 
2026-12-16 20:00:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=d2e095f3-99bd-4bf0-8fb9-bc935727eb86 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-8c275088de94 Creating 
 Container birka-kept-check-api-run-8c275088de94 Created 
2026-12-16 20:00:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=031326a5-6862-4e28-8c98-2aae7af82345 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-cedaebc5391b Creating 
 Container birka-kept-check-api-run-cedaebc5391b Created 
2026-12-16 20:00:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=2dcb72c0-1fd1-4b8d-9035-773791d64e4b role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-6efffcf32b8d Creating 
 Container birka-kept-check-api-run-6efffcf32b8d Created 
2026-12-16 20:00:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=e85fc87d-a4cf-4760-9bd2-70f765a8f0ca role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
ebc203f4-697e-476b-906f-ae0a2437f54b
```

**Ірина's payments: way and drawer period** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(e.amount::text || ' ' || e.payment_method::text || ' period ' || e.drawer_period, ', ' ORDER BY e.created_at) FROM credit_entry e WHERE e.credit_id = '4d3d2cc9-a2d0-4b1a-bd7e-a9ba8fb41881' AND e.kind = 'PAYMENT';
SQL
```

```
500.00 CASH period 1, 300.00 CARD period 1
```

**MAIN's closes: id, number, opening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id || ' ' || number || ' ' || is_opening FROM cash_close WHERE store_id = '9f7dfd42-cded-47d0-adb2-34408ef3b0aa';
SQL
```

```
97b56e13-e716-4879-b754-c72b87b37124 1 true
```

It sent ['POST /api/v1/credits/4d3d2cc9-a2d0-4b1a-bd7e-a9ba8fb41881/payments 201']

The first count: `Продаж Замовлення Каса Ще Перший підрахунок записано Магазин на Ринку · Оксана · закриття 16.12 Порахували 1 000,00 грн З цієї суми почнемо наступного разу. Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн Готово`

Her payments: `500.00 CASH period 1, 300.00 CARD period 1`; MAIN's closes: `97b56e13-e716-4879-b754-c72b87b37124 1 true`

- held: before any count, the payment by «Картка» recorded once; MAIN's first count, 1 000, is close № 1, and both her payments are in its period (`500.00 CASH period 1, 300.00 CARD period 1`)

# Part 2. Staged: the payment two calendar days back, the first count one business day back

**Staged: Ірина's payment of 300 moved two calendar days back; its drawer's day** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE credit_entry SET created_at = created_at - interval '2 days' WHERE kind = 'PAYMENT' AND credit_id = '4d3d2cc9-a2d0-4b1a-bd7e-a9ba8fb41881' AND amount = 300;
SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || ((created_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date FROM credit_entry WHERE kind = 'PAYMENT' AND credit_id = '4d3d2cc9-a2d0-4b1a-bd7e-a9ba8fb41881' AND amount = 300;
SQL
```

```
SET
UPDATE 1
2026-12-14 22:00 2026-12-14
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
1 2026-12-15 true 1000.00
```

**The first count's business day now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT business_day FROM cash_close WHERE id = '97b56e13-e716-4879-b754-c72b87b37124';
SQL
```

```
2026-12-15
```

The payment now: `2026-12-14 22:00`, the drawer's day 2026-12-14; the closes: `SET
UPDATE 1
1 2026-12-15 true 1000.00`

- held: the payment taken 2026-12-14 22:00, the drawer's day 2026-12-14: a day before the first count's 2026-12-15

# Part 3. Лариса, a manager of MAIN: «Змінити спосіб оплати», «Інший день», 2026-12-14, the payment, «Готівка»; the first count read after

**The correction: from and to, the close it explains, by whom** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || coalesce(c.explains_close_id::text, 'explains nothing') || ' ' || u.display_name FROM payment_correction c JOIN app_user u ON u.id = c.actor_user_id;
SQL
```

```
CARD CASH 300.00 97b56e13-e716-4879-b754-c72b87b37124 Лариса
```

The day's operations: `Внесок · 22:00 · Оксана
300,00 грн
Лоран шоколад шоколад × 1 · закриття 15.12
Картка`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Лариса Внесок · 22:00 · Лоран шоколад шоколад × 1 · Оксана 300,00 грн Зараз: Картка Пояснить різницю закриття 15.12 Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Лариса Каса відкрита · останнє закриття 15.12, 22:01 · Оксана Спосіб оплати змінено: Картка → Готівка. Пояснює різницю закриття 15.12. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закр`

The correction: `CARD CASH 300.00 97b56e13-e716-4879-b754-c72b87b37124 Лариса`

- held: «Інший день», 2026-12-14 on the calendar: the payment listed, in the first count's period («закриття 15.12»), and a manager may change it

- held: «Готівка»: recorded once, by Лариса, naming the first count, the close of its period (`CARD CASH 300.00 97b56e13-e716-4879-b754-c72b87b37124 Лариса`)

The first count through the API: {"opening": true, "business_day": "2026-12-15", "counted": "1000.00", "expected": null, "difference": null, "explained": "300.00", "unexplained": null, "explanations": [{"kind": "CORRECTION", "by": "Лариса", "cash": "300.00"}]}

«Закриття · Магазин на Ринку»: `15.12 · Оксана
Перший підрахунок
22:01 · порахували 1 000,00`

The first count opened: `Сьогодні Продаж Замовлення Гроші Ще ← Закриття Перший підрахунок 15.12 Магазин на Ринку · 22:01 · Оксана Порахували 1 000,00 грн Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн 22:01 Виправлення способу оплати Картка → Готівка Лариса +300,00 грн`

- held: the first count still has no expected sum and no difference, nothing left unexplained: 1 000 counted

# Part 4. Оксана closes MAIN's drawer counting 1 000; today's report and the payment's day's, through the API

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 16.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: today's close: «Мало бути 1 000,00 грн», the first count's, «Збіглося до копійки»: the fix moved no expected cash

Today's report at MAIN, by way: {'CASH': {'came_in': '500.00', 'corrected': '300.00'}, 'CARD': {'came_in': '0.00', 'corrected': '-300.00'}, 'TRANSFER': {'came_in': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'corrected': '0.00'}}

The report of 2026-12-14, the payment's calendar day, at MAIN: {'CASH': {'came_in': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '300.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'corrected': '0.00'}}

- held: today's report: the correction's 300, into cash and out of card; the payment's day keeps it by card, unchanged

The pages' console errors: {'oksana': [], 'larysa': []}

**Removed** — ran (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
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
 Network birka-kept-check_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
