> **The first run, kept as it ran.** Its one check that did not hold was the script's: order C was collected through the API, Галина's 1 000 in cash, before Оксана's first count, so that money belongs to the first count's period (`period_sums` by the close's number) and was in the 300 counted, as a real drawer's would be. The close rightly expected 300. The rerun collects C after the first count ([rehearsal.md](rehearsal.md)).

# Rehearsal: «Клієнт забрав» by card, transfer and advance transfer, and in parts by a buyer who already owes

One server at main, `80c8430`; started 2026-12-12 11:11:36 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `80c8430`, and used; MAIN's first count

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

**Install step 3, the images, at `80c8430`** — held (exit 0, 7.5 s)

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

**Install step 4 and 8's directory, at `80c8430`** — held (exit 0, 10.6 s)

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
80c8430
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `80c8430`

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
2026-12-12 09:12:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=04e2dbb7-519f-4229-9e67-5cf1015d0492 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-cdc8a01ac8bc Creating 
 Container birka-kept-check-api-run-cdc8a01ac8bc Created 
2026-12-12 09:12:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=f5ee1506-5aa5-4ba4-bde3-854161156040 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-9e77673263ff Creating 
 Container birka-kept-check-api-run-9e77673263ff Created 
2026-12-12 09:12:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=3c08351d-d150-4aaa-beba-564100a1ecaf role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-a41c19b9f101 Creating 
 Container birka-kept-check-api-run-a41c19b9f101 Created 
2026-12-12 09:12:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=8f164e05-0261-4610-8704-03e909e63c3f role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-72b27147f871 Creating 
 Container birka-kept-check-api-run-72b27147f871 Created 
2026-12-12 09:12:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=ff4b9943-4a00-49fa-b74c-dc8d5b67d4e5 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-3f80656ea55b Creating 
 Container birka-kept-check-api-run-3f80656ea55b Created 
2026-12-12 09:12:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=d2d9fc7e-8081-4628-ae7f-b1ec9a2a842d role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-fa07a017d510 Creating 
 Container birka-kept-check-api-run-fa07a017d510 Created 
2026-12-12 09:12:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=656d800b-bc98-4df9-8d31-fe5d5327cff4 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-1618838ece86 Creating 
 Container birka-kept-check-api-run-1618838ece86 Created 
2026-12-12 09:12:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=4b55f719-e5aa-4562-b971-3962cdcddc10 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
6a70887c-0b5c-4a21-b45e-e2fe62844694
```

Used through the API: three models; deliveries into «Спільний склад»; five orders of MAIN by «Нова пошта», all sent and arrived: C, Лоран бежевий XL, 1 900; D, Марсель 48, 2 300; E, Марсель 50, 2 100; F, Лоран шоколад L, 1 700; G, Лоран бежевий M, 1 500. Order C collected through the API in parts, Галина, 1 000 now in cash: COLLECTED.

«Покупці» of MAIN, as the owner reads them: [('Галина', '900.00', 1)]

- held: Галина owes MAIN 900, one debt; orders D, E, F and G arrived

- held: 11:12 MAIN's first count: 300, by Оксана

**Staged: the first count moved one business day back (the one thing staged)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT business_day || ' ' || is_opening || ' ' || counted FROM cash_close;
SQL
```

```
SET
UPDATE 1
2026-12-11 true 300.00
```

MAIN's first count now: `SET
UPDATE 1
2026-12-11 true 300.00`

# Case A. Ніна's «Картка» on D and «Переказ» on E; Оксана's «Переказ наперед» on F

**The order's sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.payment_method || '|' || s.total FROM sale s JOIN customer_order o ON o.sale_id = s.id WHERE o.id = '03533b81-5193-47f7-9050-1152f0a232f3';
SQL
```

```
CARD|2300.00
```

**The order's sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.payment_method || '|' || s.total FROM sale s JOIN customer_order o ON o.sale_id = s.id WHERE o.id = 'a32fb2b8-2225-4a73-aa3e-8848b52cd183';
SQL
```

```
TRANSFER|2100.00
```

**The order's sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.payment_method || '|' || s.total FROM sale s JOIN customer_order o ON o.sale_id = s.id WHERE o.id = '7cd76dbf-0164-48ac-9589-755c6c54051e';
SQL
```

```
PREPAID_TRANSFER|1700.00
```

The sheets answered: {'D': True, 'E': True, 'F': True}

The orders' sales: {'D': 'CARD|2300.00', 'E': 'TRANSFER|2100.00', 'F': 'PREPAID_TRANSFER|1700.00'}

«Покупці» of MAIN: [('Галина', '900.00', 1)]

- held: each recorded with its way: D 2 300 by card, E 2 100 by transfer, F 1 700 by advance transfer; all three collected

- held: «Покупці» as before: Галина owes 900, one debt; none of the three there

# Case B. Оксана's «Клієнт забрав» on G in parts: Галина, her number, 500 now, «Картка»

**The order's sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.payment_method || '|' || s.total FROM sale s JOIN customer_order o ON o.sale_id = s.id WHERE o.id = '4c2a1cbc-f1c5-4b9d-8a64-fb5e541416cd';
SQL
```

```
CARD|1500.00
```

The sheet, her number typed: `За номером уже винні 900,00 грн`

The sheet answered: True

Order G's sale: `CARD|1500.00`

«Покупці» of MAIN: [('Галина', '1900.00', 2)]

- held: the sheet said what her number already owes: «За номером уже винні 900,00 грн»

- held: order G collected, 1 500, its part now by card; «Покупці»: Галина owes 900 + 1 000 = 1 900, two debts, one row

# The drawer. Оксана closes MAIN's: 300 + 1 000 = 1 300 counted

Оксана's page: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 300,00 грн Порахували 1 300,00 грн Надлишок 1 000,00 грн Картка звірте з чеком терміналу 2 800,00 грн Переказ 2 100,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

MAIN's close as the owner reads it: counted 1300.00, expected 300.00, difference 1000.00; card {'came_in': '2800.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '2800.00'}; transfer {'came_in': '2100.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '2100.00'}; advance transfer 1700.00; on delivery 0.00

- DID NOT HOLD: MAIN's close: 1 300 expected — the first count's 300 and Галина's 1 000 in cash — 1 300 counted, nothing short or over, no reason asked

> **Finding:** MAIN's close: 1 300 expected — the first count's 300 and Галина's 1 000 in cash — 1 300 counted, nothing short or over, no reason asked


- held: beside it, not counted: card 2 800 (D's 2 300 and G's 500 now), transfer 2 100, advance transfer 1 700

The pages' console errors: {'nina': [], 'oksana': []}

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
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- MAIN's close: 1 300 expected — the first count's 300 and Галина's 1 000 in cash — 1 300 counted, nothing short or over, no reason asked
