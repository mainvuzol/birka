# Rehearsal: the second store's drawer across 06:00

Main at `cc2a256d`; started 2026-12-07 01:52:37 Kyiv, the next business day beginning 2026-12-07 06:00. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without a Telegram version. The server is built and the shop made first, then the run waits for 30 minutes before 06:00: this Mac was to lose its power and network from 04:00 that night, and the build needs the network.

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout cc2a256d`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 15.7 s)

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
 Container birka-edge-check-ops-run-882d6c63e193 Creating 
 Container birka-edge-check-ops-run-882d6c63e193 Created 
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
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_web_dist Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-api-1 Creating 
 Container birka-edge-check-backup-watch-1 Creating 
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

# The shop: step 6 with the child's warehouse, step 7

**6. The seed, with the flag** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-9567e8dafea7 Creating 
 Container birka-edge-check-api-run-9567e8dafea7 Created 
seed complete for organization 20cf5111-27f0-4108-8cad-f47420b8079a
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
Container birka-edge-check-api-run-6579aef4953c Creating 
 Container birka-edge-check-api-run-6579aef4953c Created 
2026-12-06 23:53:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=03f18ef3-6783-4cee-bf52-221e70444a86 role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-6cfe1b239fa1 Creating 
 Container birka-edge-check-api-run-6cfe1b239fa1 Created 
2026-12-06 23:53:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=766cc888-8d31-4fd7-a4ec-c58cf920ce15 role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-309fc5b48648 Creating 
 Container birka-edge-check-api-run-309fc5b48648 Created 
2026-12-06 23:53:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=e90e6543-dc5c-428e-92b4-c7c021102915 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-d6268e867dd6 Creating 
 Container birka-edge-check-api-run-d6268e867dd6 Created 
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

The server stood ready and waited; the phones open at 2026-12-07 05:30:00 Kyiv, the next business day beginning 2026-12-07 06:00.

# Part 1. Before 06:00: the business day of 06.12

- held: 05:30 Тетяна sells Марсель 48 from the child's warehouse at SECOND, 2 100 cash

- held: 05:30 Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 300 cash

- held: 05:30 SECOND's first count, 500: «Перший підрахунок записано»

- held: 05:30 MAIN's first count, 300: «Перший підрахунок записано»

- held: 05:30 after its first count, still before 06:00, Тетяна sells Марсель 50 from the child's warehouse, 2 200 cash

The closes so far: {'SECOND': [('2026-12-06', True, '500.00')], 'MAIN': [('2026-12-06', True, '300.00')]}

- held: part 1 done 1788 s before 06:00

# Part 2. After 06:00: the business day of 07.12, from 06:00:24

SECOND's drawer as Тетяна's phone reads it after 06:00: {'next_is_opening': False, 'closed_today': False, 'may_close': True, 'unclosed_days': [], 'last_close': '2026-12-06'}

- held: after 06:00 the drawer's last close is the first count of the day before; not closed today; Тетяна may close it

- held: 06:00 Тетяна sells Марсель 48 from the shared warehouse at SECOND, 2 400 cash

- held: 06:00 Тетяна sells Марсель 52 from the child's warehouse by card, 2 500 (through the API) (201)

- held: 06:00 Тетяна takes back the Марсель 50 sold before 06:00: 2 200 cash given back

- held: 150 given out of SECOND's drawer for expenses (through the API) (201)

- held: 06:00 Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 600 cash

SECOND's close, as the page says it: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Тетяна · закриття 07.12 Мало бути 2 750,00 грн Порахували 2 750,00 грн Збіглося до копійки Картка звірте з чеком терміналу 2 500,00 грн Переказ 0,00 грн Готово`

MAIN's close, as the page says it: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 07.12 Мало бути 2 900,00 грн Порахували 2 900,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: 06:00 SECOND closes with 2 750 counted: «Касу закрито», «Збіглося до копійки»

- held: 06:00 MAIN closes with 2 900 counted: «Касу закрито», «Збіглося до копійки»

# Part 3. The closes read back

SECOND's closes: [('2026-12-07', False, '2750.00'), ('2026-12-06', True, '500.00')]; the last: {'business_day': '2026-12-07', 'opening': False, 'opening_float': '500.00', 'cash_in': '4600.00', 'cash_out': '2200.00', 'taken_out': '150.00', 'put_in': '0.00', 'expected': '2750.00', 'counted': '2750.00', 'difference': '0.00', 'card': {'came_in': '2500.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '2500.00'}}

- held: SECOND: the first count is the day before 06:00's, the close the new day's; it should hold 2750 and holds it

MAIN's closes: [('2026-12-07', False, '2900.00'), ('2026-12-06', True, '300.00')]; the last: {'business_day': '2026-12-07', 'opening': False, 'opening_float': '300.00', 'cash_in': '2600.00', 'cash_out': '0.00', 'taken_out': '0.00', 'put_in': '0.00', 'expected': '2900.00', 'counted': '2900.00', 'difference': '0.00', 'card': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}}

- held: MAIN: the first count is the day before 06:00's, the close the new day's; it should hold 2900 and holds it

- held: SECOND's period: 500 at its start; 4 600 taken in cash, the sale after its first count (before 06:00) and the one after 06:00; 2 200 given back; 150 out; the sale before its first count in no period's sum; MAIN's sales in none of SECOND's

A second close of SECOND the same business day, through the API: 422 {"code": "VALIDATION_ERROR", "message": "The drawer was already closed this business day", "details": {"reason": "ALREADY_CLOSED_TODAY", "recorded": false, "closed_at": "2026-12-07T04:00:30.926241+00:00", "closed_by": "Тетяна"}}

- held: a second close the same business day is refused

Тетяна's «Каса» after the close: ['- heading "Касу закрито" [level=1]']

The pages' console errors: {'tetiana': [], 'oksana': []}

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
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_web_dist Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

## Findings

None.
