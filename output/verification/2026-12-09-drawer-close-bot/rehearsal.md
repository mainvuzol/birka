# Rehearsal: the drawer's close, the bot's word, a manager and the owner's view (2026-12-09)

Main at `115c4055`; started 2026-12-09 21:48:36 Kyiv, in the business day of 09.12. Compose project `birka-edge-check`; test secrets; no way out of the compose network but Caddy's loopback. Telegram is a stand-in on that network (`api.telegram.org`, a rehearsal's own certificate authority trusted by the watcher's container beside certifi's). The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without a Telegram version.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 12.4 s)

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
 Container birka-edge-check-ops-run-02094b559c50 Creating 
 Container birka-edge-check-ops-run-02094b559c50 Created 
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
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-telegram-1 Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_caddy_config Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-telegram-1 Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-caddy-1 Creating 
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
Container birka-edge-check-api-run-8c0de251e0c0 Creating 
 Container birka-edge-check-api-run-8c0de251e0c0 Created 
seed complete for organization 3e3b738a-a29c-4391-82f2-a6df1acc774e
```

**7. Ліна, a manager of SECOND; Тетяна, a seller of SECOND; Оксана, a seller of MAIN** — held (exit 0, 3.2 s)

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
Container birka-edge-check-api-run-ec216f228b25 Creating 
 Container birka-edge-check-api-run-ec216f228b25 Created 
2026-12-09 19:48:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=c9d205dd-eaee-4918-b027-3bc079def53d role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-08606155f374 Creating 
 Container birka-edge-check-api-run-08606155f374 Created 
2026-12-09 19:48:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=3de7b5a1-b27b-45d3-8223-6c34f698ffda role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-3832f0871222 Creating 
 Container birka-edge-check-api-run-3832f0871222 Created 
2026-12-09 19:48:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=aae412e9-b04c-4164-be86-a821a783ce9c role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-dcbef728f9b7 Creating 
 Container birka-edge-check-api-run-dcbef728f9b7 Created 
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

# Part 0. The first counts, then moved to 08.12

- held: 21:49 SECOND's first count, 500, by Тетяна: «Перший підрахунок записано»

- held: 21:49 MAIN's first count, 300, by Оксана: «Перший підрахунок записано»

**Staged: both first counts moved one business day back (the one thing staged)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -v ON_ERROR_STOP=1' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT business_day, closed_at, is_opening, counted FROM cash_close ORDER BY counted;
SQL
```

```
SET
UPDATE 2
2026-12-08|2026-12-08 19:49:05.53312+00|t|300.00
2026-12-08|2026-12-08 19:49:03.601208+00|t|500.00
```

- held: both first counts are now of 08.12

SECOND's drawer as its phone reads it: last close 2026-12-08, closed today False, may close True, unclosed days []

- held: SECOND: last closed 08.12, not closed today, may be closed

MAIN's drawer as its phone reads it: last close 2026-12-08, closed today False, may close True, unclosed days []

- held: MAIN: last closed 08.12, not closed today, may be closed

# Part 1. The business day of 09.12: trade

- held: 21:49 Тетяна sells Марсель 48 from the child's warehouse at SECOND, 2 100 cash

- held: 21:49 Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 300 cash

- held: 21:49 Ліна gives 150 out of SECOND's drawer for packets (through the API) (201)

The pages' console errors: {'tetiana': [], 'oksana': []}

# Part 2. Ліна, SECOND's manager, closes its drawer: 100 short, with a reason

Ліна's page: `Сьогодні Продаж Замовлення Гроші Ще ← Каса Касу закрито Магазин у ТЦ · Ліна · закриття 09.12 Мало бути 2 450,00 грн Порахували 2 350,00 грн Нестача 100,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн На початку 500,00 грн Готівкою отримано 2 100,00 грн Готівкою повернено 0,00 грн Видано з каси 150,00 грн Внесено в касу 0,00 грн Пояснено: 0,00 грн. Не пояснено: −100,00 грн. Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

SECOND's closes: [('2026-12-09', False, 'Ліна', '2350.00', '2450.00', '-100.00', []), ('2026-12-08', True, 'Тетяна', '500.00', None, None, [])]

- held: 21:49 Ліна, a manager, closes SECOND's drawer from «Гроші» › «Каса · Магазин у ТЦ»: the close of 09.12, 2 450 expected, 2 350 counted, «Нестача 100,00 грн»

- held: her page asks why, and waits for it: «Чому не збігається? (обов’язково)»

- held: 21:49 Ліна writes why: «Дала зайву решту»; «Причину записано»

Ліна's page after: `Сьогодні Продаж Замовлення Гроші Ще Касу закрито Магазин у ТЦ · Ліна · закриття 09.12 Мало бути 2 450,00 грн Порахували 2 350,00 грн Нестача 100,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Причина: «Дала зайву решту» · Ліна На початку 500,00 грн Готівкою отримано 2 100,00 грн Готівкою повернено 0,00 грн Видано з каси 150,00 грн Внесено в касу 0,00 грн Пояснено: 0,00 грн. Не по`

The message about SECOND's close: {'at': 1796845793.2269094, 'method': 'sendMessage', 'chat_id': '700000401', 'text': 'Каса «Магазин у ТЦ», 09.12: нестача 100,00 грн.\nПідрахунок: Ліна, 21:49 — 2350,00 грн; мало бути 2450,00 грн.\nПричина: «Дала зайву решту».', 'disable_notification': 'true'}

- held: 21:49 the bot tells the owner, silently, of SECOND's shortage, with Ліна's reason, within minutes of it

# Part 3. Оксана closes MAIN's drawer: 50 over, no reason

Оксана's page: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 09.12 Мало бути 2 600,00 грн Порахували 2 650,00 грн Надлишок 50,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

MAIN's closes: [('2026-12-09', False, 'Оксана', '2650.00', '2600.00', '50.00', []), ('2026-12-08', True, 'Оксана', '300.00', None, None, [])]

- held: 21:49 Оксана closes MAIN's drawer: the close of 09.12, 2 600 expected, 2 650 counted, 50 over

Оксана writes no reason; her phone is put off the network and left as it is.

Messages since then: [{'at': 1796846333.1919048, 'method': 'sendMessage', 'chat_id': '700000401', 'text': '⚠️ Резервне копіювання ще не налаштоване: на сервері немає жодної копії бази. Якщо сервер зламається, дані магазину буде втрачено.', 'disable_notification': 'true'}]

- held: no message about MAIN's close in the first 12 minutes, while a reason may still come

The message about MAIN's close: {'at': 1796846753.9777784, 'method': 'sendMessage', 'chat_id': '700000401', 'text': 'Каса «Магазин на Ринку», 09.12: надлишок 50,00 грн.\nПідрахунок: Оксана, 21:49 — 2650,00 грн; мало бути 2600,00 грн.\nПричину не вказано.', 'disable_notification': 'true'}

- held: 22:05, 16 minutes after MAIN's close with no reason, the bot tells the owner, silently: 50 over, «Причину не вказано.»

- held: every message since the closes went to the owner alone ({700000401}); nothing to Ліна or Оксана, who closed

# Part 4. The owner's «Закриття» of each store

SECOND's «Закриття» on the owner's phone:

```
- list "Закриття каси":
  - listitem "Закриття 09.12":
    - button "09.12 · Ліна Нестача 100,00 грн 21:49 · порахували 2 350,00 · мало бути 2 450,00"
  - listitem "Закриття 08.12":
    - button "08.12 · Тетяна Перший підрахунок 21:49 · порахували 500,00"
```

- held: SECOND: the close of 09.12 and the first count of 08.12, no day unclosed

The whole page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Закриття Магазин у ТЦ · Власниця Змінити магазин 09.12 · Ліна Нестача 100,00 грн 21:49 · порахували 2 350,00 · мало бути 2 450,00 08.12 · Тетяна Перший підрахунок 21:49 · порахували 500,00`

MAIN's «Закриття» on the owner's phone:

```
- list "Закриття каси":
  - listitem "Закриття 09.12":
    - button "09.12 · Оксана Надлишок 50,00 грн 21:49 · порахували 2 650,00 · мало бути 2 600,00 · причину не вказано"
  - listitem "Закриття 08.12":
    - button "08.12 · Оксана Перший підрахунок 21:49 · порахували 300,00"
```

- held: MAIN: the close of 09.12 and the first count of 08.12, no day unclosed

The whole page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Закриття Магазин на Ринку · Власниця Змінити магазин 09.12 · Оксана Надлишок 50,00 грн 21:49 · порахували 2 650,00 · мало бути 2 600,00 · причину не вказано 08.12 · Оксана Перший підрахунок 21:49 · порахували 300,00`

Every message the bot sent in the run: [('09.12 21:49:53', '700000401', 'true', 'Каса «Магазин у ТЦ», 09.12: нестача 100,00 грн.\nПідрахунок: Ліна, 21:49 — 2350,00 грн; мало бути 2450,00 грн.\nПричина: «Дала зайву решту».'), ('09.12 21:58:53', '700000401', 'true', '⚠️ Резервне копіювання ще не налаштоване: на сервері немає жодної копії бази. Якщо сервер зламається, дані магазину буде втрачено.'), ('09.12 22:05:53', '700000401', 'true', 'Каса «Магазин на Ринку», 09.12: надлишок 50,00 грн.\nПідрахунок: Оксана, 21:49 — 2650,00 грн; мало бути 2600,00 грн.\nПричину не вказано.')]

The pages' console errors: {'tetiana': [], 'oksana': [], 'lina': [], 'owner': []}

**Removed** — ran (exit 0, 3.7 s)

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
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_data Removing 
 Network birka-edge-check_edge Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_db_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

None.
