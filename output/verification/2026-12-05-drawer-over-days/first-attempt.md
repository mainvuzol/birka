# Rehearsal: the second store's drawer across 06:00

Main at `3a45e9a2`; started 2026-12-05 05:29:59 Kyiv, the next business day beginning 2026-12-05 06:00. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without a Telegram version.

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 3a45e9a2`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 11.3 s)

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
 Container birka-edge-check-ops-run-9be30c175d78 Creating 
 Container birka-edge-check-ops-run-9be30c175d78 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

- held: `alembic check` finds nothing; `scripts.app_role` creates birka_app

**4. Start; readiness through Caddy (-k: the local certificate)** — held (exit 0, 3.1 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-api-1 Creating 
 Volume birka-edge-check_web_dist Creating 
 Volume birka-edge-check_caddy_config Creating 
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_config Created 
 Volume birka-edge-check_caddy_data Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-caddy-1 Creating 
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

# The shop: step 6 with the child's warehouse, step 7

**6. The seed, with the flag** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-e31212b97f7b Creating 
 Container birka-edge-check-api-run-e31212b97f7b Created 
seed complete for organization b7a137a3-894d-4406-92fa-b4838bda0ec7
```

**7. Ліна, a manager of SECOND; Тетяна, a seller of SECOND; Оксана, a seller of MAIN** — held (exit 0, 3.0 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 \
  --store SECOND --role MANAGER --name "Ліна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000403 \
  --store SECOND --role SELLER --name "Тетяна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 \
  --store MAIN --role SELLER --name "Оксана"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-bc915507e9e4 Creating 
 Container birka-edge-check-api-run-bc915507e9e4 Created 
2026-12-05 03:30:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=45d63850-5469-4932-bdb7-989fb1ae4681 role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-ad8d6527d002 Creating 
 Container birka-edge-check-api-run-ad8d6527d002 Created 
2026-12-05 03:30:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=03fd7ef6-3b8b-4e3c-861a-043fae5f1412 role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-ff10f8a78a54 Creating 
 Container birka-edge-check-api-run-ff10f8a78a54 Created 
2026-12-05 03:30:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=0b4bf735-f89d-4097-8a7f-37e0a3c8f372 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-2ee4b25e90bb Creating 
 Container birka-edge-check-api-run-2ee4b25e90bb Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

Through the API: Марсель чорний 48, 50, 52, four of each in the child's warehouse; 48 and 52, two each in the shared one. The child's: {'Марсель чорний чорний 48': 4, 'Марсель чорний чорний 50': 4, 'Марсель чорний чорний 52': 4}; the shared: {'Марсель чорний чорний 48': 2, 'Марсель чорний чорний 52': 2}

# Part 1. Before 06:00: the business day of 04.12

- held: 05:30 Тетяна sells Марсель 48 from the child's warehouse at SECOND, 2 100 cash

- held: 05:30 Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 300 cash

- held: 05:30 SECOND's first count, 500: «Перший підрахунок записано»

- held: 05:30 MAIN's first count, 300: «Перший підрахунок записано»

- held: 05:30 after its first count, still before 06:00, Тетяна sells Марсель 50 from the child's warehouse, 2 200 cash

The closes so far: {'SECOND': [('2026-12-04', True, '500.00')], 'MAIN': [('2026-12-04', True, '300.00')]}

- held: part 1 done 1766 s before 06:00

# Part 2. After 06:00: the business day of 05.12, from 06:00:20

- held: 06:00 Тетяна sells Марсель 48 from the shared warehouse at SECOND, 2 400 cash

- held: 06:00 Тетяна sells Марсель 52 from the child's warehouse by card, 2 500 (through the API) (201)

- held: 06:00 Тетяна takes back the Марсель 50 sold before 06:00: 2 200 cash given back

> **Finding:** the rehearsal stopped: IndexError('list index out of range')


**Removed** — ran (exit 0, 1.3 s)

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
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_caddy_data Removing 
 Network birka-edge-check_edge Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_data Removed 
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

## Findings

- the rehearsal stopped: IndexError('list index out of range')
