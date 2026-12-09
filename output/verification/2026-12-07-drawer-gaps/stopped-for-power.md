# Rehearsal: the drawer's gaps of 2026-12-07

Main at `115c4055`; started 2026-12-08 00:30:34 Kyiv. The counts are to cross 2026-12-09 06:00. Compose project `birka-edge-check`; test secrets; no way out of the compose network but Caddy's loopback. Telegram is a stand-in on that network (`api.telegram.org`, a rehearsal's own certificate authority trusted by the watcher's container beside certifi's). The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without a Telegram version.

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 115c4055`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 10.9 s)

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
 Container birka-edge-check-ops-run-58367f9d2061 Creating 
 Container birka-edge-check-ops-run-58367f9d2061 Created 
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
 Volume birka-edge-check_caddy_config Creating 
 Container birka-edge-check-api-1 Creating 
 Volume birka-edge-check_web_dist Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_caddy_config Created 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-telegram-1 Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-caddy-1 Creating 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-caddy-1 Created 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-telegram-1 Starting 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-telegram-1 Started 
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

# The shop: step 6 with the child's warehouse, step 7

**6. The seed, with the flag** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-883d67d25e77 Creating 
 Container birka-edge-check-api-run-883d67d25e77 Created 
seed complete for organization a9a9bde1-c028-4496-b6f9-0aad616b7ba0
```

**7. Ліна, a manager of SECOND; Тетяна, a seller of SECOND; Оксана, a seller of MAIN** — held (exit 0, 3.1 s)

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
Container birka-edge-check-api-run-a2018e6190bf Creating 
 Container birka-edge-check-api-run-a2018e6190bf Created 
2026-12-07 22:30:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=f9f88f1d-c527-4f84-9d35-cdd4f75ee2f2 role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-3036729e78f4 Creating 
 Container birka-edge-check-api-run-3036729e78f4 Created 
2026-12-07 22:30:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=b21e7ca2-4ee4-4e44-9dec-5bf22529821f role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-335477868c45 Creating 
 Container birka-edge-check-api-run-335477868c45 Created 
2026-12-07 22:30:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=7c57bc0b-a8f9-4e5f-87da-0ad710f10765 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-6725dbb5fc75 Creating 
 Container birka-edge-check-api-run-6725dbb5fc75 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

**The watcher's container asks the stand-in Telegram who the bot is (the app's `check_bot`)** — ran (exit 0, 1.6 s)

```sh
docker compose exec -T backup-watch python -c "import asyncio, os; from app.modules.telegram.messages import check_bot; asyncio.run(check_bot(os.environ['BIRKA_TELEGRAM_BOT_TOKEN'])); print('getMe answered')"
```

```
getMe answered
```

- held: the watcher reaches the stand-in Telegram over TLS, as it would reach Telegram

Through the API: Марсель чорний 48, 50, 52, four of each in the child's warehouse, three of each in the shared one. The child's: {'Марсель чорний чорний 48': 4, 'Марсель чорний чорний 50': 4, 'Марсель чорний чорний 52': 4}; the shared: {'Марсель чорний чорний 48': 3, 'Марсель чорний чорний 50': 3, 'Марсель чорний чорний 52': 3}

# Part 0. The business day of 07.12, from 00:30: the first counts

- held: 00:30 SECOND's first count, 500, by Тетяна: «Перший підрахунок записано»

- held: 00:31 MAIN's first count, 300, by Оксана: «Перший підрахунок записано»

- held: 00:31 Тетяна sells Марсель 48 from the child's warehouse at SECOND, 2 100 cash

- held: 00:31 Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 300 cash

The pages' console errors: {'tetiana': [], 'oksana': []}

The stand-in's calls so far: [('getMe', None)]
