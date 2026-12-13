# Rehearsal: a payment of two days back fixed today by a manager choosing «Інший день»

One server at main, `1a8a2bb`; started 2026-12-13 02:38:28 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.0 s)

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
2026-12-13 00:38:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=e8547b65-62d0-4a8f-873b-2534c86634c2 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-1de9520e6458 Creating 
 Container birka-kept-check-api-run-1de9520e6458 Created 
2026-12-13 00:38:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=41192480-8704-4b8e-adec-a64d132076bb role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-eae092c3595a Creating 
 Container birka-kept-check-api-run-eae092c3595a Created 
2026-12-13 00:38:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=a2b9abb6-f7cc-4892-94d8-ff74dc748dcf role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-6d68147d5303 Creating 
 Container birka-kept-check-api-run-6d68147d5303 Created 
2026-12-13 00:38:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=236bd11b-0550-4759-a568-0b1a03d1012e role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-7bec16b9436c Creating 
 Container birka-kept-check-api-run-7bec16b9436c Created 
2026-12-13 00:38:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=60c8123d-44e0-4097-9ed4-d76f39a55c70 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-5bacdf4c28aa Creating 
 Container birka-kept-check-api-run-5bacdf4c28aa Created 
2026-12-13 00:38:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=01f81830-6a50-4bd2-a49d-8fe2162565df role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-d6f2bd389b51 Creating 
 Container birka-kept-check-api-run-d6f2bd389b51 Created 
2026-12-13 00:38:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=9b8019b0-98d1-4d21-97fd-9d6cfefdd25d role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-85df1e10cfed Creating 
 Container birka-kept-check-api-run-85df1e10cfed Created 
2026-12-13 00:38:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=6aa7a628-87ea-4fb6-82eb-b2c87dfa6bf3 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
40005334-8284-4ed8-bdfe-ccac3e66bf4f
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

- held: 02:38 MAIN's first count, 1 000, a business day back

# Part 2. Ірина Боржник pays 300 in cash; Оксана taps «Картка»; she closes counting 1 300

**MAIN's close, its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM cash_close WHERE store_id = 'bb456eea-539d-4744-b53f-75384efd03c1' AND NOT is_opening;
SQL
```

```
b7af7a6a-c868-4b6b-90a0-cfd7f15abec2
```

- held: the payment by «Картка» recorded once; the close: «Надлишок 300,00 грн», the reason written

# Part 3. Staged: the payment two calendar days back, the closes two business days back

**Staged: Ірина's payment of 300 moved two calendar days back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE credit_entry SET created_at = created_at - interval '2 days' WHERE kind = 'PAYMENT' AND credit_id = '9f283e22-ce3c-4a94-b2a5-82cc141ecc1a' AND amount = 300;
SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') FROM credit_entry WHERE kind = 'PAYMENT' AND credit_id = '9f283e22-ce3c-4a94-b2a5-82cc141ecc1a' AND amount = 300;
SQL
```

```
SET
UPDATE 1
2026-12-11 02:38
```

**Staged: the closes moved one business day back** — held (exit 0, 0.1 s)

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
2 2026-12-11 false 1300.00
```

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
1 2026-12-09 true 1000.00
2 2026-12-10 false 1300.00
```

**The close's business day now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT business_day FROM cash_close WHERE id = 'b7af7a6a-c868-4b6b-90a0-cfd7f15abec2';
SQL
```

```
2026-12-10
```

The payment now: `2026-12-11 02:38`; the closes: `SET
UPDATE 2
1 2026-12-09 true 1000.00
2 2026-12-10 false 1300.00`

- held: the payment taken 2026-12-11 02:38, the close of the business day 2026-12-10

# Part 4. Лариса, a manager of MAIN: «Змінити спосіб оплати», «Інший день», 2026-12-10, the payment, «Готівка»

**The correction: from and to, the close it explains, by whom** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || coalesce(c.explains_close_id::text, 'explains nothing') || ' ' || u.display_name FROM payment_correction c JOIN app_user u ON u.id = c.actor_user_id;
SQL
```

```
CARD CASH 300.00 b7af7a6a-c868-4b6b-90a0-cfd7f15abec2 Лариса
```

The day's operations: `Внесок · 02:38 · Оксана
300,00 грн
Лоран шоколад шоколад × 1 · закриття 10.12
Картка`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Лариса Внесок · 02:38 · Лоран шоколад шоколад × 1 · Оксана 300,00 грн Зараз: Картка Пояснить різницю закриття 10.12 Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Лариса Каса відкрита · останнє закриття 11.12, 02:38 · Оксана Спосіб оплати змінено: Картка → Готівка. Пояснює різницю закриття 10.12. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закр`

The close through the API: explained 300.00, unexplained 0.00, explanations [{'kind': 'CORRECTION', 'by': 'Лариса'}]

- held: «Інший день», 2026-12-10 on the calendar: the payment listed, with that day's close

- held: its card says «Зараз: Картка», «Пояснить різницю закриття 10.12»; recorded once, by Лариса, explaining that close (`CARD CASH 300.00 b7af7a6a-c868-4b6b-90a0-cfd7f15abec2 Лариса`), nothing left unexplained

The pages' console errors: {'oksana': [], 'larysa': []}

**Removed** — ran (exit 0, 1.3 s)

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
