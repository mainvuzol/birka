# Rehearsal: the second store's screens

Main at `385188b4`; started 2026-12-04 23:10:42 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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
 Container birka-edge-check-ops-run-72933191ffd8 Creating 
 Container birka-edge-check-ops-run-72933191ffd8 Created 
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
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_web_dist Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-api-1 Creating 
 Volume birka-edge-check_caddy_config Created 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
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

# The shop: step 6 with the flag, step 7, the catalogue, the child's list filled

**6. The seed, its first run, with the flag** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-aab99d049554 Creating 
 Container birka-edge-check-api-run-aab99d049554 Created 
seed complete for organization d94406e3-18d2-4e1f-9ea4-3b06d5421b0e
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
 Container birka-edge-check-api-run-8ca67ec82e1d Creating 
 Container birka-edge-check-api-run-8ca67ec82e1d Created 
2026-12-04 21:11:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=7cb46f42-7e67-46f8-92d0-416c2a6dc52b role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-b7786ae48ca6 Creating 
 Container birka-edge-check-api-run-b7786ae48ca6 Created 
2026-12-04 21:11:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=9afa679d-efdc-43e8-af75-21b947f47cbc role=SELLER
granted: 700000408 is SELLER in SECOND
 Container birka-edge-check-api-run-cb1c392fe8c8 Creating 
 Container birka-edge-check-api-run-cb1c392fe8c8 Created 
2026-12-04 21:11:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=383f812f-5442-460b-a026-615d0308ca31 role=SELLER
granted: 700000408 is SELLER in MAIN
 Container birka-edge-check-api-run-7ca6e0b4763e Creating 
 Container birka-edge-check-api-run-7ca6e0b4763e Created 
2026-12-04 21:11:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=27460a0d-91ce-45bd-89f3-49d7a7806c5b role=MANAGER
granted: 700000404 is MANAGER in every store
 Container birka-edge-check-api-run-d1986c638482 Creating 
 Container birka-edge-check-api-run-d1986c638482 Created 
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
abeb5092-9e45-49d2-bdec-5eddc2ccd302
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

Counted 48: 6, 50: 4, 52: 6; the toasts: {'48': 'Записано: Марсель чорний чорний · 48 — збігається з обліком (6) Далі: 50.', '50': 'Записано: Марсель чорний чорний · 50 — облік 5 → 4 (−1) Далі: 52.', '52': 'Записано: Марсель чорний чорний · 52 — облік 5 → 6 (+1)'}

- held: «Завершити», «Так, завершити»: «Інвентаризацію завершено», a shortage of 1 and a surplus of 1; the warehouse holds what was counted ({'48': 6, '50': 4, '52': 6}); the sheet asked `- dialog "Завершити інвентаризацію складу «Власний склад другого магазину»?": - heading "Завершити інвентаризацію складу «Власний склад другого магазину»?" [level=2] - paragraph: Нестача 1 шт. - parag`

# Part 3. The till at SECOND: a sale from the child's warehouse, returned from its receipt; the drawer's first count

- held: Тетяна sells Марсель 48 from the child's warehouse (2 100 готівкою): «Продаж записано»

- held: «Оформити повернення» on its receipt, «Цілі: більше», «Повернути покупцю 2 100,00 грн готівкою»: «Повернення записано», «Цілі: 1 шт. — на склад, з якого продали.»; back in the child's warehouse

- held: «Каса», «Перший підрахунок», 500, «Закрити касу», «Так, закрити»: «Перший підрахунок записано»

# Part 4. Orders from the child's warehouse

- held: Марко: «Замовлення», «Нове замовлення», Марсель 50 from the child's warehouse, 2 300, «Нова пошта», «Замовити та зарезервувати»: «Зарезервовано: 1 шт. Чекає відправлення.»; one held there

- held: «Відправити» › «Відправлено», «Прибув на пошту», «Клієнт забрав» › «Готівка»: «Продаж записано»; the coat leaves the child's warehouse

> **Finding:** the rehearsal stopped: RuntimeError("marko fill: locator.fill: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByLabel('Причина повернення', { exact: true })\n")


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
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_data Removing 
 Network birka-edge-check_edge Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_caddy_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

- the rehearsal stopped: RuntimeError("marko fill: locator.fill: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByLabel('Причина повернення', { exact: true })\n")
