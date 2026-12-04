# Rehearsal: the second store's screens

Main at `385188b4`; started 2026-12-04 23:09:02 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 10.4 s)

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
 Container birka-edge-check-ops-run-f5289f5dbd78 Creating 
 Container birka-edge-check-ops-run-f5289f5dbd78 Created 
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
 Container birka-edge-check-api-1 Creating 
 Volume birka-edge-check_web_dist Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Creating 
 Network birka-edge-check_edge Creating 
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
Container birka-edge-check-api-run-ecf3a93d92df Creating 
 Container birka-edge-check-api-run-ecf3a93d92df Created 
seed complete for organization d2b45ffa-da6e-4870-97b9-c3fcea1d1781
```

**7. The owner's own role in SECOND; Ліна, a manager of SECOND; Тетяна, a seller of SECOND; Марко, a seller of both; Галина, a manager of every store** — held (exit 0, 5.4 s)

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
 Container birka-edge-check-api-run-70bcf6e90b12 Creating 
 Container birka-edge-check-api-run-70bcf6e90b12 Created 
2026-12-04 21:09:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=eb88b991-d786-4feb-b3a2-8b864b6a3bda role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-8e05d3734c36 Creating 
 Container birka-edge-check-api-run-8e05d3734c36 Created 
2026-12-04 21:09:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=bb8c3026-ecff-4eac-a1a2-208db1440a3d role=SELLER
granted: 700000408 is SELLER in SECOND
 Container birka-edge-check-api-run-ccfec1d207b5 Creating 
 Container birka-edge-check-api-run-ccfec1d207b5 Created 
2026-12-04 21:09:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=f305fde7-df42-4b07-b695-046a88f6fbd6 role=SELLER
granted: 700000408 is SELLER in MAIN
 Container birka-edge-check-api-run-eda4d629dff1 Creating 
 Container birka-edge-check-api-run-eda4d629dff1 Created 
2026-12-04 21:09:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=9d3109c6-dea6-4a5e-8b32-ee8c421d2821 role=MANAGER
granted: 700000404 is MANAGER in every store
 Container birka-edge-check-api-run-407a4a5c0fce Creating 
 Container birka-edge-check-api-run-407a4a5c0fce Created 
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
8c140d34-5e14-4a41-8f5b-a4075322af73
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

Ліна created «Марсель чорний» (48, 50, 52) and filled the child's list «Зошит ТЦ, костюми» through SECOND (the API).

# Part 1. The child's list approved on «Початкові залишки», through SECOND

- held: the owner opens it through SECOND and approves it: «Затвердити · 4 шт.», «Так, затвердити», «Затверджено: 4 шт. стали початковим залишком складу «Власний склад другого магазину».»; its sheet said `- dialog "Затвердити «Зошит ТЦ, костюми»?": - heading "Затвердити «Зошит ТЦ, костюми»?" [level=2] - paragraph: 4 шт. - paragraph: стануть початковим залишком складу «Власний склад другого магазину». Скасувати це потім не можна. - list: - li`

Deliveries through the API: 4 of each size to the child's warehouse. On hand: {'Марсель чорний чорний 48': 6, 'Марсель чорний чорний 50': 5, 'Марсель чорний чорний 52': 5}

# Part 2. A stocktake of the child's warehouse, by SECOND's manager

Ліна: «Ще» › «Інвентаризація», «Власний склад другого магазину», «Почати інвентаризацію», «Почати»: ['- heading "Інвентаризація · «Власний склад другого магазину»" [level=1]']

> **Finding:** the rehearsal stopped: RuntimeError('lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole(\'region\', { name: \'Інвентаризація\', exact: true }).getByRole(\'button\', { name: /^50, в обліку/ }).first()\n    - locator resolved to <button type="button" aria-haspopup="dialog" aria-label="50, в обліку 5" class="size-cell count-cell" data-position="e98cdc5b-82d1-40d4-8052-f31b92290ea2:754eee5c-eb42-4402-807c-40d034135770">…</button>\n  - attempting click action\n    2 × waiting for element to be visible, enabled and stable\n      - element is visible, enabled and stable\n      - scrolling into view if needed\n      - done ')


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
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Network birka-edge-check_edge Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

- the rehearsal stopped: RuntimeError('lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole(\'region\', { name: \'Інвентаризація\', exact: true }).getByRole(\'button\', { name: /^50, в обліку/ }).first()\n    - locator resolved to <button type="button" aria-haspopup="dialog" aria-label="50, в обліку 5" class="size-cell count-cell" data-position="e98cdc5b-82d1-40d4-8052-f31b92290ea2:754eee5c-eb42-4402-807c-40d034135770">…</button>\n  - attempting click action\n    2 × waiting for element to be visible, enabled and stable\n      - element is visible, enabled and stable\n      - scrolling into view if needed\n      - done ')
