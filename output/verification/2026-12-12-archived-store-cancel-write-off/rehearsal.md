# Rehearsal: an archived store's invoice — a payment cancelled, the rest written off

One server at main, `8f92bf3`; started 2026-12-12 01:19:46 EET. Compose project `birka-restore-check`, Caddy on loopback 58180/58543; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. Through the API, as the phones send it.

# Part 1. Installed at main, `8f92bf3`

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

**Install steps 3, 4 and 8's directory, at `8f92bf3`** — held (exit 0, 19.7 s)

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
8f92bf3
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `8f92bf3` on schema `0041`

**Install steps 6 and 7: the owner and the places, the second store's own warehouse; Лариса, a manager of MAIN; Ліна, a manager of SECOND; Тетяна, a seller of SECOND** — held (exit 0, 4.6 s)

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
Container birka-restore-check-api-run-af5097b676e8 Creating 
 Container birka-restore-check-api-run-af5097b676e8 Created 
seed complete for organization 3d34ae44-9719-4fb0-9f16-a3e8856c3123
 Container birka-restore-check-api-run-5971ac3050c8 Creating 
 Container birka-restore-check-api-run-5971ac3050c8 Created 
2026-12-11 23:20:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=a7e41e9e-df81-47fb-a297-733330358ea6 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-restore-check-api-run-f53964b65a92 Creating 
 Container birka-restore-check-api-run-f53964b65a92 Created 
2026-12-11 23:20:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=7e27a2f7-31e6-41ed-82ee-592b1139e7e0 role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-restore-check-api-run-4328ee3bd5b9 Creating 
 Container birka-restore-check-api-run-4328ee3bd5b9 Created 
2026-12-11 23:20:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=3c9d50af-1d61-4169-8b17-e1880463f304 role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-restore-check-api-run-c92f4a4fecc4 Creating 
 Container birka-restore-check-api-run-c92f4a4fecc4 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

# Part 2. Borrowed goods sold and marked sold: an invoice of 4 000; Ліна pays 1 000 at SECOND; the owner archives SECOND

Ліна marks the two borrowed sold: 201 {"id":"bf4eb164-989e-4e48-8518-f1930b65127c","store_id":"a8d5574c-2b90-43ae-a90d-b87a56c9ddc2","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"ae36b5a9-09bb-461c-8406-7380d523cd8e","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"0.00","set_off":"0.00","written_off":"0.00","owed":"4000.00","by":"Ліна",

Ліна pays 1 000 at SECOND: 201 {"id":"bf4eb164-989e-4e48-8518-f1930b65127c","store_id":"a8d5574c-2b90-43ae-a90d-b87a56c9ddc2","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"ae36b5a9-09bb-461c-8406-7380d523cd8e","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"1000.00","set_off":"0.00","written_off":"0.00","owed":"3000.00","by":"Лін

The archive's answer: ARCHIVED

- held: Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, into SECOND's own warehouse; Тетяна sells both; Ліна marks them sold: an invoice of 4 000; she pays 1 000 of it at SECOND: 3 000 owed; the owner archives SECOND

# Case I. Лариса pays 1 500 through MAIN; Ліна's 1 000 cancelled, as a mistake

Лариса pays 1 500 through MAIN: 201 {"id":"bf4eb164-989e-4e48-8518-f1930b65127c","store_id":"a8d5574c-2b90-43ae-a90d-b87a56c9ddc2","store_name":"Магазин у ТЦ","store_state":"ARCHIVED","supplier":{"id":"ae36b5a9-09bb-461c-8406-7380d523cd8e","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"2500.00","set_off":"0.00","written_off":"0.00","owed":"1500.00","by":"Л

The owner cancels Ліна's 1 000 where it is owed (SECOND): 403 {"code":"STORE_NOT_TRADING","message":"This store is not trading","details":{"store_id":"a8d5574c-2b90-43ae-a90d-b87a56c9ddc2","state":"ARCHIVED"}}

Ліна cancels it through MAIN: 403 {"code":"FORBIDDEN_STORE","message":"You do not have access to this store","details":{"store_id":"b4e679df-dde4-49a8-a534-30d723b31854"}}

Лариса cancels it through MAIN: 200 {"id":"bf4eb164-989e-4e48-8518-f1930b65127c","store_id":"a8d5574c-2b90-43ae-a90d-b87a56c9ddc2","store_name":"Магазин у ТЦ","store_state":"ARCHIVED","supplier":{"id":"ae36b5a9-09bb-461c-8406-7380d523cd8e","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"1500.00","set_off":"0.00","written_off":"0.00","owed":"2500.00","by":"Л

Лариса cancels it again: 200 {"id":"bf4eb164-989e-4e48-8518-f1930b65127c","store_id":"a8d5574c-2b90-43ae-a90d-b87a56c9ddc2","store_name":"Магазин у ТЦ","store_state":"ARCHIVED","supplier":{"id":"ae36b5a9-09bb-461c-8406-7380d523cd8e","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"1500.00","set_off":"0.00","written_off":"0.00","owed":"2500.00","by":"Л

- held: case I: after Лариса's 1 500 through MAIN, 1 500 owed; Ліна's 1 000, paid at SECOND before the archive, is refused cancelled at SECOND (403 `STORE_NOT_TRADING`) and by Ліна through MAIN (403 `FORBIDDEN_STORE`); Лариса cancels it through MAIN with its reason: 2 500 owed again; cancelled again, the invoice as it is

# Case J. The 2 500 left written off

Лариса writes it off: 403 {"code":"PERMISSION_DENIED","message":"Missing permission supplier:write_off","details":{"permission":"supplier:write_off","store_id":null}}

Ліна writes it off: 403 {"code":"PERMISSION_DENIED","message":"Missing permission supplier:write_off","details":{"permission":"supplier:write_off","store_id":null}}

The owner writes it off: 200 {"id":"bf4eb164-989e-4e48-8518-f1930b65127c","store_id":"a8d5574c-2b90-43ae-a90d-b87a56c9ddc2","store_name":"Магазин у ТЦ","store_state":"ARCHIVED","supplier":{"id":"ae36b5a9-09bb-461c-8406-7380d523cd8e","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"WRITTEN_OFF","paid":"1500.00","set_off":"0.00","written_off":"2500.00","owed":"0.00",

Лариса's 1 500 cancelled after: 422 {"code":"VALIDATION_ERROR","message":"What was written off stays written off","details":{"reason":"WRITTEN_OFF","status":"WRITTEN_OFF"}}

What SECOND owes its suppliers now: 200 {"owed":"0.00","invoices":0,"suppliers":[]}

- held: case J: Лариса and Ліна may not write it off (403 `PERMISSION_DENIED`, `PERMISSION_DENIED`); the owner writes off the 2 500 left, «Сусідня крамниця простила решту»; Лариса's 1 500 is no longer cancelled (422 `WRITTEN_OFF`); SECOND owes nothing

**Removed** — ran (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-restore-check-caddy-1 Stopped 
 Container birka-restore-check-caddy-1 Removing 
 Container birka-restore-check-caddy-1 Removed 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-web-1 Stopping 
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
 Network birka-restore-check_default Removing 
 Network birka-restore-check_edge Removing 
 Volume birka-restore-check_web_dist Removing 
 Volume birka-restore-check_db_data Removed 
 Volume birka-restore-check_caddy_data Removed 
 Volume birka-restore-check_caddy_config Removed 
 Volume birka-restore-check_web_dist Removed 
 Network birka-restore-check_edge Removed 
 Network birka-restore-check_default Removed
```

This project's images removed: ['birka-restore-check-api', 'birka-restore-check-backup-watch', 'birka-restore-check-ops', 'birka-restore-check-web']

## Findings

None.
