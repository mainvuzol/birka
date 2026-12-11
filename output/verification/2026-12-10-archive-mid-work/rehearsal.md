# Rehearsal: the second store archived with a stocktake open and borrowed goods sold, not marked sold

One server at main, `2e5978d`; started 2026-12-10 20:34:07 EET. Compose project `birka-restore-check`, Caddy on loopback 58180/58543; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. Through the API, as the phones send it.

# Part 1. Installed at main, `2e5978d`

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

**Install steps 3, 4 and 8's directory, at `2e5978d`** — held (exit 0, 11.7 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready; echo
```

```
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-backup-watch-1 Starting 
 Container birka-restore-check-api-1 Starting 
 Container birka-restore-check-web-1 Started 
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-web-1 Exited 
 Container birka-restore-check-caddy-1 Starting 
 Container birka-restore-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58543 
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
2e5978d
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `2e5978d` on schema `0041`

**Install steps 6 and 7: the owner and the places, the second store's own warehouse; Лариса, a manager of MAIN; Ліна, a manager of SECOND; Тетяна, a seller of SECOND** — held (exit 0, 3.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role MANAGER --name "Лариса"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 \
  --store SECOND --role MANAGER --name "Ліна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000403 \
  --store SECOND --role SELLER --name "Тетяна"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-4e5b7d2a2c64 Creating 
 Container birka-restore-check-api-run-4e5b7d2a2c64 Created 
seed complete for organization ba5a0244-1468-4c71-942b-102c603157d8
 Container birka-restore-check-api-run-cd94c8e11a2d Creating 
 Container birka-restore-check-api-run-cd94c8e11a2d Created 
2026-12-10 18:34:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=5dedbf71-d426-47db-a1a9-e3e9b7ea1386 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-restore-check-api-run-cc35718139ec Creating 
 Container birka-restore-check-api-run-cc35718139ec Created 
2026-12-10 18:34:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=38349bc0-98ff-4b95-8fdb-76ac76d4c697 role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-restore-check-api-run-a2ce706d4d96 Creating 
 Container birka-restore-check-api-run-a2ce706d4d96 Created 
2026-12-10 18:34:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=fc975c91-5d50-499a-a71b-c77892b7e3ef role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-restore-check-api-run-d26fde17aac3 Creating 
 Container birka-restore-check-api-run-d26fde17aac3 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

- held: Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, into SECOND's own warehouse (201)

«Позичене» of SECOND, as the owner reads it: [{'stock_lot_id': '730fd600-5634-4ff6-965b-45b08a3be7cb', 'acquisition_type': 'BORROWED', 'supplier': {'id': '8ecd1ff2-625d-43c2-8d19-6cd774440ec5', 'name': 'Сусідня крамниця', 'phone': '0671234569'}, 'location_id': '9093608b-496c-459f-a153-989e3f72a09e', 'location_name': 'Власний склад другого магазину', 'product_variant_id': '5e8e9157-7df8-4ce8-b25a-a7007e6077d6', 'held_as_variant_id': '5e8e9157-7df8-4ce8-b25a-a7007e6077d6', 'size_id': '6782db62-153d-4441-87cf-dd569c784d8c', 'display_name': 'Марсель чорний чорний', 'size': '52', 'unit_cost': '2000.00', 'currency_code': 'UAH', 'received': 2, 'sold': 0, 'returned': 0, 'on_hand': 2, 'at': '2026-12-10T18:34:25.023015Z'}]

- held: Тетяна sells both at the till, 2 600 each; SECOND's own warehouse is empty; «Позичене» holds the lot, nobody has marked them sold

On hand in the shared warehouse: {'Марсель чорний чорний 48': 4, 'Марсель чорний чорний 50': 4}

# Part 2. Ліна starts a stocktake of the shared warehouse through SECOND, counts one position

- held: the stocktake started (201), Марсель 48 counted, 4 as on hand (201); open

# Part 3. The owner archives SECOND

The archive's answer: ARCHIVED

- held: SECOND is archived: its own warehouse is empty and no order is open; neither the open stocktake nor the borrowed goods sold and not marked sold keep it (`_leftovers` names neither)

# Case E. The stocktake left open, from MAIN

The shared warehouse's stocktakes through MAIN, as the owner reads them: 200 {"items":[{"id":"ee230d3b-097c-4863-a94d-996f99843712","location_id":"bab65f5f-a2fa-4232-a6e3-fc397746ca31","location_name":"Спільний склад","store_id":"03906208-2bca-49bb-990a-e648d724e2a6","started_by":"Ліна","started_at":"2026-12-10T18:34:25.096543Z","finished_by":null,"finished_at":null,"sums":{"counted_positions":1,"unchecked_positions":1,"shortage_units":0,"shortage_positions":0,"surplus_uni

Лариса starts a stocktake of the shared warehouse through MAIN: 200 {"id":"ee230d3b-097c-4863-a94d-996f99843712","location_id":"bab65f5f-a2fa-4232-a6e3-fc397746ca31","location_name":"Спільний склад","store_id":"03906208-2bca-49bb-990a-e648d724e2a6","started_by":"Ліна","started_at":"2026-12-10T18:34:25.096543Z","finished_by":null,"finished_at":null,"sums":{"counted_positions":1,"unchecked_positions":1,"shortage_units":0,"shortage_positions":0,"surplus_units":0,"sur

Лариса counts Марсель 50, 3 against 4: 201 {"id":"c6fff96f-ec01-4122-b6da-27fb37f23a5f","stocktake_id":"ee230d3b-097c-4863-a94d-996f99843712","product_variant_id":"5e8e9157-7df8-4ce8-b25a-a7007e6077d6","size_id":"2a08cd5e-a39f-44e0-8fc5-5fee8f8e4ee5","counted_quantity":3,"quantity_before":4,"quantity_delta":-1,"counted_at":"2026-12-10T18:34:25.145637Z"}

and finishes it: 200 {"id":"ee230d3b-097c-4863-a94d-996f99843712","location_id":"bab65f5f-a2fa-4232-a6e3-fc397746ca31","location_name":"Спільний склад","store_id":"03906208-2bca-49bb-990a-e648d724e2a6","started_by":"Ліна","started_at":"2026-12-10T18:34:25.096543Z","finished_by":"Лариса","finished_at":"2026-12-10T18:34:25.155324Z","sums":{"counted_positions":2,"unchecked_positions":0,"shortage_units":1,"shortage_positi

**What the owner is to be told of it (`stocktake_message`), and whether the stocktake is SECOND's** — ran (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT m.status, s.store_id = '03906208-2bca-49bb-990a-e648d724e2a6' AS seconds, m.text FROM stocktake_message m JOIN stocktake s ON s.id = m.stocktake_id;
SQL
```

```
PENDING|t|Інвентаризація: склад «Спільний склад», магазин «Магазин у ТЦ».
Пораховано позицій: 2. Не перевірено: 0.
Нестача: 1 од. (позицій: 1).
Початок: Ліна, 10.12 20:34. Завершення: Лариса, 10.12 20:34.
```

- held: Лариса joins the stocktake Ліна started, counts and finishes it through MAIN; the shared warehouse can be counted again after it

The owner's message of it: `PENDING|t|Інвентаризація: склад «Спільний склад», магазин «Магазин у ТЦ».
Пораховано позицій: 2. Не перевірено: 0.
Нестача: 1 од. (позицій: 1).
Початок: Ліна, 10.12 20:34. Завершення: Лариса, 10.12 20:34.`. On hand in the shared warehouse now: {'Марсель чорний чорний 48': 4, 'Марсель чорний чорний 50': 3}

# Case F. The borrowed goods sold, not marked sold, after the archive

«Позичене» of SECOND: 200 {"items":[{"stock_lot_id":"730fd600-5634-4ff6-965b-45b08a3be7cb","acquisition_type":"BORROWED","supplier":{"id":"8ecd1ff2-625d-43c2-8d19-6cd774440ec5","name":"Сусідня крамниця","phone":"0671234569"},"location_id":"9093608b-496c-459f-a153-989e3f72a09e","location_name":"Власний склад другого магазину","product_variant_id":"5e8e9157-7df8-4ce8-b25a-a7007e6077d6","held_as_variant_id":"5e8e9157-7df8-4ce

«Позначити проданими», two: 403 {"code":"STORE_NOT_TRADING","message":"This store is not trading","details":{"store_id":"03906208-2bca-49bb-990a-e648d724e2a6","state":"ARCHIVED"}}

- DID NOT HOLD: while SECOND is archived, nobody reads its «Позичене» or marks the jackets sold: the supplier's invoice for the two sold is not written

> **Finding:** while SECOND is archived, nobody reads its «Позичене» or marks the jackets sold: the supplier's invoice for the two sold is not written


Opened again: ACTIVE. «Позначити проданими», two: 201 {"id":"f0c473d3-b5fd-4e17-8ab4-c5dd4a1ded29","store_id":"03906208-2bca-49bb-990a-e648d724e2a6","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"8ecd1ff2-625d-43c2-8d19-6cd774440ec5","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"0.00","set_off":"0.00","written_off":"0.00","owed":"4000.00","by":"Власни

What SECOND owes its suppliers: 200 {"owed":"4000.00","invoices":1,"suppliers":[{"supplier":{"id":"8ecd1ff2-625d-43c2-8d19-6cd774440ec5","name":"Сусідня крамниця","phone":"0671234569"},"owed":"4000.00","invoices":1}]}

- held: opened again, the two are marked sold: the invoice to «Сусідня крамниця» is written, 4 000

Archived again: ARCHIVED

**Removed** — ran (exit 0, 1.1 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-restore-check-caddy-1 Stopped 
 Container birka-restore-check-caddy-1 Removing 
 Container birka-restore-check-caddy-1 Removed 
 Container birka-restore-check-web-1 Stopping 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-web-1 Stopped 
 Container birka-restore-check-web-1 Removing 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-backup-watch-1 Removing 
 Container birka-restore-check-web-1 Removed 
 Container birka-restore-check-backup-watch-1 Removed 
 Container birka-restore-check-api-1 Stopped 
 Container birka-restore-check-api-1 Removing 
 Container birka-restore-check-api-1 Removed 
 Container birka-restore-check-db-1 Stopping 
 Container birka-restore-check-db-1 Stopped 
 Container birka-restore-check-db-1 Removing 
 Container birka-restore-check-db-1 Removed 
 Volume birka-restore-check_db_data Removing 
 Volume birka-restore-check_caddy_data Removing 
 Volume birka-restore-check_caddy_config Removing 
 Volume birka-restore-check_web_dist Removing 
 Network birka-restore-check_edge Removing 
 Network birka-restore-check_default Removing 
 Volume birka-restore-check_db_data Removed 
 Volume birka-restore-check_web_dist Removed 
 Volume birka-restore-check_caddy_config Removed 
 Volume birka-restore-check_caddy_data Removed 
 Network birka-restore-check_default Removed 
 Network birka-restore-check_edge Removed
```

This project's images removed: ['birka-restore-check-api', 'birka-restore-check-backup-watch', 'birka-restore-check-ops', 'birka-restore-check-web']

## Findings

- while SECOND is archived, nobody reads its «Позичене» or marks the jackets sold: the supplier's invoice for the two sold is not written
