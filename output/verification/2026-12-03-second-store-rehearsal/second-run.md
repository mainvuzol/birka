# Rehearsal: the install beyond the main store

Main at `3160b00e`; started 2026-12-03 23:22:12 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. Steps 8 and 8a are not run.

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 3160b00e`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

**2. .env from the example** — held (exit 0, 0.0 s)

```sh
cp .env.example .env && chmod 600 .env
```

```

```

**2. POSTGRES_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.0 s)

```sh
openssl rand -base64 32
```

```
(not logged)
```

**2. BIRKA_APP_DB_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.0 s)

```sh
openssl rand -base64 32
```

```
(not logged)
```

**2. BIRKA_SESSION_SECRET: `openssl rand -base64 48`** — held (exit 0, 0.0 s)

```sh
openssl rand -base64 48
```

```
(not logged)
```

**3. Build, database, migration, check, the app's role** — held (exit 0, 9.3 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops alembic check
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
No new upgrade operations detected.
 Container birka-edge-check-ops-run-27569b5610f9 Creating 
 Container birka-edge-check-ops-run-27569b5610f9 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

- held: `alembic check` finds nothing; `scripts.app_role` creates birka_app

**4. Start; readiness through Caddy (-k: the local certificate)** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_web_dist Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-api-1 Creating 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_caddy_config Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-caddy-1 Creating 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-caddy-1 Created 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58443 
{"status":"ready"}
```

**Who api is to the database** — held (exit 0, 0.4 s)

```sh
docker compose exec -T api python -c 'import asyncio
from sqlalchemy import text
from app.core.config import get_settings
from app.core.db import create_engine
async def main():
    engine = create_engine(get_settings())
    async with engine.connect() as c:
        row = (await c.execute(text("SELECT current_user, rolsuper FROM pg_roles WHERE rolname = current_user"))).one()
    await engine.dispose()
    print(*row)
asyncio.run(main())'
```

```
birka_app False
```

- held: the API connects as birka_app, no superuser

## Step 6: the owner, and the shop's places — as the runbook writes it, without the flag

**6. The seed** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
```

```
Container birka-edge-check-api-run-9a83677ff6a4 Creating 
 Container birka-edge-check-api-run-9a83677ff6a4 Created 
seed complete for organization 968382cc-0169-4d57-8a26-32416ab913c8
```

- held: the owner sees both stores; each offers the shared warehouse and its own «Брак»: {'MAIN': ['BOOTSTRAP-DAMAGED-MAIN', 'BOOTSTRAP-SHARED'], 'SECOND': ['BOOTSTRAP-DAMAGED-SECOND', 'BOOTSTRAP-SHARED']}

## Step 7: the people — a seller in each store, a manager in every store

**7. A seller in MAIN, a seller in SECOND, a manager in every store** — held (exit 0, 3.1 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000403 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000404 \
  --all-stores --role MANAGER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-f0769ce5849a Creating 
 Container birka-edge-check-api-run-f0769ce5849a Created 
2026-12-03 21:22:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=255d1361-097f-4289-9716-2ec0f478b218 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-d2d62883fb89 Creating 
 Container birka-edge-check-api-run-d2d62883fb89 Created 
2026-12-03 21:22:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=a8836de0-4c13-424e-ae4d-41ee926d8c4d role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-c0278e4d2bd2 Creating 
 Container birka-edge-check-api-run-c0278e4d2bd2 Created 
2026-12-03 21:22:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=e282c4b5-4b9c-4187-ae6e-d071c8943361 role=MANAGER
granted: 700000404 is MANAGER in every store
 Container birka-edge-check-api-run-fedbba68c503 Creating 
 Container birka-edge-check-api-run-fedbba68c503 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000402  Telegram 700000402  [Репетиція]
    SELLER   MAIN
700000403  Telegram 700000403  [Репетиція]
    SELLER   SECOND
700000404  Telegram 700000404  [Репетиція]
    MANAGER  every store
```

- held: Оксана works in MAIN alone, Тетяна in SECOND alone, Галина in both

## Step 9: the shared warehouse's list, belonging to both stores

9.4. The owner, through MAIN: «Новий список» → the shared warehouse → zoshyt-1.json: IN_REVIEW, 3 lines.

- held: Галина, through SECOND, sees MAIN's list in «Початкові залишки», named by its store: [('Магазин на Ринку', 'IN_REVIEW')]

- held: Галина adds zoshyt-2.json through SECOND (201)

- held: while the list waits, the shared warehouse waits in both stores: a sale in MAIN, Оксана: 409 {"code": "OPENING_LIST_PENDING", "message": "An opening list waits for this warehouse; approve or reject it first", "details": {"location_ids": ["458a19bd-eb46-40c6-82d4-3287b466b84c"], "recorded": false}}; a sale in SECOND, Тетяна: 409 {"code": "OPENING_LIST_PENDING", "message": "An opening list waits for this warehouse; approve or reject it first", "details": {"location_ids": ["458a19bd-eb46-40c6-82d4-3287b466b84c"], "recorded": false}}

9.5. Галина answers every line, through SECOND:

- held: line 1 «Лоран шоколад M 3 шт 1850» answered (200)

- held: line 2 «Лоран бежевий S-1 M-2 L-1» answered (200)

- held: line 3 «Разом 7 шт» answered (200)

- held: line 4 «Лоран шоколад L-2» answered (200)

- held: Галина, a manager, may not approve it (403 {"code": "PERMISSION_DENIED", "message": "Missing permission snapshot:approve", "details": {"permission": "snapshot:approve", "store_id": "e7540a60-1963-414c-a14f-35cd0dbcd6c0"}})

- held: 9.6. the owner approves it through SECOND (200)

- held: both stores' sellers see the same 9 coats in the shared warehouse: {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 2, 'Лоран бежевий бежевий L': 1, 'Лоран шоколад шоколад M': 3, 'Лоран шоколад шоколад L': 2}

- held: 9.8. then each store sells from it: MAIN, Оксана 201; SECOND, Тетяна 201

## Step 6 again, later: the second store has a warehouse of its own

The runbook: «Add `--with-child-warehouse` if the second store has a warehouse of its own… The seed is safe to run again: it keeps what exists.» Here the owner says so once the shops trade.

**The warehouses in the database** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT code || ' ' || coalesce(managing_store_id::text, '-') FROM stock_location ORDER BY code;
SQL
```

```
BOOTSTRAP-DAMAGED-MAIN -
BOOTSTRAP-DAMAGED-SECOND -
BOOTSTRAP-SHARED -
```

**6. The seed again, with --with-child-warehouse** — held (exit 0, 0.7 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-137fba4c733b Creating 
 Container birka-edge-check-api-run-137fba4c733b Created 
seed complete for organization 968382cc-0169-4d57-8a26-32416ab913c8
```

**The warehouses in the database** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT code || ' ' || coalesce(managing_store_id::text, '-') FROM stock_location ORDER BY code;
SQL
```

```
BOOTSTRAP-CHILD e7540a60-1963-414c-a14f-35cd0dbcd6c0
BOOTSTRAP-DAMAGED-MAIN -
BOOTSTRAP-DAMAGED-SECOND -
BOOTSTRAP-SHARED -
```

- held: one warehouse added, controlled by a store; the others as they were: ['BOOTSTRAP-CHILD e7540a60-1963-414c-a14f-35cd0dbcd6c0']

- held: the shared warehouse's stock is as it was

**The child's warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
8e53591a-e291-4f0c-8b50-a15a2f84e320
```

What SECOND offers each phone: {'the owner': ['BOOTSTRAP-DAMAGED-SECOND', 'BOOTSTRAP-SHARED'], 'Галина': ['BOOTSTRAP-DAMAGED-SECOND', 'BOOTSTRAP-SHARED'], 'Тетяна': ['BOOTSTRAP-CHILD', 'BOOTSTRAP-DAMAGED-SECOND', 'BOOTSTRAP-SHARED']}

- held: the owner and the manager of every store are not offered it: their roles are network-wide

- held: Тетяна, a seller in SECOND itself, is offered it, awaiting its first stock: «Власний склад другого магазину», awaiting True

- held: MAIN offers Оксана no such warehouse

## Step 7 again: a manager in SECOND alone

- held: Галина, the manager of every store, may not start its list (403 {"code": "PERMISSION_DENIED", "message": "Private stock location requires a direct managing-store permission", "details": {"permission": "snapshot:import", "store_id": "e7540a60-1963-414c-a14f-35cd0dbcd6c0", "reason": "PRIVATE_WAREHOUSE"}})

**7. A manager in SECOND alone, on the owner's word** — held (exit 0, 1.5 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 \
  --store SECOND --role MANAGER --name "Ліна"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-b94887808071 Creating 
 Container birka-edge-check-api-run-b94887808071 Created 
2026-12-03 21:22:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=85ac6148-808d-4d81-8daa-4399ea9a9a40 role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-0ec477244f95 Creating 
 Container birka-edge-check-api-run-0ec477244f95 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000404  Галина  [Репетиція]
    MANAGER  every store
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

- held: Ліна works in SECOND alone, and is offered its own warehouse

## Step 9: the second store's own warehouse (Q5)

9.3. Ліна creates «Марсель чорний» (48, 50, 52) in «Каталог», through SECOND.

- held: 9.4. Ліна starts its list with zoshyt-tc.json (201)

The lists SECOND shows: {the owner: 1, Галина: 1, Ліна: 2}

- held: «Початкові залишки» through SECOND show the child's list to Ліна, not to Галина

- held: nor to the owner, whose role is network-wide

- held: the owner may not open it either (403 {"code": "PERMISSION_DENIED", "message": "Private stock location requires a direct managing-store permission", "details": {"permission": "snapshot:import", "store_id": "e7540a60-1963-414c-a14f-35cd0dbcd6c0", "reason": "PRIVATE_WAREHOUSE"}})

9.5. Ліна answers every line:

- held: line 1 «Марсель чорний 48 2 шт 2100» answered (200)

- held: line 2 «Марсель чорний 50-1 52-1» answered (200)

- held: 9.6. neither may approve it: Ліна, a manager: 403 {"code": "PERMISSION_DENIED", "message": "Missing permission snapshot:approve", "details": {"permission": "snapshot:approve", "store_id": "e7540a60-1963-414c-a14f-35cd0dbcd6c0"}}; the owner, network-wide: 403 {"code": "PERMISSION_DENIED", "message": "Private stock location requires a direct managing-store permission", "details": {"permission": "snapshot:approve", "store_id": "e7540a60-1963-414c-a14f-35cd0dbcd6c0", "reason": "PRIVATE_WAREHOUSE"}}

**7. The owner's own role in SECOND (step 6: «Even the owner reaches it only with a role in SECOND itself»)** — held (exit 0, 1.5 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000401 \
  --store SECOND --role OWNER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-33a5fdc578c9 Creating 
 Container birka-edge-check-api-run-33a5fdc578c9 Created 
2026-12-03 21:22:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=a7f98fdf-3995-4efb-ba5c-5e9f9fb8128d role=OWNER
granted: 700000401 is OWNER in SECOND
 Container birka-edge-check-api-run-5855cd277397 Creating 
 Container birka-edge-check-api-run-5855cd277397 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
    OWNER    SECOND
700000404  Галина  [Репетиція]
    MANAGER  every store
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

- held: 9.6. then the owner approves it, at once, without signing in again (200)

- held: and is offered the warehouse in SECOND

- held: «Залишки» there hold the list's 4 suits: {'Марсель чорний чорний 48': 2, 'Марсель чорний чорний 50': 1, 'Марсель чорний чорний 52': 1}

- held: the till no longer says to sell on paper there

- held: 9.7. Тетяна types a first days' paper sale there, 2026-12-01T17:10, «з паперу» (201; mark {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-12-01T15:10:00Z', 'first_days': True})

- held: 9.8. then sells from it (201)

- held: Галина may not receive a delivery there (403 {"code": "PERMISSION_DENIED", "message": "Private stock location requires a direct managing-store permission", "details": {"permission": "inventory:receive", "store_id": "e7540a60-1963-414c-a14f-35cd0dbcd6c0", "reason": "PRIVATE_WAREHOUSE", "recorded": false}})

- held: Ліна receives a delivery of 2 there (201)

- held: a sale in MAIN from it is refused (403 {"code": "LOCATION_ACCESS_DENIED", "message": "This store has no access to that stock location", "details": {"store_id": "eb9e0954-f173-42fb-a4fa-3ee79b829e96", "capability": "can_sell", "location_ids": ["8e53591a-e291-4f0c-8b50-a15a2f84e320"]}})

## Step 6 a third time: the seed again, as written with the flag

**The warehouses in the database** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT code || ' ' || coalesce(managing_store_id::text, '-') FROM stock_location ORDER BY code;
SQL
```

```
BOOTSTRAP-CHILD e7540a60-1963-414c-a14f-35cd0dbcd6c0
BOOTSTRAP-DAMAGED-MAIN -
BOOTSTRAP-DAMAGED-SECOND -
BOOTSTRAP-SHARED -
```

**people list, before** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-d55b9efc3724 Creating 
 Container birka-edge-check-api-run-d55b9efc3724 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
    OWNER    SECOND
700000404  Галина  [Репетиція]
    MANAGER  every store
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

**6. The seed a third time** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-e087f9481174 Creating 
 Container birka-edge-check-api-run-e087f9481174 Created 
seed complete for organization 968382cc-0169-4d57-8a26-32416ab913c8
```

**people list, after** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-02a0af8c8086 Creating 
 Container birka-edge-check-api-run-02a0af8c8086 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
    OWNER    SECOND
700000404  Галина  [Репетиція]
    MANAGER  every store
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

**The warehouses in the database** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT code || ' ' || coalesce(managing_store_id::text, '-') FROM stock_location ORDER BY code;
SQL
```

```
BOOTSTRAP-CHILD e7540a60-1963-414c-a14f-35cd0dbcd6c0
BOOTSTRAP-DAMAGED-MAIN -
BOOTSTRAP-DAMAGED-SECOND -
BOOTSTRAP-SHARED -
```

- DID NOT HOLD: nothing changed: the warehouses, their stock, and who works where

> **Finding:** nothing changed: the warehouses, their stock, and who works where


## Step 10: check it, through every phone

{"shared, from MAIN": {"Лоран бежевий бежевий S": 1, "Лоран бежевий бежевий M": 1, "Лоран бежевий бежевий L": 1, "Лоран шоколад шоколад M": 2, "Лоран шоколад шоколад L": 2}, "shared, from SECOND": {"Лоран бежевий бежевий S": 1, "Лоран бежевий бежевий M": 1, "Лоран бежевий бежевий L": 1, "Лоран шоколад шоколад M": 2, "Лоран шоколад шоколад L": 2}, "the child's, the owner": {"Марсель чорний чорний 48": 1, "Марсель чорний чорний 52": 3}, "the child's, Тетяна": {"Марсель чорний чорний 48": 1, "Марсель чорний чорний 52": 3}}

- held: the shared warehouse: the list's 9 less a sale in each store, the same from both

- held: the child's: the list's 4, less the paper sale and a sale, plus a delivery of 2

**Removed** — ran (exit 0, 1.1 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-edge-check-caddy-1 Stopped 
 Container birka-edge-check-caddy-1 Removing 
 Container birka-edge-check-caddy-1 Removed 
 Container birka-edge-check-web-1 Stopping 
 Container birka-edge-check-api-1 Stopping 
 Container birka-edge-check-web-1 Stopped 
 Container birka-edge-check-web-1 Removing 
 Container birka-edge-check-backup-watch-1 Stopped 
 Container birka-edge-check-backup-watch-1 Removing 
 Container birka-edge-check-web-1 Removed 
 Container birka-edge-check-backup-watch-1 Removed 
 Container birka-edge-check-api-1 Stopped 
 Container birka-edge-check-api-1 Removing 
 Container birka-edge-check-api-1 Removed 
 Container birka-edge-check-db-1 Stopping 
 Container birka-edge-check-db-1 Stopped 
 Container birka-edge-check-db-1 Removing 
 Container birka-edge-check-db-1 Removed 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

- nothing changed: the warehouses, their stock, and who works where
