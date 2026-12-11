# Rehearsal: the drawer on both sides of 1 грн: exactly 1,00 short, and 0,40 over

Main at `6ed6347`; started 2026-12-11 19:57:22 Kyiv, in the business day of 11.12. Compose project `birka-edge-check`; test secrets; no way out of the compose network but Caddy's loopback. Telegram is a stand-in on that network (`api.telegram.org`, a rehearsal's own certificate authority trusted by the watcher's container beside certifi's). The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without a Telegram version.

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 6ed6347`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 15.4 s)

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
 Container birka-edge-check-ops-run-be24fc1b2f68 Creating 
 Container birka-edge-check-ops-run-be24fc1b2f68 Created 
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
 Volume birka-edge-check_web_dist Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_caddy_config Creating 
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
Container birka-edge-check-api-run-1bb784a6dc05 Creating 
 Container birka-edge-check-api-run-1bb784a6dc05 Created 
seed complete for organization 7879b9d2-875e-457a-959a-dd45cd1e4a89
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
Container birka-edge-check-api-run-977d51c9044b Creating 
 Container birka-edge-check-api-run-977d51c9044b Created 
2026-12-11 17:57:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=cf958713-94a7-41b7-992f-e954b6a225ff role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-19fbdd16dbb9 Creating 
 Container birka-edge-check-api-run-19fbdd16dbb9 Created 
2026-12-11 17:57:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=b4cdd01a-ad80-4925-9170-3d71dc412888 role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-a5e3e206cc67 Creating 
 Container birka-edge-check-api-run-a5e3e206cc67 Created 
2026-12-11 17:57:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=1730417d-9eee-4c26-a384-64c6cfdc5471 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-bb2bb99ce09c Creating 
 Container birka-edge-check-api-run-bb2bb99ce09c Created 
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

Through the API: Марсель чорний 48, 50, 52, four of each in the child's warehouse, three of each in the shared one.

# Part 0. The first counts, then moved to 10.12; the trade of 11.12

- held: 19:57 the first counts: SECOND's 500 by Тетяна, MAIN's 300 by Оксана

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
2026-12-10|2026-12-10 17:57:53.989065+00|t|300.00
2026-12-10|2026-12-10 17:57:52.053838+00|t|500.00
```

- held: both first counts are now of 10.12

- held: 19:57 Тетяна sells Марсель 48 at SECOND, 2 100 cash; Оксана sells Марсель 52 at MAIN, 2 300 cash

# Case B. Тетяна closes SECOND's drawer 0,40 over

Тетяна's page: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Тетяна · закриття 11.12 Мало бути 2 600,00 грн Порахували 2 600,40 грн Надлишок 0,40 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

SECOND's closes: [('2026-12-11', False, 'Тетяна', '2600.40', '2600.00', '0.40', [], False), ('2026-12-10', True, 'Тетяна', '500.00', None, None, [], False)]

- held: 19:58 0,40 over is recorded and named on her page («Надлишок 0,40 грн»); no reason is asked, on the page or by the API

# Case A. Оксана closes MAIN's drawer exactly 1,00 short, and writes why

Оксана's page: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 11.12 Мало бути 2 600,00 грн Порахували 2 599,00 грн Нестача 1,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

MAIN's closes: [('2026-12-11', False, 'Оксана', '2599.00', '2600.00', '-1.00', [], True), ('2026-12-10', True, 'Оксана', '300.00', None, None, [], False)]

The message about MAIN's close: {'at': 1797011922.1075346, 'method': 'sendMessage', 'chat_id': '700000401', 'text': 'Каса «Магазин на Ринку», 11.12: нестача 1,00 грн.\nПідрахунок: Оксана, 19:58 — 2599,00 грн; мало бути 2600,00 грн.\nПричина: «Дала зайву решту».', 'disable_notification': 'true'}

- held: exactly 1,00 short: her page asks why («Чому не збігається? (обов’язково)»), she writes «Дала зайву решту», «Причину записано»; the bot tells the owner, silently, 0.7 minutes after the close, with her reason

Тетяна's phone is put off the network and left as it is.

Messages since then: [{'at': 1797011922.1075346, 'method': 'sendMessage', 'chat_id': '700000401', 'text': 'Каса «Магазин на Ринку», 11.12: нестача 1,00 грн.\nПідрахунок: Оксана, 19:58 — 2599,00 грн; мало бути 2600,00 грн.\nПричина: «Дала зайву решту».', 'disable_notification': 'true'}, {'at': 1797012462.0386097, 'method': 'sendMessage', 'chat_id': '700000401', 'text': '⚠️ Резервне копіювання ще не налаштоване: на сервері немає жодної копії бази. Якщо сервер зламається, дані магазину буде втрачено.', 'disable_notification': 'true'}]

- held: 17 minutes after SECOND's close, the bot has told nobody of the 0,40 over

Every message the bot sent in the run: [('11.12 19:58:42', '700000401', 'true', 'Каса «Магазин на Ринку», 11.12: нестача 1,00 грн.\nПідрахунок: Оксана, 19:58 — 2599,00 грн; мало бути 2600,00 грн.\nПричина: «Дала зайву решту».'), ('11.12 20:07:42', '700000401', 'true', '⚠️ Резервне копіювання ще не налаштоване: на сервері немає жодної копії бази. Якщо сервер зламається, дані магазину буде втрачено.')]

The pages' console errors: {'tetiana': [], 'oksana': []}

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
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_data Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_config Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

## Findings

None.
