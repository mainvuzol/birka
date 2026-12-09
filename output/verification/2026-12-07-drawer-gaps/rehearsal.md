# Rehearsal: the drawer's gaps of 2026-12-07

Main at `115c4055`; started 2026-12-08 00:46:45 Kyiv. The counts are to cross 2026-12-09 06:00. Compose project `birka-edge-check`; test secrets; no way out of the compose network but Caddy's loopback. Telegram is a stand-in on that network (`api.telegram.org`, a rehearsal's own certificate authority trusted by the watcher's container beside certifi's). The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without a Telegram version.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 10.7 s)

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
 Container birka-edge-check-ops-run-e58a4b46a635 Creating 
 Container birka-edge-check-ops-run-e58a4b46a635 Created 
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
 Container birka-edge-check-telegram-1 Creating 
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_config Created 
 Volume birka-edge-check_caddy_data Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-telegram-1 Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-caddy-1 Creating 
 Container birka-edge-check-caddy-1 Created 
 Container birka-edge-check-telegram-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-telegram-1 Started 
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
Container birka-edge-check-api-run-54a0abc1e044 Creating 
 Container birka-edge-check-api-run-54a0abc1e044 Created 
seed complete for organization da948250-918c-472e-bb78-849b850cfcb4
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
Container birka-edge-check-api-run-fb1ebc2bfb7d Creating 
 Container birka-edge-check-api-run-fb1ebc2bfb7d Created 
2026-12-07 22:47:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=15654520-bc3e-4224-b61b-471c7b22550e role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-e0b0f4088c89 Creating 
 Container birka-edge-check-api-run-e0b0f4088c89 Created 
2026-12-07 22:47:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=c1db1bdb-5a2b-44b3-aa9f-caa4a512a0fa role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-c171412d5b1b Creating 
 Container birka-edge-check-api-run-c171412d5b1b Created 
2026-12-07 22:47:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=61086534-76e4-481c-8c62-b6b8e5925534 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-cc55c8852e97 Creating 
 Container birka-edge-check-api-run-cc55c8852e97 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

**The watcher's container asks the stand-in Telegram who the bot is (the app's `check_bot`)** — ran (exit 0, 1.5 s)

```sh
docker compose exec -T backup-watch python -c "import asyncio, os; from app.modules.telegram.messages import check_bot; asyncio.run(check_bot(os.environ['BIRKA_TELEGRAM_BOT_TOKEN'])); print('getMe answered')"
```

```
getMe answered
```

- held: the watcher reaches the stand-in Telegram over TLS, as it would reach Telegram

Through the API: Марсель чорний 48, 50, 52, four of each in the child's warehouse, three of each in the shared one. The child's: {'Марсель чорний чорний 48': 4, 'Марсель чорний чорний 50': 4, 'Марсель чорний чорний 52': 4}; the shared: {'Марсель чорний чорний 48': 3, 'Марсель чорний чорний 50': 3, 'Марсель чорний чорний 52': 3}

# Part 0. The business day of 07.12, from 00:47: the first counts

- held: 00:47 SECOND's first count, 500, by Тетяна: «Перший підрахунок записано»

- held: 00:47 MAIN's first count, 300, by Оксана: «Перший підрахунок записано»

- held: 00:47 Тетяна sells Марсель 48 from the child's warehouse at SECOND, 2 100 cash

- held: 00:47 Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 300 cash

The pages' console errors: {'tetiana': [], 'oksana': []}

The stand-in's calls so far: [('getMe', None)]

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

**The stand started again; readiness through Caddy** — held (exit 0, 10.8 s)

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

# Part 1. The business day of 08.12, from 2026-12-08 09:00: trade, no close

- held: 09:00 Тетяна sells Марсель 50 from the child's warehouse at SECOND, 2 200 cash

- held: 09:00 Оксана sells Марсель 48 from the shared warehouse at MAIN, 2 400 cash

- held: 09:00 Ліна gives 150 out of SECOND's drawer for packets (through the API) (201)

SECOND's drawer as its phone reads it: last close 2026-12-07, closed today False, may close True, unclosed days []

- held: SECOND: not closed today, may be closed, no day unclosed yet (the first count's day had it)

MAIN's drawer as its phone reads it: last close 2026-12-07, closed today False, may close True, unclosed days []

- held: MAIN: not closed today, may be closed, no day unclosed yet (the first count's day had it)

The pages' console errors: {'tetiana': [], 'oksana': []}

Nobody closes either drawer this business day. The stand-in's calls so far: [('getMe', None), ('sendMessage', '700000401'), ('sendMessage', '700000401')]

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

**The stand started again; readiness through Caddy** — held (exit 0, 10.7 s)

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

# Part 2. Across 06:00 of 2026-12-09: counted in the business day of 08.12, sent in that of 09.12

Oксана's banner: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Продаж Замовлення Каса Ще Каса Магазин на Ринку · Оксана Каса відкрита · останнє закриття 08.12, 00:47 · Оксана Ще не підтверджено Підрахунок ще не підтверджено Підрахунок 5 000,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші `

- held: 05:44:04 Оксана counts MAIN's drawer, 5 000, with no network: «Підрахунок ще не підтверджено», kept

Ліна's banner: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин у ТЦ · Ліна Каса відкрита · останнє закриття 08.12, 00:47 · Тетяна Ще не підтверджено Підрахунок ще не підтверджено Підрахунок 4 550,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки че`

- held: 05:53:31 Ліна counts SECOND's drawer, 4 550 (it should hold 4 650), with no network: kept, before 06:00

Both phones back on the network at 06:00:22: Оксана's count 978 s old, Ліна's 410 s

Ліна's page: `Сьогодні Продаж Замовлення Гроші Ще ← Каса Касу закрито Магазин у ТЦ · Ліна · закриття 09.12 Мало бути 4 650,00 грн Порахували 4 550,00 грн Нестача 100,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Не закрито: 08.12 — цей день увійшов у це закриття. На початку 500,00 грн Готівкою отримано 4 300,00 грн Готівкою повернено 0,00 грн Видано з каси 150,00 грн Внесено в касу 0,00 грн Пояснено: 0,00 грн. Не пояснено: −100,00 грн. Підрахунок записано один раз. Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

Оксана's page: `Продаж Замовлення Каса Ще Каса Магазин на Ринку · Оксана Каса відкрита · останнє закриття 08.12, 00:47 · Оксана Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття`

> **Finding:** the rehearsal stopped: RuntimeError('GET /api/v1/cash/closes?store_id=3249cf2f-4895-46d4-928a-e7604d7781b9&date_from=2026-12-07&date_to=2026-12-09: 401 {"code":"SESSION_EXPIRED","message":"Session has expired"}')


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
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_web_dist Removing 
 Network birka-edge-check_edge Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_db_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

- the rehearsal stopped: RuntimeError('GET /api/v1/cash/closes?store_id=3249cf2f-4895-46d4-928a-e7604d7781b9&date_from=2026-12-07&date_to=2026-12-09: 401 {"code":"SESSION_EXPIRED","message":"Session has expired"}')
