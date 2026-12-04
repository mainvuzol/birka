# Rehearsal: the second store's screens

Main at `385188b4`; started 2026-12-04 23:20:17 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 9.4 s)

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
 Container birka-edge-check-ops-run-87ec23f3ec7a Creating 
 Container birka-edge-check-ops-run-87ec23f3ec7a Created 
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
 Volume birka-edge-check_caddy_data Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Container birka-edge-check-api-1 Creating 
 Volume birka-edge-check_caddy_config Created 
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

# The shop: step 6 with the flag, step 7, the catalogue, the child's list filled

**6. The seed, its first run, with the flag** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-256ae4b4ef42 Creating 
 Container birka-edge-check-api-run-256ae4b4ef42 Created 
seed complete for organization c709768c-aed3-44a2-b9c6-42e4e3742940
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
 Container birka-edge-check-api-run-662ed63a7605 Creating 
 Container birka-edge-check-api-run-662ed63a7605 Created 
2026-12-04 21:20:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=f5d9fbd5-6a63-445e-a4f9-bf9b148230fc role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-f5e17756fde2 Creating 
 Container birka-edge-check-api-run-f5e17756fde2 Created 
2026-12-04 21:20:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=f2bfb89b-46ae-4be1-a061-3482c8bdc739 role=SELLER
granted: 700000408 is SELLER in SECOND
 Container birka-edge-check-api-run-3b48ec4f54ba Creating 
 Container birka-edge-check-api-run-3b48ec4f54ba Created 
2026-12-04 21:20:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=dd899dfc-ef57-45cc-bf92-2a725b2c37c3 role=SELLER
granted: 700000408 is SELLER in MAIN
 Container birka-edge-check-api-run-b4218f4cf6cc Creating 
 Container birka-edge-check-api-run-b4218f4cf6cc Created 
2026-12-04 21:20:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=4ab4b332-aebb-4f44-ae09-cc74d7dfef60 role=MANAGER
granted: 700000404 is MANAGER in every store
 Container birka-edge-check-api-run-9acce8341f4c Creating 
 Container birka-edge-check-api-run-9acce8341f4c Created 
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
ed949003-89ef-446b-bab1-e46e57076561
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

- held: another, sent, then «Товар повернувся на склад»: `- list "Куди повернеться товар": - listitem: "Повернеться на склад «Власний склад другого магазину»: Марсель чорний чорний · 52"`; «Прийняти повернення»: «Повернено на склад «Власний склад другого магазину»: 1 шт.»; the coat is free there again

# Part 5. Kept on the phones while their people change

- held: Тетяна's phone, no network: a return of Марсель 50 kept, «Повернення ще не підтверджено»

- held: Марко's phone, no network: an order's «Відправлено» kept: ['- status "Сервер не відповідає":', '- heading "Марсель чорний чорний · 48" [level=1]', '- heading "Операцію «Відправлено» ще не підтверджено" [level=3]', '- heading "У посилці" [level=3]']

- held: Ліна's phone, no network: a new stocktake's count of 48 kept, «Підрахунок ще не підтверджено»

**Тетяна taken out of SECOND (the last store Тетяна had), Марко out of SECOND (keeps MAIN), Ліна made a seller of SECOND (the people report)** — held (exit 0, 3.1 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000403 \
  --store SECOND
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000408 \
  --store SECOND
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-73bc28ab793e Creating 
 Container birka-edge-check-api-run-73bc28ab793e Created 
2026-12-04 21:21:12 [info     ] people.removed                 [app.modules.identity.people] membership_id=f5d9fbd5-6a63-445e-a4f9-bf9b148230fc sign_ins_ended=True
removed: 700000403 from SECOND
 Container birka-edge-check-api-run-e790effcd77e Creating 
 Container birka-edge-check-api-run-e790effcd77e Created 
2026-12-04 21:21:13 [info     ] people.removed                 [app.modules.identity.people] membership_id=f2bfb89b-46ae-4be1-a061-3482c8bdc739 sign_ins_ended=False
removed: 700000408 from SECOND
 Container birka-edge-check-api-run-2f57eda602da Creating 
 Container birka-edge-check-api-run-2f57eda602da Created 
2026-12-04 21:21:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=9e98285d-ca86-4a2b-a4c9-bd9683213f54 role=SELLER
granted: 700000405 is SELLER in SECOND
 Container birka-edge-check-api-run-db24d9181d07 Creating 
 Container birka-edge-check-api-run-db24d9181d07 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
    OWNER    SECOND
700000404  Галина  [Репетиція]
    MANAGER  every store
700000405  Ліна  [Репетиція]
    SELLER   SECOND
700000408  Марко  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND  (removed)
700000403  Тетяна  [Репетиція]
    SELLER   SECOND  (removed)
```

Тетяна's phone back on the network: ['POST /api/v1/sales/bfff4656-ed3b-44fc-99eb-8081d8de0d46/refunds 401']; it says ['- heading "Повернення" [level=1]', '- heading "Повернення ще не підтверджено" [level=3]', '- alert: Доступ до магазину закрито. Зверніться до власника.', '- heading "Марсель чорний чорний · 50" [level=3]', '- status: "Цілі: 1"', '- status: "Пошкоджені: 0"']

Марко's phone back on the network: ['POST /api/v1/orders/23426f4f-490a-4bef-b1db-af2164195f0b/dispatch 403']; it says ['- heading "Марсель чорний чорний · 48" [level=1]', '- heading "Операцію «Відправлено» ще не підтверджено" [level=3]', '- alert: Немає доступу до цієї операції або складу. Зверніться до менеджера.', '- alert:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']

Ліна's phone back on the network: ['POST /api/v1/stocktakes/89073ba7-a951-4ce7-b8d2-a01208c422a1/counts 403']; it says ['- alert: "Підрахунок не записано: у вас більше немає права проводити інвентаризацію. Зверніться до власника."', '- heading "Інвентаризація · «Власний склад другого магазину»" [level=1]']

- held: Тетяна, out of the last store Тетяна had: turned off, «Доступ до магазину закрито…»; the return still kept

- held: Марко, a store no longer theirs: refused, and the «Відправлено» still kept (a store not theirs waits, owner, 2026-10-08)

- held: Ліна, a seller now: the right gone, the count proven unrecorded; the phone settles it, «Підрахунок не записано: …»

**Each given back: Тетяна and Марко sellers of SECOND again, Ліна its manager** — held (exit 0, 3.1 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000403 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000408 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 \
  --store SECOND --role MANAGER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-d9de74c3d255 Creating 
 Container birka-edge-check-api-run-d9de74c3d255 Created 
2026-12-04 21:21:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=f5d9fbd5-6a63-445e-a4f9-bf9b148230fc role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-ffc4020a5718 Creating 
 Container birka-edge-check-api-run-ffc4020a5718 Created 
2026-12-04 21:21:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=f2bfb89b-46ae-4be1-a061-3482c8bdc739 role=SELLER
granted: 700000408 is SELLER in SECOND
 Container birka-edge-check-api-run-2a7ceaf4594e Creating 
 Container birka-edge-check-api-run-2a7ceaf4594e Created 
2026-12-04 21:21:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=9e98285d-ca86-4a2b-a4c9-bd9683213f54 role=MANAGER
granted: 700000405 is MANAGER in SECOND
 Container birka-edge-check-api-run-11e875801bc7 Creating 
 Container birka-edge-check-api-run-11e875801bc7 Created 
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

- held: Тетяна, reopened: settled once (['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales/bfff4656-ed3b-44fc-99eb-8081d8de0d46/refunds 201']); ['- heading "Продаж" [level=1]', '- status:', '- heading "Повернення записано один раз" [level=3]', '- heading "Сьогодні" [level=3]']

- held: Марко, reopened: settled once (['POST /api/v1/auth/telegram 200', 'POST /api/v1/orders/23426f4f-490a-4bef-b1db-af2164195f0b/dispatch 200']); ['- heading "Марсель чорний чорний · 48" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']

- held: Марко's «Відправлено» recorded once: one order sent from SECOND; Марсель 48 at the child's (5, 0) (on hand, reserved)

- held: the stocktake Ліна started and can no longer finish: the owner, «Продовжити» on its tag (['- heading "Інвентаризація" [level=1]', '- heading "Триває з 23:21 · Ліна" [level=2]', '- heading "Попередні" [level=2]']), finishes it

# Part 6. The shared warehouse's list: its store blocked, the warehouse paused

Ліна starts the shared warehouse's list «Зошит 1, куртки» through SECOND (the API).

**The operator pauses the shared warehouse: a change in the database, as nothing in the app pauses one (`transfers/service.py`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
UPDATE stock_location SET is_active = false WHERE code = 'BOOTSTRAP-SHARED';
SQL
```

```
UPDATE 1
```

Paused: on Галина's page through MAIN 0 such list, on Ліна's through SECOND 1; Ліна's page says ['- heading "Початкові залишки" [level=1]', '- heading "Зошит 1, куртки · склад «Спільний склад»" [level=3]', '- heading "Зошит ТЦ, костюми · склад «Власний склад другого магазину»" [level=3]']; the API to Ліна through SECOND: 200, its lists ['Зошит 1, куртки', 'Зошит ТЦ, костюми']; to Галина through MAIN: 404 NOT_FOUND

- held: paused, its list is seen only from the store that started it: Ліна through SECOND sees it, Галина through MAIN does not (the API: 404 NOT_FOUND)

Ліна, reopened: ['- heading "Магазин заблоковано власником з 04.12.2026" [level=1]', '- status: Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.']

- held: the owner blocks SECOND on «Магазини» («Заблокувати», a reason, «Так, заблокувати «Магазин у ТЦ»»); Ліна, reopened, sees only «Магазин заблоковано власником з …»

- held: blocked and paused: through MAIN the list is not reached, as the runbook says

**The operator opens the warehouse again** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
UPDATE stock_location SET is_active = true WHERE code = 'BOOTSTRAP-SHARED';
SQL
```

```
UPDATE 1
```

- held: opened again, Галина through MAIN opens the list: `Магазин «Магазин у ТЦ», що почав цей список, не працює: список можна лише відхилити, а файли додати до нового списку.`; «Дії зі списком» offers ['Файли списку · 1', 'Відхилити список']; rejected with a reason: «Відхилено: … Залишків цей список не змінив.»

- held: the owner lets SECOND trade again on «Магазини»

# Part 7. An archived store under a waiting list

Ліна starts the shared warehouse's list again through SECOND, «Зошит 2, куртки».

- held: archiving it is refused while it holds goods and an open order: `жній магазин. Спершу продайте, перемістіть чи спишіть те, що лишилось, і завершіть замовлення:" - list "Що лишилось у магазині": - listitem: Власний склад «Власний склад другого магазину» · 14 шт. - listitem: Відкриті замовлення · 1 - button "Так, закрити в архів «Магазин у ТЦ»" - button "Скасувати"`

Marko's sent order come back to the warehouse through the API (standing for the store emptied): 200

The child's 6 × 48 sold through the API (standing for the store emptied): 201

The child's 3 × 50 sold through the API (standing for the store emptied): 201

The child's 6 × 52 sold through the API (standing for the store emptied): 201

- held: the child's warehouse is empty

- held: emptied, it is archived on «Магазини»; Тетяна, reopened, has no screen of it: ['- heading "Магазин закрито, в архіві з 04.12.2026" [level=1]', '- status: Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.']

- held: its list, through MAIN, says so (`Магазин «Магазин у ТЦ», що почав цей список, не працює: список можна лише відхилити, а файли додати до нового списку.`) and is rejected

- held: the owner opens SECOND again

- held: Тетяна, reopened, works in SECOND again

The pages' console errors: {'owner': ['Failed to load resource: the server responded with a status of 422 ()'], 'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()'], 'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()'], 'marko': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'halyna': []}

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
 Container birka-edge-check-backup-watch-1 Stopped 
 Container birka-edge-check-backup-watch-1 Removing 
 Container birka-edge-check-web-1 Removed 
 Container birka-edge-check-backup-watch-1 Removed 
 Container birka-edge-check-api-1 Stopped 
 Container birka-edge-check-api-1 Removing 
 Container birka-edge-check-api-1 Removed 
 Container birka-edge-check-db-1 Stopping 
 Container birka-edge-check-db-1 Stopped 
 Container birka-edge-check-db-1 Removing 
 Container birka-edge-check-db-1 Removed 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_config Removing 
 Network birka-edge-check_default Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_web_dist Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

None.
