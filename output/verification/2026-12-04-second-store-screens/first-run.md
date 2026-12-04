# Rehearsal: the second store's screens

Main at `385188b4`; started 2026-12-04 23:08:04 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 385188b4`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 9.7 s)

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
 Container birka-edge-check-ops-run-15bfff3c2adf Creating 
 Container birka-edge-check-ops-run-15bfff3c2adf Created 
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
 Volume birka-edge-check_web_dist Creating 
 Volume birka-edge-check_caddy_data Creating 
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_caddy_config Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Container birka-edge-check-api-1 Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_config Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-caddy-1 Creating 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-caddy-1 Created 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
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
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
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

# The shop: step 6 with the flag, step 7, the catalogue, the child's list filled

**6. The seed, its first run, with the flag** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-3031ff80b115 Creating 
 Container birka-edge-check-api-run-3031ff80b115 Created 
seed complete for organization 9974ea99-fa76-4a0c-8dc9-116ad84f6887
```

**7. The owner's own role in SECOND; Ліна, a manager of SECOND; Тетяна, a seller of SECOND; Марко, a seller of both; Галина, a manager of every store** — held (exit 0, 5.5 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000401 \
  --store SECOND --role OWNER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 \
  --store SECOND --role MANAGER --name "Ліна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000403 \
  --store SECOND --role SELLER --name "Тетяна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000408 \
  --store SECOND --role SELLER --name "Марко"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000408 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000404 \
  --all-stores --role MANAGER --name "Галина"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
 Container birka-edge-check-api-run-bf3515ede458 Creating 
 Container birka-edge-check-api-run-bf3515ede458 Created 
2026-12-04 21:08:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=b0fe71da-d2ed-4c9a-9442-6f6058af9d3d role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-4b4c1e476345 Creating 
 Container birka-edge-check-api-run-4b4c1e476345 Created 
2026-12-04 21:08:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=04879f69-59b8-42f2-8f6d-cef494e0b69d role=SELLER
granted: 700000408 is SELLER in SECOND
 Container birka-edge-check-api-run-81280599ce55 Creating 
 Container birka-edge-check-api-run-81280599ce55 Created 
2026-12-04 21:08:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=c128f8da-21b7-4b79-b8b6-9374bcf19a45 role=SELLER
granted: 700000408 is SELLER in MAIN
 Container birka-edge-check-api-run-8813223ebc9c Creating 
 Container birka-edge-check-api-run-8813223ebc9c Created 
2026-12-04 21:08:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=6397f895-a31e-481f-99c1-ba8476e8b60d role=MANAGER
granted: 700000404 is MANAGER in every store
 Container birka-edge-check-api-run-41e737a3f9ae Creating 
 Container birka-edge-check-api-run-41e737a3f9ae Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
    OWNER    SECOND
700000404  Галина  [Репетиція]
    MANAGER  every store
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000408  Марко  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

**The child's warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
a19cd84a-992b-4735-a168-4cd4fc79aab5
```

**Its name** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT name FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
Власний склад другого магазину
```

- held: line 1 «Марсель чорний 48 2 шт 2100» answered (200)

- held: line 2 «Марсель чорний 50-1 52-1» answered (200)

Ліна created «Марсель чорний» (48, 50, 52) and filled the child's list «None» through SECOND (the API).

# Part 1. The child's list approved on «Початкові залишки», through SECOND

> **Finding:** the rehearsal stopped: RuntimeError("owner click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('article', { name: 'Список None', exact: true }).getByRole('button', { name: 'Відкрити', exact: true })\n")


**Removed** — ran (exit 0, 1.3 s)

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
 Container birka-edge-check-web-1 Removed 
 Container birka-edge-check-backup-watch-1 Stopped 
 Container birka-edge-check-backup-watch-1 Removing 
 Container birka-edge-check-backup-watch-1 Removed 
 Container birka-edge-check-api-1 Stopped 
 Container birka-edge-check-api-1 Removing 
 Container birka-edge-check-api-1 Removed 
 Container birka-edge-check-db-1 Stopping 
 Container birka-edge-check-db-1 Stopped 
 Container birka-edge-check-db-1 Removing 
 Container birka-edge-check-db-1 Removed 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_db_data Removing 
 Network birka-edge-check_default Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_db_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

- the rehearsal stopped: RuntimeError("owner click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('article', { name: 'Список None', exact: true }).getByRole('button', { name: 'Відкрити', exact: true })\n")
