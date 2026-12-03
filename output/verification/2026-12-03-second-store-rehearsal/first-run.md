# Rehearsal: the install beyond the main store

Main at `3160b00e`; started 2026-12-03 23:21:22 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. Steps 8 and 8a are not run.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 15.6 s)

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
 Container birka-edge-check-ops-run-7256190b1a4f Creating 
 Container birka-edge-check-ops-run-7256190b1a4f Created 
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
 Container birka-edge-check-api-1 Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Creating 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_caddy_config Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-caddy-1 Creating 
 Container birka-edge-check-caddy-1 Created 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58443 
{"status":"ready"}
```

**Who api is to the database** — held (exit 0, 0.5 s)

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
Container birka-edge-check-api-run-d0670edb546f Creating 
 Container birka-edge-check-api-run-d0670edb546f Created 
seed complete for organization 9c47439b-0e49-4185-aa6c-350659087a90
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
Container birka-edge-check-api-run-706ce8dcda35 Creating 
 Container birka-edge-check-api-run-706ce8dcda35 Created 
2026-12-03 21:21:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=9fa3a334-8e09-4ba8-a68c-29bdbb0553b0 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-4779d0b65baa Creating 
 Container birka-edge-check-api-run-4779d0b65baa Created 
2026-12-03 21:21:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=c4013de0-7ca2-4c13-9407-47af77cf2551 role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-172f06998a59 Creating 
 Container birka-edge-check-api-run-172f06998a59 Created 
2026-12-03 21:21:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=d656f883-7136-49e3-8283-0b2d228a1748 role=MANAGER
granted: 700000404 is MANAGER in every store
 Container birka-edge-check-api-run-925028abc5bf Creating 
 Container birka-edge-check-api-run-925028abc5bf Created 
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

- held: Галина adds zoshyt-2.json through SECOND (201 {"snapshot": {"snapshot_id": "5f2c25d2-0dde-4a41-abe2-0e5c52b87a29", "command_id": "111bc49b-c7c9-4f0f-a2e6-3b2ed411e2e4", "store_id": "62a4304c-e85d-4fbe-8cc0-fd7b47eea495", "store_name": "Магазин на Ринку", "store_state": "ACTIVE", "location_id": "546b9ba8-6889-4391-a592-91c7bc0702bf", "status": "IN_REVIEW", "source_document_ref": null, "captured_at": null, "review_revision": 1, "created_by_user)

- held: while the list waits, the shared warehouse waits in both stores: a sale in MAIN, Оксана: 409 {"code": "OPENING_LIST_PENDING", "message": "An opening list waits for this warehouse; approve or reject it first", "details": {"location_ids": ["546b9ba8-6889-4391-a592-91c7bc0702bf"], "recorded": false}}; a sale in SECOND, Тетяна: 409 {"code": "OPENING_LIST_PENDING", "message": "An opening list waits for this warehouse; approve or reject it first", "details": {"location_ids": ["546b9ba8-6889-4391-a592-91c7bc0702bf"], "recorded": false}}

9.5. Галина answers every line, through SECOND:

- held: line 1 «Лоран шоколад M 3 шт 1850» answered (200)

- held: line 2 «Лоран бежевий S-1 M-2 L-1» answered (200)

- held: line 3 «Разом 7 шт» answered (200)

- held: line 4 «Лоран шоколад L-2» answered (200)

- held: Галина, a manager, may not approve it (403 {"code": "PERMISSION_DENIED", "message": "Missing permission snapshot:approve", "details": {"permission": "snapshot:approve", "store_id": "18b7efcf-f1ae-4ea3-af57-a62eb8379e84"}})

- held: 9.6. the owner approves it through SECOND (200 {"snapshot_id": "5f2c25d2-0dde-4a41-abe2-0e5c52b87a29", "command_id": "111bc49b-c7c9-4f0f-a2e6-3b2ed411e2e4", "store_id": "62a4304c-e85d-4fbe-8cc0-fd7b47eea495", "store_name": "Магазин на Ринку", "store_state": "ACTIVE", "location_id": "546b9ba8-6889-4391-a592-91c7bc0702bf", "status": "APPLIED", "source_document_ref": null, "captured_at": null, "review_revision": 5, "created_by_user_id": "1b621b60)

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
Container birka-edge-check-api-run-c52083f708b4 Creating 
 Container birka-edge-check-api-run-c52083f708b4 Created 
seed complete for organization 9c47439b-0e49-4185-aa6c-350659087a90
```

**The warehouses in the database** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT code || ' ' || coalesce(managing_store_id::text, '-') FROM stock_location ORDER BY code;
SQL
```

```
BOOTSTRAP-CHILD 18b7efcf-f1ae-4ea3-af57-a62eb8379e84
BOOTSTRAP-DAMAGED-MAIN -
BOOTSTRAP-DAMAGED-SECOND -
BOOTSTRAP-SHARED -
```

- held: one warehouse added, controlled by a store; the others as they were: ['BOOTSTRAP-CHILD 18b7efcf-f1ae-4ea3-af57-a62eb8379e84']

- held: the shared warehouse's stock is as it was

**The child's warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
46f29cb6-d75f-4aeb-a8b1-dd7c3fbdb0e2
```

What SECOND offers each phone: {'the owner': ['BOOTSTRAP-DAMAGED-SECOND', 'BOOTSTRAP-SHARED'], 'Галина': ['BOOTSTRAP-DAMAGED-SECOND', 'BOOTSTRAP-SHARED'], 'Тетяна': ['BOOTSTRAP-CHILD', 'BOOTSTRAP-DAMAGED-SECOND', 'BOOTSTRAP-SHARED']}

- held: the owner and the manager of every store are not offered it: their roles are network-wide

- held: Тетяна, a seller in SECOND itself, is offered it, awaiting its first stock: «Власний склад другого магазину», awaiting True

- held: MAIN offers Оксана no such warehouse

## Step 7 again: a manager in SECOND alone

- held: Галина, the manager of every store, may not start its list (403 {"code": "PERMISSION_DENIED", "message": "Private stock location requires a direct managing-store permission", "details": {"permission": "snapshot:import", "store_id": "18b7efcf-f1ae-4ea3-af57-a62eb8379e84", "reason": "PRIVATE_WAREHOUSE"}})

**7. A manager in SECOND alone, on the owner's word** — held (exit 0, 1.6 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 \
  --store SECOND --role MANAGER --name "Ліна"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-00eb04f040d1 Creating 
 Container birka-edge-check-api-run-00eb04f040d1 Created 
2026-12-03 21:21:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=7e330c03-cf33-40b0-b8c7-234408557034 role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-8d5d8d679746 Creating 
 Container birka-edge-check-api-run-8d5d8d679746 Created 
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

- held: 9.4. Ліна starts its list with zoshyt-tc.json (201 {"snapshot_id": "76a91729-7e1a-4468-a04d-37217c4f1548", "command_id": "678765ab-e884-4c9b-9bb3-665adb9cc4f5", "store_id": "18b7efcf-f1ae-4ea3-af57-a62eb8379e84", "store_name": "Магазин у ТЦ", "store_state": "ACTIVE", "location_id": "46f29cb6-d75f-4aeb-a8b1-dd7c3fbdb0e2", "status": "IN_REVIEW", "source_document_ref": null, "captured_at": null, "review_revision": 0, "created_by_user_id": "02257f7b-9)

The lists SECOND shows: {the owner: 1, Галина: 1, Ліна: 2}

- held: «Початкові залишки» through SECOND show the child's list to Ліна, not to Галина

- held: nor to the owner, whose role is network-wide

9.5. Ліна answers every line:

- held: line 1 «Марсель чорний 48 2 шт 2100» answered (200)

- held: line 2 «Марсель чорний 50-1 52-1» answered (200)

> **Finding:** the rehearsal stopped: RuntimeError('GET /api/v1/snapshots/76a91729-7e1a-4468-a04d-37217c4f1548?store_id=18b7efcf-f1ae-4ea3-af57-a62eb8379e84: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"snapshot:import","store_id":"18b7efcf-f1ae-4ea3-af57-a62eb8379e84","reason":"PRIVATE_WAREHOUSE"}}')


**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-edge-check-caddy-1 Stopped 
 Container birka-edge-check-caddy-1 Removing 
 Container birka-edge-check-caddy-1 Removed 
 Container birka-edge-check-api-1 Stopping 
 Container birka-edge-check-web-1 Stopping 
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
 Volume birka-edge-check_caddy_data Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_web_dist Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_db_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

- the rehearsal stopped: RuntimeError('GET /api/v1/snapshots/76a91729-7e1a-4468-a04d-37217c4f1548?store_id=18b7efcf-f1ae-4ea3-af57-a62eb8379e84: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"snapshot:import","store_id":"18b7efcf-f1ae-4ea3-af57-a62eb8379e84","reason":"PRIVATE_WAREHOUSE"}}')
