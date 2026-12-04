# Rehearsal: the second store, deeper

Main at `68312e02`; started 2026-12-04 02:27:20 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own storage.

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 68312e02`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 9.2 s)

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
 Container birka-edge-check-ops-run-7091941b9903 Creating 
 Container birka-edge-check-ops-run-7091941b9903 Created 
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
 Volume birka-edge-check_web_dist Creating 
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_caddy_config Creating 
 Container birka-edge-check-api-1 Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_caddy_data Creating 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_caddy_config Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-web-1 Created 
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

# Part 1. Step 6 with `--with-child-warehouse` on its first run; step 7

**6. The seed, its first run, with the flag** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" \
  --with-child-warehouse
```

```
Container birka-edge-check-api-run-1d879c245b79 Creating 
 Container birka-edge-check-api-run-1d879c245b79 Created 
seed complete for organization b8e1009b-e3ab-4a1e-996b-a9fd56aff674
```

**The warehouses, and the store each is controlled by** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT l.code || ' ' || coalesce(s.code, '-') FROM stock_location l LEFT JOIN store s ON s.id = l.managing_store_id ORDER BY l.code;
SQL
```

```
BOOTSTRAP-CHILD SECOND
BOOTSTRAP-DAMAGED-MAIN -
BOOTSTRAP-DAMAGED-SECOND -
BOOTSTRAP-SHARED -
```

- held: the first run makes the shared warehouse, each store's «Брак», and the child's own, controlled by SECOND: ['BOOTSTRAP-CHILD SECOND', 'BOOTSTRAP-DAMAGED-MAIN -', 'BOOTSTRAP-DAMAGED-SECOND -', 'BOOTSTRAP-SHARED -']

**The child's warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
306db1db-8f92-49b5-addb-488640915931
```

- held: the owner, with the network's role alone, is not offered it

**7. The owner's own role in SECOND; a manager of SECOND; a seller of SECOND; a seller of both; a manager of every store who also sells in SECOND; a seller of every store** — held (exit 0, 6.7 s)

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
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000404 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 \
  --all-stores --role SELLER --name "Оксана"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
granted: 700000408 is SELLER in MAIN
 Container birka-edge-check-api-run-c4e8f1987f5b Creating 
 Container birka-edge-check-api-run-c4e8f1987f5b Created 
2026-12-04 00:27:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=0045c2c5-214c-423a-ab70-54991dc6fd76 role=MANAGER
granted: 700000404 is MANAGER in every store
 Container birka-edge-check-api-run-4e8cd3de59f8 Creating 
 Container birka-edge-check-api-run-4e8cd3de59f8 Created 
2026-12-04 00:27:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=ee5bf529-d2a0-46e7-9feb-dbd5a25c7489 role=SELLER
granted: 700000404 is SELLER in SECOND
 Container birka-edge-check-api-run-fe2f10307841 Creating 
 Container birka-edge-check-api-run-fe2f10307841 Created 
2026-12-04 00:27:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=4ecda38f-fa50-4658-bd51-7bc8f93c436d role=SELLER
granted: 700000402 is SELLER in every store
 Container birka-edge-check-api-run-28c32e50a237 Creating 
 Container birka-edge-check-api-run-28c32e50a237 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
    OWNER    SECOND
700000404  Галина  [Репетиція]
    MANAGER  every store
    SELLER   SECOND
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000408  Марко  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   every store
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

- held: SECOND offers its own warehouse to whoever holds a role in SECOND itself, a role in every store added or not; not to Оксана, a seller of every store: {'the owner': True, 'Ліна': True, 'Тетяна': True, 'Марко': True, 'Галина': True, 'Оксана': False}

# Part 2. The shared warehouse's list, its store blocked (runbook: «The store that started the list stops trading»)

Ліна starts the shared warehouse's list through SECOND (zoshyt-1.json).

- held: the owner blocks SECOND (200)

- held: through MAIN the list reads its store as blocked (BLOCKED); it is not answered (Галина: 409 SNAPSHOT_CONFLICT {"reason": "LIST_STORE_NOT_TRADING", "state": "BLOCKED"}) nor approved (the owner: 409 SNAPSHOT_CONFLICT {"reason": "LIST_STORE_NOT_TRADING", "state": "BLOCKED"})

- held: SECOND does nothing meanwhile: Тетяна's sale 403 STORE_NOT_TRADING {"state": "BLOCKED"}; Ліна, through SECOND, reads the list: 403 STORE_NOT_TRADING {"state": "BLOCKED"}

- held: 1. Галина, a manager of every store, rejects it through MAIN, saying why (200)

- held: the warehouse is released at once: 2. through MAIN, «Новий список» for it, the same file (201)

Its lines answered anew, through MAIN:

- held: line 1 «Лоран шоколад M 3 шт 1850» answered (200)

- held: line 2 «Лоран бежевий S-1 M-2 L-1» answered (200)

- held: line 3 «Разом 7 шт» answered (200)

- held: the owner approves it through MAIN, SECOND still blocked (200)

- held: the shared warehouse holds the list's 7 coats: {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 2, 'Лоран бежевий бежевий L': 1, 'Лоран шоколад шоколад M': 3}

- held: the owner lets SECOND trade again (200)

- held: and SECOND's seller sees the same coats there

# Part 3. The child's warehouse's list, its store blocked

Ліна creates «Марсель чорний» (48, 50, 52) and starts the child's list through SECOND (zoshyt-tc.json).

- held: the owner blocks SECOND again (200)

**The child's list** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM inventory_snapshot WHERE id = '00890547-2f2e-48d3-a029-057a6d75f2a7';
SQL
```

```
IN_REVIEW
```

- held: nobody reaches it while SECOND is blocked, not even to reject it: Ліна, through SECOND: 403 STORE_NOT_TRADING {"state": "BLOCKED"}; the owner, through SECOND: 403 STORE_NOT_TRADING {"state": "BLOCKED"}; the owner, through MAIN: 403 LOCATION_ACCESS_DENIED; Галина, through MAIN: 403 LOCATION_ACCESS_DENIED; the list is still IN_REVIEW

- held: SECOND trades again (200)

Ліна answers its lines:

- held: line 1 «Марсель чорний 48 2 шт 2100» answered (200)

- held: line 2 «Марсель чорний 50-1 52-1» answered (200)

- held: the owner approves it through SECOND, with the role there (200)

# Part 4. At the child's warehouse

- held: Ліна receives 4 of each size there: {'48': 6, '50': 5, '52': 5}

## A stocktake

- held: refused to whoever holds the right to count only through a role in every store, or through MAIN: Галина, a manager of every store and a seller of SECOND, through SECOND: 403 PERMISSION_DENIED {"reason": "PRIVATE_WAREHOUSE"}; the owner, through MAIN: 403 LOCATION_ACCESS_DENIED

- held: Ліна starts one through SECOND (201)

- held: Ліна counts 48 one short (6 → 5) and finishes: 201, 200, sums {'counted_positions': 1, 'unchecked_positions': 2, 'shortage_units': 1, 'shortage_positions': 1, 'surplus_units': 0, 'surplus_positions': 0}; 48 now 5

## Sales, and a seller of every store

- held: Тетяна, Марко and Галина each sell there through SECOND, with their roles in SECOND (201, 201, 201)

- held: Оксана, a seller of every store, may not sell from it: through SECOND: 403 PERMISSION_DENIED {"reason": "PRIVATE_WAREHOUSE", "recorded": false}; through MAIN: 403 LOCATION_ACCESS_DENIED

## Transfers

- held: Ліна moves a Лоран шоколад M from the shared warehouse to the child's, and a Марсель 50 back (201, 201); each where it was sent

- held: refused: Галина, through SECOND: 403 PERMISSION_DENIED {"reason": "PRIVATE_WAREHOUSE"}; the owner, through MAIN: 403 LOCATION_ACCESS_DENIED

## An order

- held: Ліна takes an order from the child's warehouse (201): 52 holds 4, 1 reserved

- held: Оксана may not reserve from it (403 PERMISSION_DENIED {"reason": "PRIVATE_WAREHOUSE", "recorded": false})

SECOND's orders, as each reads them (the child's order there or not): {'Ліна': True, 'Тетяна': True, 'Оксана': False}

## Returns

- held: Тетяна's sale returned through SECOND, intact: the coat goes back to the child's warehouse (201; 48 again 5)

- held: Марко's sale (the child's warehouse) brought to MAIN, Оксана taking it: no warehouse named: 422 VALIDATION_ERROR {"reason": "CHOOSE_A_WAREHOUSE", "recorded": false}; the child's warehouse: 422 VALIDATION_ERROR {"reason": "NOT_A_WAREHOUSE_OF_THIS_STORE", "recorded": false}

- held: then the shared warehouse: taken (201); Марсель 50 there now 2

## The money and the reports

- held: SECOND's drawer, as Тетяна reads it: the next close is an opening count, which Тетяна may make

- held: Тетяна's opening count of 2 100 is taken, nothing expected of it (201)

- held: a second close the same business day is refused (422 VALIDATION_ERROR {"reason": "ALREADY_CLOSED_TODAY", "recorded": false})

- held: the child's warehouse's three cash sales are SECOND's drawer's money, as Ліна reads the day

- held: SECOND's sales report holds them, as Ліна reads it

The child's three sales in the report, as each reads it: {'Ліна, SECOND': 3, 'Галина, SECOND': 3, 'the owner, SECOND': 3, 'the owner, every store': 3}

# Part 5. A role in SECOND taken away while a kept sale waits, on the phones

- held: Оксана's till in SECOND offers the shared warehouse's sizes and none of the child's; Тетяна's offers the child's (4 sizes)

- held: Тетяна's phone, with no network, keeps a sale from the child's warehouse: «Продаж ще не підтверджено»

- held: Марко's phone, with no network, keeps a sale from the child's warehouse: «Продаж ще не підтверджено»

- held: Галина's phone, with no network, keeps a sale from the child's warehouse: «Продаж ще не підтверджено»

**The owner takes each out of SECOND (the people report): Тетяна's last store, Марко keeps MAIN, Галина keeps the role in every store** — held (exit 0, 2.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000403 \
  --store SECOND
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000408 \
  --store SECOND
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000404 \
  --store SECOND
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-86d2f6c3f410 Creating 
 Container birka-edge-check-api-run-86d2f6c3f410 Created 
2026-12-04 00:27:49 [info     ] people.removed                 [app.modules.identity.people] membership_id=9f2ad4a2-91a1-4412-9640-41008df0ce19 sign_ins_ended=True
removed: 700000403 from SECOND
 Container birka-edge-check-api-run-5112f48d8b43 Creating 
 Container birka-edge-check-api-run-5112f48d8b43 Created 
2026-12-04 00:27:50 [info     ] people.removed                 [app.modules.identity.people] membership_id=aa782619-3329-4cf9-8395-d60cc494a46c sign_ins_ended=False
removed: 700000408 from SECOND
 Container birka-edge-check-api-run-fc308751f133 Creating 
 Container birka-edge-check-api-run-fc308751f133 Created 
2026-12-04 00:27:51 [info     ] people.removed                 [app.modules.identity.people] membership_id=ee5bf529-d2a0-46e7-9feb-dbd5a25c7489 sign_ins_ended=False
removed: 700000404 from SECOND
 Container birka-edge-check-api-run-1bfecd20176d Creating 
 Container birka-edge-check-api-run-1bfecd20176d Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
    OWNER    SECOND
700000404  Галина  [Репетиція]
    MANAGER  every store
    SELLER   SECOND  (removed)
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000408  Марко  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND  (removed)
700000402  Оксана  [Репетиція]
    SELLER   every store
700000403  Тетяна  [Репетиція]
    SELLER   SECOND  (removed)
```

- held: Галина's sale recorded before, resent after: answered what it recorded (201, the same sale)

A new sale of Галина's there now: 403 PERMISSION_DENIED {"reason": "PRIVATE_WAREHOUSE", "recorded": false}

- held: the server, to Марко through SECOND now: a store no longer theirs (403 FORBIDDEN_STORE)

- held: to Тетяна signing in now: no store left (401 NO_ACCESS)

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
3
```

Галина's page now says: ['- alert: "Продаж не записано: у вас більше немає доступу до цього складу. Зверніться до менеджера. Якщо товар уже віддали покупцю — передайте папір менеджеру, щоб внести продаж з паперу."', '- heading "Продаж" [level=1]']

Галина's phone back on the network: ['POST /api/v1/sales 403']; kept False

Марко's page now says: ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: Немає доступу до цієї операції або складу. Зверніться до менеджера.', '- alert:', '- alert:']

Марко's phone back on the network: ['POST /api/v1/sales 403']; kept True

Тетяна's page now says: ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: Доступ до магазину закрито. Зверніться до власника.', '- alert:', '- alert:']

Тетяна's phone back on the network: ['POST /api/v1/sales 401']; kept True

- held: Галина, still a manager of every store: refused for the warehouse, nothing recorded; the phone settles it and says «Продаж не записано: у вас більше немає доступу до цього складу. Зверніться до менеджера.»

- held: Марко, who keeps MAIN: refused, a store no longer theirs; the phone still keeps the sale («a store not theirs … still waits», owner, 2026-10-08)

- held: Тетяна, out of the last store: turned off; the phone says «Доступ до магазину закрито» and still keeps the sale

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
3
```

- held: nothing recorded by the three resends

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
4
```

- held: Марко, reopened, works in MAIN: a sale there recorded; the kept sale of SECOND still on the phone

**The owner gives Тетяна and Марко SECOND back** — held (exit 0, 2.2 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000403 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000408 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-cfe080565f20 Creating 
 Container birka-edge-check-api-run-cfe080565f20 Created 
2026-12-04 00:28:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=9f2ad4a2-91a1-4412-9640-41008df0ce19 role=SELLER
granted: 700000403 is SELLER in SECOND
 Container birka-edge-check-api-run-f554a6801cbd Creating 
 Container birka-edge-check-api-run-f554a6801cbd Created 
2026-12-04 00:28:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=aa782619-3329-4cf9-8395-d60cc494a46c role=SELLER
granted: 700000408 is SELLER in SECOND
 Container birka-edge-check-api-run-765d2f893251 Creating 
 Container birka-edge-check-api-run-765d2f893251 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
    OWNER    SECOND
700000404  Галина  [Репетиція]
    MANAGER  every store
    SELLER   SECOND  (removed)
700000405  Ліна  [Репетиція]
    MANAGER  SECOND
700000408  Марко  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   every store
700000403  Тетяна  [Репетиція]
    SELLER   SECOND
```

- held: Марко, reopened: «Продаж записано один раз»; the phone keeps nothing (['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales 201'])

- held: Тетяна, reopened: «Продаж записано один раз»; the phone keeps nothing (['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales 201'])

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
6
```

- held: two sales recorded now, Марко's and Тетяна's, each once; Галина's not at all

The pages' console errors: {'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()'], 'marko': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'halyna': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()'], 'oksana': []}

**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-edge-check-caddy-1 Stopped 
 Container birka-edge-check-caddy-1 Removing 
 Container birka-edge-check-caddy-1 Removed 
 Container birka-edge-check-web-1 Stopping 
 Container birka-edge-check-api-1 Stopping 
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
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_db_data Removed 
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

## Findings

None.
