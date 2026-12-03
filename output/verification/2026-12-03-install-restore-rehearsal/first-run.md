# Rehearsal: the first install and a restore for real

Main at `740a96c8`; started 2026-12-03 16:19:11 EET. Compose project `birka-edge-check`, one server at a time; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

## The owner's key (backup runbook, step 1)

`age-keygen -o birka-backup-key.txt` on the owner's computer: here `age` from the ops image built here, `--network none` (no installs on this Mac). Its public key goes into `.env`.

# Part 1. The first install (server runbook; the same commands in server-setup-uk.md)

## Step 1: the code

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 740a96c8`.

**1. Caddy's file readable by everyone** — held (exit 0, 0.0 s)

```sh
ls -l Caddyfile
```

```
-rw-r--r--@ 1 <user>  staff  3306 Dec  3 16:19 Caddyfile
```

- held: `infra/Caddyfile` is `-rw-r--r--@`

## Step 2: the settings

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

**2. .env's keys and mode** — held (exit 0, 0.0 s)

```sh
grep -o '^[A-Z_]*=' .env | tr '\n' ' '; echo; ls -l .env
```

```
BIRKA_APP_ENV= BIRKA_DOMAIN= POSTGRES_USER= POSTGRES_PASSWORD= POSTGRES_DB= BIRKA_APP_DB_PASSWORD= BIRKA_TELEGRAM_BOT_TOKEN= BIRKA_SESSION_SECRET= BIRKA_SENTRY_DSN= BIRKA_BACKUP_AGE_RECIPIENTS= BIRKA_ADMIN_TELEGRAM_IDS= BIRKA_HEARTBEAT_URL= 
-rw-------@ 1 <user>  staff  2298 Dec  3 16:19 .env
```

- held: `.env` is readable by its owner alone (600)

`BIRKA_DOMAIN=localhost`: Caddy serves HTTPS with its own local certificate, which `curl -k` and this rehearsal accept; a real domain's comes from the internet. `BIRKA_ADMIN_TELEGRAM_IDS` and `BIRKA_HEARTBEAT_URL` are left empty until step 8a.

## Step 3: build, and the database

**3. Build, database, migration, check, the app's role** — held (exit 0, 27.3 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops alembic check
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
INFO  [alembic.runtime.migration] Running upgrade 0028_order_shipping -> 0029_borrowed_goods, Borrowed goods, and goods under consignment. Owner decisions, 2026-10-01.
INFO  [alembic.runtime.migration] Running upgrade 0029_borrowed_goods -> 0030_opening_list_hold, A warehouse waits for its opening list. Owner decision, 2026-10-02.
INFO  [alembic.runtime.migration] Running upgrade 0030_opening_list_hold -> 0031_catalog_correction, Correcting the catalogue. Owner decision, 2026-10-03; ADR-0008.
INFO  [alembic.runtime.migration] Running upgrade 0031_catalog_correction -> 0032_size_spelling, One size, one spelling. Owner decision, 2026-10-03; ADR-0009.
INFO  [alembic.runtime.migration] Running upgrade 0032_size_spelling -> 0033_session_epoch, Ending a person's sign-ins. Owner decision, 2026-10-03.
INFO  [alembic.runtime.migration] Running upgrade 0033_session_epoch -> 0034_server_incidents, Trouble on the server, kept. Owner decision, 2026-10-03.
INFO  [alembic.runtime.migration] Running upgrade 0034_server_incidents -> 0035_cash_and_card, Cash and card, the day's close. Owner decisions, 2026-10-04; ADR-0012.
INFO  [alembic.runtime.migration] Running upgrade 0035_cash_and_card -> 0036_outage_mark, The mark «продано під час збою». Owner decisions, 2026-10-04 and 2026-10-07; ADR-0013.
INFO  [alembic.runtime.migration] Running upgrade 0036_outage_mark -> 0037_stock_list_parts, A stock list filled by parts: a parser's file, or lines typed by hand. Owner decision, 2026-10-08; ADR-0014.
INFO  [alembic.runtime.migration] Running upgrade 0037_stock_list_parts -> 0038_customer_erasure, A customer's name and phone are erased from a debt once it has been closed long enough, or on the owner's word. Owner decision, 2026-10-09; ADR-0015.
INFO  [alembic.runtime.migration] Running upgrade 0038_customer_erasure -> 0039_outage_mark_debts_returns, The mark «під час збою» on returns and debt payments. Owner decision, 2026-10-10; ADR-0021.
INFO  [alembic.runtime.migration] Running upgrade 0039_outage_mark_debts_returns -> 0040_warehouse_stocktake, A stocktake of a whole warehouse. Owner decisions, 2026-10-10; ADR-0022.
INFO  [alembic.runtime.migration] Running upgrade 0040_warehouse_stocktake -> 0041_first_days_mark, «З паперу»: the first days' paper, a mark of its own. Owner decisions, 2026-10-15 and 2026-10-16.
 Container birka-edge-check-ops-run-476c43177220 Creating 
 Container birka-edge-check-ops-run-476c43177220 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.schemas
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
 Container birka-edge-check-ops-run-2853617659ae Creating 
 Container birka-edge-check-ops-run-2853617659ae Created
```

- held: `alembic check`: «No new upgrade operations detected.»

- held: `scripts.app_role`: «birka_app: created»

**3. The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

- held: migrated to `0041_first_days_mark`

## Step 4: start it

**4. Start; health and readiness through Caddy (-k: the local certificate; the port is the rehearsal's)** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/health; echo
curl -kfsS https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-db-1 Running 
 Volume birka-edge-check_web_dist Creating 
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_caddy_config Creating 
 Container birka-edge-check-api-1 Creating 
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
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
```

**4. docker compose ps** — ran (exit 0, 0.2 s)

```sh
docker compose ps -a --format '{{.Service}} {{.State}} {{.Status}}'
```

```
api running Up 2 seconds (health: starting)
backup-watch running Up 2 seconds
caddy running Up 2 seconds
db running Up 11 seconds (healthy)
web exited Exited (0) 2 seconds ago
```

**4. docker compose ps** — ran (exit 0, 0.1 s)

```sh
docker compose ps -a --format '{{.Service}} {{.State}} {{.Status}}'
```

```
api running Up 8 seconds (healthy)
backup-watch running Up 8 seconds
caddy running Up 7 seconds
db running Up 16 seconds (healthy)
web exited Exited (0) 8 seconds ago
```

- held: four running, `web` exited 0 after filling Caddy's volume: {'api': 'running Up 8 seconds (healthy)', 'backup-watch': 'running Up 8 seconds', 'caddy': 'running Up 7 seconds', 'db': 'running Up 16 seconds (healthy)', 'web': 'exited Exited (0) 8 seconds ago'}

- held: the API says (healthy)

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

- held: api connects as birka_app, no superuser

**Who backup-watch is to the database** — held (exit 0, 0.4 s)

```sh
docker compose exec -T backup-watch python -c 'import asyncio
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

- held: backup-watch connects as birka_app, no superuser

## Step 6: the owner, and the shop's places (step 5, the bot's button, needs Telegram)

**6. The owner, and the shop's places** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
```

```
seed complete for organization 85026e0e-2b23-49fc-bbb0-a0e0273e5345
 Container birka-edge-check-api-run-3c69cfefd428 Creating 
 Container birka-edge-check-api-run-3c69cfefd428 Created
```

- held: the owner signs in and sees both stores by their names: {'MAIN': 'Магазин на Ринку', 'SECOND': 'Магазин у ТЦ'}

**6. A name changed on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.stores rename \
  --approved-by 700000401 --store MAIN --name "Магазин на Ринку, ряд 5"
```

```
renamed: MAIN is «Магазин на Ринку, ряд 5»
 Container birka-edge-check-api-run-b8d32631389c Creating 
 Container birka-edge-check-api-run-b8d32631389c Created
```

- held: the owner's app shows the new name: «Магазин на Ринку, ряд 5»

## Step 7: the people

- DID NOT HOLD: a seller who opens the app before being added signs in to no store (401, []): «Доступу ще немає»

> **Finding:** a seller who opens the app before being added signs in to no store (401, []): «Доступу ще немає»


**7. A seller added on the owner's word** — held (exit 0, 1.5 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
granted: 700000402 is SELLER in MAIN
700000401  Власниця  [Репетиція]
    OWNER    every store
700000402  Telegram 700000402  [Репетиція]
    SELLER   MAIN
 Container birka-edge-check-api-run-21ba2c36b5c9 Creating 
 Container birka-edge-check-api-run-21ba2c36b5c9 Created 
2026-12-03 14:19:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=a98003e8-45ab-4be4-abb8-c7615bf525b7 role=SELLER
 Container birka-edge-check-api-run-4ef0460451c4 Creating 
 Container birka-edge-check-api-run-4ef0460451c4 Created
```

- held: the seller works in MAIN alone

**7. A lost phone: every sign-in ended** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
```

```
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-edge-check-api-run-fc89f38b1f31 Creating 
 Container birka-edge-check-api-run-fc89f38b1f31 Created 
2026-12-03 14:19:53 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=c4dc6ae3-8cb4-409c-a724-5618d2479d1f
```

- held: the lost phone's sign-in is refused (401); the seller opens the app again (200)

## Step 8: backups (backup runbook, setting it up, step 2)

**8. The first night by hand, and its state** — held (exit 0, 4.6 s)

```sh
mkdir -p backups   # `&& sudo chown 10001 backups` on a server; Docker Desktop's sharing needs none
docker compose --profile ops build ops
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
docker compose up -d backup-watch
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 unpacking to docker.io/library/birka-edge-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
{"started_at": "2026-12-03T14:19:55.267624+00:00", "ok": true, "problems": [], "archive": "birka-20261203T141955Z.dump.age", "bytes": 361092, "rows": 93, "drill": {"ok": true, "restore_seconds": 0.186, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-03T14:19:55.752601+00:00"}
{
  "started_at": "2026-12-03T14:19:55.267624+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261203T141955Z.dump.age",
  "bytes": 361092,
  "rows": 93,
  "drill": {
    "ok": true,
    "restore_seconds": 0.186,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-03T14:19:55.752601+00:00"
}
{"state": "OK", "checked_at": "2026-12-03T14:19:57.555834+00:00", "latest": {"finished_at": "2026-12-03T14:19:55.752601+00:00", "ok": true, "archive": "birka-20261203T141955Z.dump.age", "problems": []}}
 Image birka-edge-check-ops Building 
 Image birka-edge-check-ops Built 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-ops-run-d85ad72687ed Creating 
 Container birka-edge-check-ops-run-d85ad72687ed Created 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-backup-watch-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-run-0452bb4bb53c Creating 
 Container birka-edge-check-backup-watch-run-0452bb4bb53c Created
```

- held: `last-run.json`: "ok": true

- held: the owner's «Резервні копії»: state OK, a good night 2026-12-03T14:19:55.267624Z

**8. The owner's computer collects (step 4)** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-1203/old-server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-1203/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds the first night

## Step 8a: being told when something fails

**8a.1. An administrator in .env, a part of it not a number** — held (exit 0, 8.6 s)

```sh
docker compose up -d backup-watch
sleep 8
docker compose logs backup-watch | grep backup_watch.started | tail -1
```

```
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 1, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-03T14:19:59.779219Z"}
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-backup-watch-1 Started
```

**The watcher's start** — ran (exit 0, 0.1 s)

```sh
docker compose logs backup-watch | grep backup_watch.started | tail -1
```

```
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 1, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-03T14:19:59.779219Z"}
```

- held: the watcher has one administrator; the part not a number is dropped

**8a.3. docker compose stop api   # wait 6 minutes** — held (exit 0, 0.6 s)

```sh
docker compose stop api
```

```
Container birka-edge-check-api-1 Stopping 
 Container birka-edge-check-api-1 Stopped
```

**What the watcher recorded while the app did not answer** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT kind, reason FROM server_incident WHERE ended_at IS NULL;
SQL
```

```
NOT_ANSWERING|Сервер застосунку не відповідає.
```

- held: an incident is open while the app does not answer: `NOT_ANSWERING|Сервер застосунку не відповідає.`

**8a.3. docker compose start api   # within a minute: it works again** — held (exit 0, 0.2 s)

```sh
docker compose start api
```

```
Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-api-1 Started
```

- held: once ready, the incident closes within 20 s more, and the owner's section shows it among the recent: [('NOT_ANSWERING', 'Сервер застосунку не відповідає.')]

## Step 9: the shops' existing stock, before anything moves

**9.2. The validator, from the repository's `backend/`** — exit 0

```sh
python -m scripts.check_stock_file zoshyt-1.json
```

```
OK: ~/.cache/birka-runtime/rehearsal-1203/owners-computer/zoshyt-1.json: 3 рядки, 1 фото
```

- held: zoshyt-1.json passes the validator

**9.2. The validator, from the repository's `backend/`** — exit 0

```sh
python -m scripts.check_stock_file zoshyt-2.json
```

```
OK: ~/.cache/birka-runtime/rehearsal-1203/owners-computer/zoshyt-2.json: 1 рядок, 1 фото
```

- held: zoshyt-2.json passes the validator

**9.2. The validator, from the repository's `backend/`** — exit 0

```sh
python -m scripts.check_stock_file zoshyt-9.json
```

```
OK: ~/.cache/birka-runtime/rehearsal-1203/owners-computer/zoshyt-9.json: 1 рядок, 1 фото
```

- held: zoshyt-9.json passes the validator

9.3. «Каталог»: «Лоран шоколад» (M, L) and «Лоран бежевий» (S, M, L, XL), created by the owner before the review.

9.4. «Новий список» → the shared warehouse → «Завантажити файл» zoshyt-1.json: IN_REVIEW, 3 lines.

- held: 9.4. «Додати файл» zoshyt-2.json: 201

- held: 9.4. «Додати файл» zoshyt-9.json: 201

- held: 9.4. «Додати рядки вручну», a page the parser could not read: 201

- held: 9.4. the same file a second time is refused (409: {"code":"SNAPSHOT_CONFLICT","message":"This file is already in the list","details":{"reason":"PART_DUPLICATE","part_id":"5578e6dc-dc73-4ed7-ba51-9f5a4f3b68bb","part_no":1,"file_name":"zoshyt-1.json"}})

- held: 9.4. «Прибрати файл» zoshyt-9.json, the wrong notebook: 200

- held: while the list waits, the warehouse waits: a delivery and a sale there are refused (delivery 409: {"code":"OPENING_LIST_PENDING","message":"An opening list waits for this warehouse; approve or reject it first","details":{"location_ids":["9c4d256d-8949-4a9f-8; sale 409: {"code":"OPENING_LIST_PENDING","message":"An opening list waits for this warehouse; approve or reject it first","details":{"location_ids":["9c4d256d-8949-4a9f-8)

The list's lines: [(1, 'Лоран шоколад M 3 шт 1850', 'NEEDS_REVIEW'), (2, 'Лоран бежевий S-1 M-2 L-1', 'NEEDS_REVIEW'), (3, 'Разом 7 шт', 'NEEDS_REVIEW'), (4, 'Лоран шоколад L-2', 'NEEDS_REVIEW'), (6, 'Лоран бежевий XL 1 шт', 'NEEDS_REVIEW')]

- held: the list holds the two files' and the typed page's lines, the removed file's gone

- held: 9.5. line 1 «Лоран шоколад M 3 шт 1850» answered (200)

- held: 9.5. line 2 «Лоран бежевий S-1 M-2 L-1» answered (200)

- held: 9.5. line 3 «Разом 7 шт» answered (200)

- held: 9.5. line 4 «Лоран шоколад L-2» answered (200)

- held: 9.5. line 6 «Лоран бежевий XL 1 шт» answered (200)

- held: 9.6. the owner approves the list (200)

- held: «Залишки» hold what the list said, 10 coats: {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 2, 'Лоран бежевий бежевий L': 1, 'Лоран бежевий бежевий XL': 1, 'Лоран шоколад шоколад M': 3, 'Лоран шоколад шоколад L': 2}

- held: 9.7. a paper sale of the first days, «з паперу», 2026-12-02T15:30, typed by the seller after the approval (201; mark {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-12-02T13:30:00Z', 'first_days': True})

- held: 9.8. then a delivery of 2 is received (201)

- held: a second list for the opened warehouse starts as a record (IN_REVIEW) and holds nothing back: a delivery of 1 is received (201)

- held: its approval is refused: the warehouse took its list (409: {"code":"OPENING_BALANCE_CONFLICT","message":"This warehouse already has stock history; an opening balance cannot be added to it","details":{"location_id":"9c4d256d-8949-4a9f-844d-e9e6894ce07c"}})

- held: and it is rejected (200)

## Step 10: check it

- held: «Залишки»: the list's 10, less the paper sale, plus deliveries of 2 and 1: {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 1, 'Лоран бежевий бежевий L': 1, 'Лоран бежевий бежевий XL': 1, 'Лоран шоколад шоколад M': 6, 'Лоран шоколад шоколад L': 2}

**10. A sign-in's address in the API's log** — ran (exit 0, 0.1 s)

```sh
docker compose logs api | grep -i 'auth/telegram' | tail -1
```

```
api-1  | 172.19.0.1:0 - "POST /api/v1/auth/telegram HTTP/1.1" 200
```

**Caddy's own address** — ran (exit 0, 0.1 s)

```sh
docker compose exec -T caddy hostname -i
```

```
172.19.0.2 172.18.0.5
```

- held: the API logs the address Caddy forwards, not Caddy's own (['172.19.0.2']); on Docker Desktop that is the VM's gateway, on a server the phone's

# Part 2. Used, backed up, and lost

Through the app: four sales, three in parts (Ганна and Марія paid off, Ірина owes 1000).

**Ганна's debt closed two years ago (SQL, for the rehearsal only: past her term)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
UPDATE customer_credit SET closed_at = now() - interval '2 years' WHERE id = '2c463b18-6777-4fb3-a9c8-f08e6f4b63d3';
SQL
```

```
UPDATE 1
```

**The night (cron's command, by hand)** — held (exit 0, 2.1 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
{"started_at": "2026-12-03T14:27:12.762606+00:00", "ok": true, "problems": [], "archive": "birka-20261203T142712Z.dump.age", "bytes": 380169, "rows": 227, "drill": {"ok": true, "restore_seconds": 0.185, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-03T14:27:13.215873+00:00"}
{
  "started_at": "2026-12-03T14:27:12.762606+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261203T142712Z.dump.age",
  "bytes": 380169,
  "rows": 227,
  "drill": {
    "ok": true,
    "restore_seconds": 0.185,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-03T14:27:13.215873+00:00"
}
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-ops-run-b01a8cfc6f29 Creating 
 Container birka-edge-check-ops-run-b01a8cfc6f29 Created
```

**Ганна is still named when the night is taken** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT customer_name FROM customer_credit WHERE id = '2c463b18-6777-4fb3-a9c8-f08e6f4b63d3';
SQL
```

```
Ганна Давня
```

At the night: {'on_hand': {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 1, 'Лоран бежевий бежевий L': 1, 'Лоран бежевий бежевий XL': 1, 'Лоран шоколад шоколад M': 3, 'Лоран шоколад шоколад L': 1}, 'sales': 5}.

After the night: a sale (60bb2dff), and Марія asked to be erased: {'erased': 1, 'still_open': 0, 'network': True, 'credit': {'id': '315c1713-8f5e-4c3f-ab9e-080ca840607c', 'sale_id': 'ec1a728f-e2fe-4020-90ef-8537e5f47f6b', 'store_id': 'd72c4ce2-2ac5-4f7d-8747-6734d608cb55', 'store_name': 'Магазин на Ринку, ряд 5', 'store_state': 'ACTIVE', 'customer_name': None, 'customer_phone': None, 'customer_erased_at': '2026-12-03T14:27:13.607838Z', 'amount': '1500.00', 'currency_code': 'UAH', 'status': 'SETTLED', 'paid': '1500.00', 'returned': '0.00', 'cash_back': '0.00', 'written_off': '0.00', 'owed': '0.00', 'opened_at': '2026-12-03T14:27:11.189031Z', 'last_payment_at': '2026-12-03T14:27:11.230734Z', 'closed_at': '2026-12-03T14:27:11.232436Z', 'goods': ['Лоран шоколад шоколад × 1'], 'entries': [{'kind': 'PAYMENT', 'amount': '500.00', 'cash_back': '0.00', 'at': '2026-12-03T14:27:11.189031Z', 'by': 'Власниця', 'note': None, 'taken_at': None, 'payment_method': 'CASH', 'corrected': False, 'outage': None}, {'kind': 'PAYMENT', 'amount': '1000.00', 'cash_back': '0.00', 'at': '2026-12-03T14:27:11.230734Z', 'by': 'Власниця', 'note': None, 'taken_at': None, 'payment_method': 'CASH', 'corrected': False, 'outage': None}]}}.

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-1203/old-server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-1203/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds both nights: ['birka-20261203T141955Z', 'birka-20261203T142712Z']

**Restoring, step 7, on the old database before it goes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-03 14:27:12+00'
ORDER BY created_at;
SQL
```

```
315c1713-8f5e-4c3f-ab9e-080ca840607c|2026-12-03 14:27:13.605824+00
```

- held: the query lists Марія's debt alone: ['315c1713-8f5e-4c3f-ab9e-080ca840607c']

**The old server is lost, its volumes too** — held (exit 0, 1.1 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-edge-check-caddy-1 Stopped 
 Container birka-edge-check-caddy-1 Removing 
 Container birka-edge-check-backup-watch-1 Stopped 
 Container birka-edge-check-backup-watch-1 Removing 
 Container birka-edge-check-caddy-1 Removed 
 Container birka-edge-check-web-1 Stopping 
 Container birka-edge-check-api-1 Stopping 
 Container birka-edge-check-web-1 Stopped 
 Container birka-edge-check-web-1 Removing 
 Container birka-edge-check-backup-watch-1 Removed 
 Container birka-edge-check-web-1 Removed 
 Container birka-edge-check-api-1 Stopped 
 Container birka-edge-check-api-1 Removing 
 Container birka-edge-check-api-1 Removed 
 Container birka-edge-check-db-1 Stopping 
 Container birka-edge-check-db-1 Stopped 
 Container birka-edge-check-db-1 Removing 
 Container birka-edge-check-db-1 Removed 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_web_dist Removing 
 Network birka-edge-check_default Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_data Removed 
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

# Part 3. Restoring for real (backup runbook), on a new server

- held: 1. the newest night whose drill held: `['birka-20261203T142712Z']`

**2.** `age --decrypt -i birka-backup-key.txt -o birka.dump birka-20261203T142712Z.dump.age` (age from the ops image, `--network none`) — exit 0; `shasum -a 256 birka.dump`: 67092f537f0932c0…

- held: 2. opened with the owner's key; its SHA-256 equals `archive_sha256`

The new server: a fresh clone at the same commit, the old `.env` (from the password manager), `birka.dump` copied into `infra/backups/`; built as the install's step 3 builds.

**Install step 3's build** — held (exit 0, 1.2 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
 Image birka-edge-check-backup-watch Built 
 Image birka-edge-check-web Built 
 Image birka-edge-check-api Built 
 Image birka-edge-check-ops Building 
 Image birka-edge-check-ops Built
```

**3. The database alone** — held (exit 0, 5.7 s)

```sh
docker compose up -d --wait db
```

```
Network birka-edge-check_default Creating 
 Volume birka-edge-check_db_data Creating 
 Volume birka-edge-check_db_data Created 
 Network birka-edge-check_default Created 
 Container birka-edge-check-db-1 Creating 
 Container birka-edge-check-db-1 Created 
 Container birka-edge-check-db-1 Starting 
 Container birka-edge-check-db-1 Started 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy
```

**4. The restore, through the database's own container** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
```

```

```

**5. The schema (nothing to do: the code is the night's) and the app's role** — held (exit 0, 1.3 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-ops-run-f19f1743fa44 Creating 
 Container birka-edge-check-ops-run-f19f1743fa44 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-edge-check-ops-run-ab3fc0b29b33 Creating 
 Container birka-edge-check-ops-run-ab3fc0b29b33 Created
```

**6. Start** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-db-1 Running 
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_web_dist Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Creating 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_data Created 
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
```

- held: 6. signed in, a stock view: the night's stock and sales are back, the sale after it is not: {'on_hand': {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 1, 'Лоран бежевий бежевий L': 1, 'Лоран бежевий бежевий XL': 1, 'Лоран шоколад шоколад M': 3, 'Лоран шоколад шоколад L': 1}, 'sales': 5}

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

- held: the new server's API connects as birka_app

**6. The plaintext dump deleted once the shop runs** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

**7. Ганна, past her term** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT customer_name IS NULL FROM customer_credit WHERE id = '2c463b18-6777-4fb3-a9c8-f08e6f4b63d3';
SQL
```

```
t
```

- held: 7. the watcher erased Ганна, past her term, soon after it started

**7. On the restored server, the names of those asked since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id, customer_name FROM customer_credit WHERE id IN ('315c1713-8f5e-4c3f-ab9e-080ca840607c');
SQL
```

```
315c1713-8f5e-4c3f-ab9e-080ca840607c|Марія Пізня
```

- held: Марія's name is back: `Марія Пізня`

- held: 7. the owner finds her in «Борги» and erases her again: {'erased': 1, 'still_open': 0, 'network': True, 'credit': {'id': '315c1713-8f5e-4c3f-ab9e-080ca840607c', 'sale_id': 'ec1a728f-e2fe-4020-90ef-8537e5f47f6b', 'store_id': 'd72c4ce2-2ac5-4f7d-8747-6734d608cb55', 'store_name': 'Магазин на Ринку, ряд 5', 'store_state': 'ACTIVE', 'customer_name': None, 'customer_phone': None, 'customer_erased_at': '2026-12-03T14:27:28.634040Z', 'amount': '1500.00', 'currency_code': 'UAH', 'status': 'SETTLED', 'paid': '1500.00', 'returned': '0.00', 'cash_back': '0.00', 'written_off': '0.00', 'owed': '0.00', 'opened_at': '2026-12-03T14:27:11.189031Z', 'last_payment_at': '2026-12-03T14:27:11.230734Z', 'closed_at': '2026-12-03T14:27:11.232436Z', 'goods': ['Лоран шоколад шоколад × 1'], 'entries': [{'kind': 'PAYMENT', 'amount': '500.00', 'cash_back': '0.00', 'at': '2026-12-03T14:27:11.189031Z', 'by': 'Власниця', 'note': None, 'taken_at': None, 'payment_method': 'CASH', 'corrected': False, 'outage': None}, {'kind': 'PAYMENT', 'amount': '1000.00', 'cash_back': '0.00', 'at': '2026-12-03T14:27:11.230734Z', 'by': 'Власниця', 'note': None, 'taken_at': None, 'payment_method': 'CASH', 'corrected': False, 'outage': None}]}}

**8. Backups on the new server: its first night, its state** — held (exit 0, 3.9 s)

```sh
mkdir -p backups
docker compose --profile ops run --rm ops
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
{"started_at": "2026-12-03T14:27:30.128540+00:00", "ok": true, "problems": [], "archive": "birka-20261203T142730Z.dump.age", "bytes": 380794, "rows": 229, "drill": {"ok": true, "restore_seconds": 0.188, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-03T14:27:30.604737+00:00"}
{"state": "OK", "checked_at": "2026-12-03T14:27:32.314613+00:00", "latest": {"finished_at": "2026-12-03T14:27:30.604737+00:00", "ok": true, "archive": "birka-20261203T142730Z.dump.age", "problems": []}}
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-ops-run-97d671b7d9ae Creating 
 Container birka-edge-check-ops-run-97d671b7d9ae Created 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-run-8d9fc8ff00f4 Creating 
 Container birka-edge-check-backup-watch-run-8d9fc8ff00f4 Created
```

**8. The owner's computer pointed at the new server** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-1203/new-server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-1203/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
3 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: 8. the new server's first night beside the old server's two: ['birka-20261203T141955Z', 'birka-20261203T142712Z', 'birka-20261203T142730Z']

- held: a sale on the new server (201)

**Removed** — ran (exit 0, 1.1 s)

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
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_db_data Removing 
 Network birka-edge-check_default Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

## Findings

- a seller who opens the app before being added signs in to no store (401, []): «Доступу ще немає»
