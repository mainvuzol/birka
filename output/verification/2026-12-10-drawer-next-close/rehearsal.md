# Rehearsal: the next business day's close, holding the trade after a close; a difference under 1 грн

Main at `2e5978d`; started 2026-12-10 20:29:07 Kyiv, in the business day of 10.12. The next close is to be made at 2026-12-11 07:00. Compose project `birka-edge-check`; test secrets; no way out of the compose network but Caddy's loopback. Telegram is a stand-in on that network (`api.telegram.org`, a rehearsal's own certificate authority trusted by the watcher's container beside certifi's). The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without a Telegram version.

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 2e5978d`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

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
 Container birka-edge-check-ops-run-1c2a39153445 Creating 
 Container birka-edge-check-ops-run-1c2a39153445 Created 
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
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_web_dist Creating 
 Volume birka-edge-check_caddy_config Created 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-caddy-1 Creating 
 Container birka-edge-check-telegram-1 Created 
 Container birka-edge-check-caddy-1 Created 
 Container birka-edge-check-telegram-1 Starting 
 Container birka-edge-check-db-1 Waiting 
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

# The shop: step 6 with the child's warehouse, step 7

**6. The seed, with the flag** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-2b48c88bcc50 Creating 
 Container birka-edge-check-api-run-2b48c88bcc50 Created 
seed complete for organization 636d24a0-b28c-4791-95bc-d92654789429
```

**7. Ліна, a manager of SECOND; Тетяна, a seller of SECOND** — held (exit 0, 2.3 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 \
  --store SECOND --role MANAGER --name "Ліна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000403 \
  --store SECOND --role SELLER --name "Тетяна"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-fa818da68058 Creating 
 Container birka-edge-check-api-run-fa818da68058 Created 
2026-12-10 18:29:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=ee1f0c3a-6cbb-411e-b1a5-c2699d170335 role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-92270e818007 Creating 
 Container birka-edge-check-api-run-92270e818007 Created 
2026-12-10 18:29:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=53917ca7-73bf-437a-9598-95220f0c1cd1 role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-6a993a8c4ef4 Creating 
 Container birka-edge-check-api-run-6a993a8c4ef4 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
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

Through the API: Марсель чорний 48, 50, 52, four of each in the child's warehouse: {'Марсель чорний чорний 48': 4, 'Марсель чорний чорний 50': 4, 'Марсель чорний чорний 52': 4}

# Part 0. The business day of 10.12: the first count, moved to 09.12; a sale; the close; a sale after it

- held: 20:29 SECOND's first count, 500, by Тетяна: «Перший підрахунок записано»

**Staged: the first count moved one business day back (the one thing staged)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -v ON_ERROR_STOP=1' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT business_day, closed_at, is_opening, counted FROM cash_close;
SQL
```

```
SET
UPDATE 1
2026-12-09|2026-12-09 18:29:29.463845+00|t|500.00
```

- held: the first count is now of 09.12

- held: 20:29 Тетяна sells Марсель 48 from the child's warehouse, 2 100 cash

Тетяна's page after her count: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Тетяна · закриття 10.12 Мало бути 2 600,00 грн Порахували 2 600,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: 20:29 Тетяна closes the drawer: the close of 10.12, 2 600 counted, as expected (500 + 2 100)

- held: 20:29 Тетяна sells Марсель 50, 2 200 cash, after the close

The drawer as her phone reads it: last close 2026-12-10, closed today True, unclosed days []

- held: the drawer reads closed today, by tonight's close; the 2 200 waits for the close of 11.12

The page's console errors: []

**The stand stopped while it waits (the database's volume kept)** — ran (exit 0, 3.2 s)

```sh
docker compose stop
```

```
 Container birka-edge-check-api-1 Stopped 
 Container birka-edge-check-db-1 Stopping 
 Container birka-edge-check-db-1 Stopped 
 Container birka-edge-check-telegram-1 Stopped
```

**The stand started again; readiness through Caddy** — held (exit 0, 10.5 s)

```sh
docker compose start
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

# Part 1. The business day of 11.12: the next close, 0,50 short

07:00 the drawer as her phone reads it: last close 2026-12-10, closed today False, unclosed days []

- held: last closed 10.12, not closed today, no day unclosed

Тетяна's page after her count: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Тетяна · закриття 11.12 Мало бути 4 800,00 грн Порахували 4 799,50 грн Нестача 0,50 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

The store's closes, through the API: [{'id': '9ca60292-12e7-4fb9-941a-4d143c789453', 'store_id': 'd98c6515-3bf2-44bf-88b2-1d7758cdedee', 'store_name': 'Магазин у ТЦ', 'number': 3, 'business_day': '2026-12-11', 'closed_at': '2026-12-11T05:00:13.340884Z', 'closed_by': 'Тетяна', 'mine': False, 'opening': False, 'since': '2026-12-10T18:29:33.473016Z', 'counted': '4799.50', 'expected': '4800.00', 'difference': '-0.50', 'card': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'transfer': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'unclosed_days': [], 'reason': None, 'reason_by': None, 'reason_required': False, 'opening_float': '2600.00', 'cash_in': '2200.00', 'cash_out': '0.00', 'taken_out': '0.00', 'put_in': '0.00', 'cash_corrected': '0.00', 'prepaid_transfer': '0.00', 'carrier_cod': '0.00', 'not_stated': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'explained': '0.00', 'unexplained': '-0.50', 'explanations': []}, {'id': '09b8f6bc-aa86-49c9-882f-7d0dac1f7844', 'store_id': 'd98c6515-3bf2-44bf-88b2-1d7758cdedee', 'store_name': 'Магазин у ТЦ', 'number': 2, 'business_day': '2026-12-10', 'closed_at': '2026-12-10T18:29:33.473016Z', 'closed_by': 'Тетяна', 'mine': False, 'opening': False, 'since': '2026-12-09T18:29:29.463845Z', 'counted': '2600.00', 'expected': '2600.00', 'difference': '0.00', 'card': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'transfer': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'unclosed_days': [], 'reason': None, 'reason_by': None, 'reason_required': False, 'opening_float': '500.00', 'cash_in': '2100.00', 'cash_out': '0.00', 'taken_out': '0.00', 'put_in': '0.00', 'cash_corrected': '0.00', 'prepaid_transfer': '0.00', 'carrier_cod': '0.00', 'not_stated': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'explained': '0.00', 'unexplained': '0.00', 'explanations': []}, {'id': '9fd0dc67-e027-4f4d-ac9c-7b31423f1a7c', 'store_id': 'd98c6515-3bf2-44bf-88b2-1d7758cdedee', 'store_name': 'Магазин у ТЦ', 'number': 1, 'business_day': '2026-12-09', 'closed_at': '2026-12-09T18:29:29.463845Z', 'closed_by': 'Тетяна', 'mine': False, 'opening': True, 'since': None, 'counted': '500.00', 'expected': None, 'difference': None, 'card': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'transfer': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'unclosed_days': [], 'reason': None, 'reason_by': None, 'reason_required': False, 'opening_float': None, 'cash_in': '0.00', 'cash_out': '0.00', 'taken_out': '0.00', 'put_in': '0.00', 'cash_corrected': '0.00', 'prepaid_transfer': '0.00', 'carrier_cod': '0.00', 'not_stated': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'explained': '0.00', 'unexplained': None, 'explanations': []}]

- held: the close of 11.12 holds the trade after tonight's: its period from tonight's close, its float tonight's 2 600, the 2 200 sold after it in, 4 800 expected; no day unclosed

- held: 0,50 short is recorded; no reason is asked, on the page or by the API (G41)

Messages since then: []

- held: 17 minutes on, the bot has told nobody of it (G41)

The store's «Закриття» on the owner's phone:

```
- list "Закриття каси":
  - listitem "Закриття 11.12":
    - button "11.12 · Тетяна Нестача 0,50 грн 07:00 · порахували 4 799,50 · мало бути 4 800,00"
  - listitem "Закриття 10.12":
    - button "10.12 · Тетяна Збіглося 20:29 · порахували 2 600,00 · мало бути 2 600,00"
  - listitem "Закриття 09.12":
    - button "09.12 · Тетяна Перший підрахунок 20:29 · порахували 500,00"
```

- held: the owner's «Закриття»: the closes of 11.12 and 10.12, the first count of 09.12, no day unclosed

Every message the bot sent in the run: [('11.12 07:00:09', '700000401', 'true', '⚠️ Резервне копіювання ще не налаштоване: на сервері немає жодної копії бази. Якщо сервер зламається, дані магазину буде втрачено.')]

The pages' console errors: {'tetiana': [], 'owner': []}

**Removed** — ran (exit 0, 3.4 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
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
 Container birka-edge-check-telegram-1 Stopped 
 Container birka-edge-check-telegram-1 Removing 
 Container birka-edge-check-telegram-1 Removed 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_data Removing 
 Network birka-edge-check_default Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_db_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

None.
