# Rehearsal: an archived store's money: goods under consignment sold and not marked sold, and its open invoice

One server at main, `6ed6347`; started 2026-12-11 20:02:02 EET. Compose project `birka-restore-check`, Caddy on loopback 58180/58543; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. Through the API, as the phones send it.

# Part 1. Installed at main, `6ed6347`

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

**Install steps 3, 4 and 8's directory, at `6ed6347`** — held (exit 0, 11.7 s)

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
 Container birka-restore-check-api-1 Starting 
 Container birka-restore-check-backup-watch-1 Starting 
 Container birka-restore-check-web-1 Started 
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-web-1 Exited 
 Container birka-restore-check-caddy-1 Starting 
 Container birka-restore-check-caddy-1 Started 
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
6ed6347
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `6ed6347` on schema `0041`

**Install steps 6 and 7: the owner and the places, the second store's own warehouse; Лариса, a manager of MAIN; Ліна, a manager of SECOND; Тетяна, a seller of SECOND** — held (exit 0, 4.0 s)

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
Container birka-restore-check-api-run-933cd4a5ede7 Creating 
 Container birka-restore-check-api-run-933cd4a5ede7 Created 
seed complete for organization 3c7bebd7-df70-4e80-91b2-3bd9f30b49ee
 Container birka-restore-check-api-run-d9e4948e2d28 Creating 
 Container birka-restore-check-api-run-d9e4948e2d28 Created 
2026-12-11 18:02:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=3c10fa76-21fc-49be-ac3d-636e4b5039d7 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-restore-check-api-run-eea6af37b566 Creating 
 Container birka-restore-check-api-run-eea6af37b566 Created 
2026-12-11 18:02:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=9e16fabf-3a8b-4935-aac3-e9bfb0bfb87a role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-restore-check-api-run-147707815224 Creating 
 Container birka-restore-check-api-run-147707815224 Created 
2026-12-11 18:02:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=043b115a-12e6-4035-8b63-0d4848b65397 role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-restore-check-api-run-370e1ba6f3d9 Creating 
 Container birka-restore-check-api-run-370e1ba6f3d9 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

# Part 2. Borrowed goods sold and marked sold; goods under consignment sold, not marked

«Позичене» of SECOND, as the owner reads it: [('CONSIGNMENT', 'Ательє на Подолі', '50', '1800.00'), ('BORROWED', 'Сусідня крамниця', '52', '2000.00')]

Ліна marks the two borrowed sold: 201 {"id":"7628d975-6d42-4d2c-899a-0a9adb6d27e5","store_id":"29f1f516-0393-41f9-88cb-39e94e9c59cd","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"e35fbd61-0ac6-4ea1-a57c-d4efcdfbb3d0","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"0.00","set_off":"0.00","written_off":"0.00","owed":"4000.00","by":"Ліна",

- held: Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, and one Марсель 50 «Під реалізацію» from «Ательє на Подолі», 1 800, into SECOND's own warehouse; Тетяна sells all three; Ліна marks the two borrowed sold: an invoice of 4 000 owed; the consigned one nobody marks

# Part 3. The owner archives SECOND

The archive's answer: ARCHIVED

- held: SECOND is archived: its own warehouse is empty and no order is open; neither the consigned jacket sold and not marked sold nor the open invoice keeps it

# Case G. The consigned jacket sold, not marked sold, after the archive

«Позичене» of SECOND: 200, its consigned lots [('Ательє на Подолі', '50', '1800.00')]

«Позначити проданими», one: 403 {"code":"STORE_NOT_TRADING","message":"This store is not trading","details":{"store_id":"29f1f516-0393-41f9-88cb-39e94e9c59cd","state":"ARCHIVED"}}

- held: case G: archived, SECOND's «Позичене» still shows the consigned lot to the owner, and marking it sold is refused (403 `STORE_NOT_TRADING`), as for borrowed goods: «Ательє на Подолі»'s invoice is not written

# Case H. SECOND's open invoice, 4 000, after the archive

Paid where it is owed (SECOND): 403 {"code":"STORE_NOT_TRADING","message":"This store is not trading","details":{"store_id":"29f1f516-0393-41f9-88cb-39e94e9c59cd","state":"ARCHIVED"}}

The invoices MAIN pays for the stores that do not trade: 200 [(True, 'Магазин у ТЦ', 'ARCHIVED', '4000.00')]

Лариса pays 1 500 through MAIN: 201 {"id":"7628d975-6d42-4d2c-899a-0a9adb6d27e5","store_id":"29f1f516-0393-41f9-88cb-39e94e9c59cd","store_name":"Магазин у ТЦ","store_state":"ARCHIVED","supplier":{"id":"e35fbd61-0ac6-4ea1-a57c-d4efcdfbb3d0","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"1500.00","set_off":"0.00","written_off":"0.00","owed":"2500.00","by":"Л

The owner pays the 2 500 left through MAIN: 201 {"id":"7628d975-6d42-4d2c-899a-0a9adb6d27e5","store_id":"29f1f516-0393-41f9-88cb-39e94e9c59cd","store_name":"Магазин у ТЦ","store_state":"ARCHIVED","supplier":{"id":"e35fbd61-0ac6-4ea1-a57c-d4efcdfbb3d0","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"SETTLED","paid":"4000.00","set_off":"0.00","written_off":"0.00","owed":"0.00","by":"Л

What SECOND owes its suppliers now: 200 {"owed":"0.00","invoices":0,"suppliers":[]}

- held: case H: paid where it is owed, refused (403 `STORE_NOT_TRADING`); MAIN lists it among the invoices it pays for stores that do not trade; Лариса pays 1 500 through MAIN, the owner the 2 500 left: settled, SECOND owes nothing

**Removed** — ran (exit 0, 1.2 s)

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
 Container birka-restore-check-web-1 Removed 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-backup-watch-1 Removing 
 Container birka-restore-check-backup-watch-1 Removed 
 Container birka-restore-check-api-1 Stopped 
 Container birka-restore-check-api-1 Removing 
 Container birka-restore-check-api-1 Removed 
 Container birka-restore-check-db-1 Stopping 
 Container birka-restore-check-db-1 Stopped 
 Container birka-restore-check-db-1 Removing 
 Container birka-restore-check-db-1 Removed 
 Volume birka-restore-check_db_data Removing 
 Volume birka-restore-check_caddy_config Removing 
 Volume birka-restore-check_web_dist Removing 
 Network birka-restore-check_default Removing 
 Volume birka-restore-check_caddy_data Removing 
 Network birka-restore-check_edge Removing 
 Volume birka-restore-check_db_data Removed 
 Volume birka-restore-check_caddy_config Removed 
 Volume birka-restore-check_web_dist Removed 
 Volume birka-restore-check_caddy_data Removed 
 Network birka-restore-check_default Removed 
 Network birka-restore-check_edge Removed
```

This project's images removed: ['birka-restore-check-api', 'birka-restore-check-backup-watch', 'birka-restore-check-ops', 'birka-restore-check-web']

## Findings

None.
