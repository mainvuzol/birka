# Rehearsal: a count kept across 06:00, read through the API, and the same day's next close

Main at `55ab96c`; started 2026-12-09 23:02:04 Kyiv, in the business day of 09.12. The count is to cross 2026-12-10 06:00. Compose project `birka-edge-check`; test secrets; no way out of the compose network but Caddy's loopback. Telegram is a stand-in on that network (`api.telegram.org`, a rehearsal's own certificate authority trusted by the watcher's container beside certifi's). The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without a Telegram version.

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 55ab96c`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 16.8 s)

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
 Container birka-edge-check-ops-run-fc9ac6ea44a5 Creating 
 Container birka-edge-check-ops-run-fc9ac6ea44a5 Created 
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
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_web_dist Creating 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_caddy_config Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-caddy-1 Creating 
 Container birka-edge-check-telegram-1 Created 
 Container birka-edge-check-caddy-1 Created 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-telegram-1 Starting 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-telegram-1 Started 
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
Container birka-edge-check-api-run-3dcfe246fb47 Creating 
 Container birka-edge-check-api-run-3dcfe246fb47 Created 
seed complete for organization 511b4d9d-fb1d-45e0-8393-1a4fa7592c9d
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
Container birka-edge-check-api-run-0bad743d9d13 Creating 
 Container birka-edge-check-api-run-0bad743d9d13 Created 
2026-12-09 21:02:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=61dbb1aa-4267-41eb-948f-53c44840341d role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-d440d7d6a1aa Creating 
 Container birka-edge-check-api-run-d440d7d6a1aa Created 
2026-12-09 21:02:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=ac872885-92a1-4179-a268-c9624c871c60 role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-20408a3047b5 Creating 
 Container birka-edge-check-api-run-20408a3047b5 Created 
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

# Part 0. The business day of 09.12: the first count, moved to 08.12; trade; no close

- held: 23:02 SECOND's first count, 500, by Тетяна: «Перший підрахунок записано»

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
2026-12-08|2026-12-08 21:02:33.770183+00|t|500.00
```

- held: the first count is now of 08.12

- held: 23:02 Тетяна sells Марсель 48 from the child's warehouse, 2 100 cash

- held: 23:02 Ліна gives 150 out of the drawer for packets (through the API) (201)

The drawer as Тетяна's phone reads it: last close 2026-12-08, closed today False, may close True, unclosed days []

- held: last closed 08.12, not closed today, may be closed

The page's console errors: []

Nobody closes the drawer this business day.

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
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58443 
{"status":"ready"}
```

# Part 1. Across 06:00 of 2026-12-10: counted in the business day of 09.12, sent in that of 10.12

Тетяна's banner: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Продаж Замовлення Каса Ще Каса Магазин у ТЦ · Тетяна Каса відкрита · останнє закриття 08.12, 23:02 · Тетяна Ще не підтверджено Підрахунок ще не підтверджено Підрахунок 2 350,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії `

- held: 05:53:32 Тетяна counts the drawer, 2 350 (it should hold 2 450), with no network: kept, before 06:00

Тетяна's phone back on the network at 06:00:22: her count 411 s old

Тетяна's page: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин у ТЦ · Тетяна · закриття 10.12 Мало бути 2 450,00 грн Порахували 2 350,00 грн Нестача 100,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Не закрито: 09.12 — цей день увійшов у це закриття. Підрахунок записано один раз. Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

The store's closes, through the API: [{'id': '5c7b600a-2a65-40d8-aef4-a4acd5cf4dc0', 'store_id': '68cb4aa3-2db2-41ee-a25a-d2873bdb8cd7', 'store_name': 'Магазин у ТЦ', 'number': 2, 'business_day': '2026-12-10', 'closed_at': '2026-12-10T04:00:22.669159Z', 'closed_by': 'Тетяна', 'mine': False, 'opening': False, 'since': '2026-12-08T21:02:33.770183Z', 'counted': '2350.00', 'expected': '2450.00', 'difference': '-100.00', 'card': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'transfer': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'unclosed_days': ['2026-12-09'], 'reason': None, 'reason_by': None, 'reason_required': True, 'opening_float': '500.00', 'cash_in': '2100.00', 'cash_out': '0.00', 'taken_out': '150.00', 'put_in': '0.00', 'cash_corrected': '0.00', 'prepaid_transfer': '0.00', 'carrier_cod': '0.00', 'not_stated': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'explained': '0.00', 'unexplained': '-100.00', 'explanations': []}, {'id': 'a6792288-f9fe-42a1-ae55-dd4b364cbbc1', 'store_id': '68cb4aa3-2db2-41ee-a25a-d2873bdb8cd7', 'store_name': 'Магазин у ТЦ', 'number': 1, 'business_day': '2026-12-08', 'closed_at': '2026-12-08T21:02:33.770183Z', 'closed_by': 'Тетяна', 'mine': False, 'opening': True, 'since': None, 'counted': '500.00', 'expected': None, 'difference': None, 'card': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'transfer': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'unclosed_days': [], 'reason': None, 'reason_by': None, 'reason_required': False, 'opening_float': None, 'cash_in': '0.00', 'cash_out': '0.00', 'taken_out': '0.00', 'put_in': '0.00', 'cash_corrected': '0.00', 'prepaid_transfer': '0.00', 'carrier_cod': '0.00', 'not_stated': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00', 'net': '0.00'}, 'explained': '0.00', 'unexplained': None, 'explanations': []}]

- held: the count taken at 05:53:32 is the close of 10.12: Тетяна, 2 350 counted, 2 450 expected, −100; the day nobody closed: 09.12, the day it was counted in

Its moment: closed_at 2026-12-10 06:00:22 Kyiv; the count was taken 05:53:32. Its period: opening 500.00, cash in 2100.00, taken out 150.00

- held: its moment is the server's, 06:00:22, after 06:00; its period holds the first count's 500, the 2 100 sold and the 150 given out

The bot's message about the close: {'at': 1796875270.9552386, 'method': 'sendMessage', 'chat_id': '700000401', 'text': 'Каса «Магазин у ТЦ», 10.12: нестача 100,00 грн.\nПідрахунок: Тетяна, 06:00 — 2350,00 грн; мало бути 2450,00 грн.\nПричина: «Дала зайву решту».\nНе закрито: 09.12 — цей день увійшов у це закриття.', 'disable_notification': 'true'}

- held: the bot tells the owner of it, with «Не закрито: 09.12 — цей день увійшов у це закриття.»

# Part 2. The business day of 10.12: trade goes on; the next close

- held: 06:01 Тетяна sells Марсель 50, 2 200 cash, after the close

Тетяна's «Каса»: `Продаж Замовлення Каса Ще Каса Магазин у ТЦ · Тетяна Сьогодні закрито о 06:00 · Тетяна Мало бути 2 450,00 грн · Порахували 2 350,00 грн · Нестача 100,00 грн Причина: «Дала зайву решту» · Тетяна Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття`; «Закрити касу» buttons: 0

The drawer as her phone reads it: last close 2026-12-10, closed today True, may close True, unclosed days []

- DID NOT HOLD: 06:01 the drawer reads closed today and may not be closed; «Каса» offers no «Закрити касу»

> **Finding:** 06:01 the drawer reads closed today and may not be closed; «Каса» offers no «Закрити касу»


A second close of 10.12, through the API: 422 {"code": "VALIDATION_ERROR", "message": "The drawer was already closed this business day", "details": {"reason": "ALREADY_CLOSED_TODAY", "recorded": false, "closed_at": "2026-12-10T04:00:22.669159+00:00", "closed_by": "Тетяна"}}

- held: a second close of 10.12 is refused, 422 ALREADY_CLOSED_TODAY: the day's trade after 06:00 waits for the next business day's close

The store's «Закриття» on the owner's phone:

```
- list "Закриття каси":
  - listitem "Закриття 10.12":
    - button "10.12 · Тетяна Нестача 100,00 грн 06:00 · порахували 2 350,00 · мало бути 2 450,00"
  - listitem "09.12 — не закрито": 09.12 Не закрито
  - listitem "Закриття 08.12":
    - button "08.12 · Тетяна Перший підрахунок 23:02 · порахували 500,00"
```

- held: the owner's «Закриття»: the close of 10.12, 09.12 «не закрито», the first count of 08.12

Every message the bot sent in the run: [('10.12 05:40:09', '700000401', 'true', '⚠️ Резервне копіювання ще не налаштоване: на сервері немає жодної копії бази. Якщо сервер зламається, дані магазину буде втрачено.'), ('10.12 06:01:10', '700000401', 'true', 'Каса «Магазин у ТЦ», 10.12: нестача 100,00 грн.\nПідрахунок: Тетяна, 06:00 — 2350,00 грн; мало бути 2450,00 грн.\nПричина: «Дала зайву решту».\nНе закрито: 09.12 — цей день увійшов у це закриття.')]

The pages' console errors: {'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'owner': []}

**Removed** — ran (exit 0, 3.4 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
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
 Container birka-edge-check-telegram-1 Stopped 
 Container birka-edge-check-telegram-1 Removing 
 Container birka-edge-check-telegram-1 Removed 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_web_dist Removing 
 Network birka-edge-check_default Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

- 06:01 the drawer reads closed today and may not be closed; «Каса» offers no «Закрити касу»
