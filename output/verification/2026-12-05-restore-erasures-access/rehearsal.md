# Rehearsal: one restore for real, with customers erased and access changed since its night

Main at `3a45e9a2`; started 2026-12-05 01:38:54 EET. Compose project `birka-edge-check`, one server at a time; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

# Part 1. The old server, installed from main and used

## Steps 1-4: the code, the settings, the build, the start

`git clone` of this checkout stands for the clone from GitHub into /srv/birka; `git checkout 3a45e9a2`. The owner's backup key from `age-keygen` (the ops image, `--network none`), for `.env`.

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

**3. Build, database, migration, check, the app's role** — held (exit 0, 9.5 s)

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
 Container birka-edge-check-ops-run-bd6cb587e7d3 Creating 
 Container birka-edge-check-ops-run-bd6cb587e7d3 Created 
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
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-api-1 Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Volume birka-edge-check_caddy_data Created 
 Volume birka-edge-check_caddy_config Created 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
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

**6-7. The owner and the places; Оксана, Дарина and Ніна, sellers of MAIN; Лариса, its manager; 8's directory** — held (exit 0, 4.5 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 \
  --store MAIN --role SELLER --name "Оксана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000406 \
  --store MAIN --role SELLER --name "Дарина"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store MAIN --role SELLER --name "Ніна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role MANAGER --name "Лариса"
docker compose run --rm --no-deps api python -m scripts.people list
mkdir -p backups
```

```
 Container birka-edge-check-api-run-d3857b2128d0 Created 
seed complete for organization a8ebe717-02b0-4356-87df-2edfef07616d
 Container birka-edge-check-api-run-baa1bca3eeb0 Creating 
 Container birka-edge-check-api-run-baa1bca3eeb0 Created 
2026-12-04 23:39:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=47dc63d0-196c-40a6-a0f9-b90e48a48f00 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-8483fbbf15b3 Creating 
 Container birka-edge-check-api-run-8483fbbf15b3 Created 
2026-12-04 23:39:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=58d3f0e2-f33f-495f-9f87-e1b6a8127f0c role=SELLER
granted: 700000406 is SELLER in MAIN
 Container birka-edge-check-api-run-00caaa97490f Creating 
 Container birka-edge-check-api-run-00caaa97490f Created 
2026-12-04 23:39:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=99e418e8-f187-49fb-96cb-aa04077895fd role=SELLER
granted: 700000407 is SELLER in MAIN
 Container birka-edge-check-api-run-be9932b44836 Creating 
 Container birka-edge-check-api-run-be9932b44836 Created 
2026-12-04 23:39:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=3d963561-93de-4966-a77a-edde1ee774da role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-edge-check-api-run-a70e7637e4b9 Creating 
 Container birka-edge-check-api-run-a70e7637e4b9 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

Through the API: Лоран шоколад M and L delivered; three sales in parts, of 1 500 with 500 paid; Марія and Ганна then paid off, Ірина owes 1 000.

- held: Оксана's and Дарина's phones signed in; a seller's «Покупці» names the three customers

# Part 2. The night, then customers erased and access changed

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-ops-run-750e756d88fa Creating 
 Container birka-edge-check-ops-run-750e756d88fa Created 
{"started_at": "2026-12-04T23:39:15.573446+00:00", "ok": true, "problems": [], "archive": "birka-20261204T233915Z.dump.age", "bytes": 369375, "rows": 144, "drill": {"ok": true, "restore_seconds": 0.189, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-04T23:39:16.067619+00:00"}
{
  "started_at": "2026-12-04T23:39:15.573446+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261204T233915Z.dump.age",
  "bytes": 369375,
  "rows": 144,
  "drill": {
    "ok": true,
    "restore_seconds": 0.189,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-04T23:39:16.067619+00:00"
}
```

**After the night, on the owner's word: Оксана's phone lost (sign-out); Дарина taken out of MAIN, the last store Дарина had; Ніна given SECOND; Лариса made a seller** — held (exit 0, 3.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 \
  --store MAIN
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-1dffb75ed282 Creating 
 Container birka-edge-check-api-run-1dffb75ed282 Created 
2026-12-04 23:39:19 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=beb5fe7c-0ef6-4e8f-b94c-20396b218580
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-edge-check-api-run-07391221f5bd Creating 
 Container birka-edge-check-api-run-07391221f5bd Created 
2026-12-04 23:39:19 [info     ] people.removed                 [app.modules.identity.people] membership_id=58d3f0e2-f33f-495f-9f87-e1b6a8127f0c sign_ins_ended=True
removed: 700000406 from MAIN
 Container birka-edge-check-api-run-17fcabcf1782 Creating 
 Container birka-edge-check-api-run-17fcabcf1782 Created 
2026-12-04 23:39:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=4a2ce0fa-892b-49e5-bae8-0d7ef9a03bb1 role=SELLER
granted: 700000407 is SELLER in SECOND
 Container birka-edge-check-api-run-f6b9564f1377 Creating 
 Container birka-edge-check-api-run-f6b9564f1377 Created 
2026-12-04 23:39:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=3d963561-93de-4966-a77a-edde1ee774da role=SELLER
granted: 700000432 is SELLER in MAIN
 Container birka-edge-check-api-run-b1fecdd83160 Creating 
 Container birka-edge-check-api-run-b1fecdd83160 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

- held: on the old server: the two names erased (the owner, on request); the lost phone refused (401); Дарина cannot sign in; Ніна has SECOND; SECOND blocked; one more sale

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-erasures-access-1205/old-server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-erasures-access-1205/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds it: birka-20261204T233915Z

**Restoring's step 7, its first query, on the old database before it goes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-04 23:39:15+00'
ORDER BY created_at;
SQL
```

```
ed273108-ea8f-4435-82e9-9c3cfda183ec|2026-12-04 23:39:18.397498+00
1763901b-f5a8-4766-b6de-5f9907e042c1|2026-12-04 23:39:18.423175+00
```

**Restoring's step 8, its query, the same** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-04 23:39:15+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-04 23:39:19.119745+00|people.signed_out||{"session_epoch": 1, "telegram_user_id": 700000402}
2026-12-04 23:39:19.879261+00|people.removed||{"role": "SELLER", "store": "MAIN", "active": false, "telegram_user_id": 700000406}
2026-12-04 23:39:20.650076+00|people.granted||{"role": "SELLER", "store": "SECOND", "active": true, "telegram_user_id": 700000407}
2026-12-04 23:39:21.405653+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000432}
2026-12-04 23:39:22.296211+00|store.blocked|Магазин у ТЦ|{"state": "BLOCKED"}
```

- held: step 7 lists both erasures

- held: step 8 lists the sign-out, the removal, the two grants and the block: ['people.signed_out', 'people.removed', 'people.granted', 'people.granted', 'store.blocked']

**The old server is lost, its volumes too** — held (exit 0, 1.1 s)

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
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_web_dist Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_caddy_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

# Part 3. Restoring for real (backup runbook), steps 1-9 as written, on a new server

- held: 1-2. the newest night, opened with the owner's key; its SHA-256 equals `archive_sha256`

**3. Install step 3's build; `birka.dump` in `backups/`; the database alone** — held (exit 0, 6.8 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
```

```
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
Container birka-edge-check-ops-run-fba309801efd Creating 
 Container birka-edge-check-ops-run-fba309801efd Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-edge-check-ops-run-f6e5b02d8167 Creating 
 Container birka-edge-check-ops-run-f6e5b02d8167 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**6. Start** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_web_dist Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Container birka-edge-check-api-1 Creating 
 Volume birka-edge-check_caddy_config Created 
 Volume birka-edge-check_web_dist Created 
 Container birka-edge-check-web-1 Creating 
 Volume birka-edge-check_caddy_data Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-caddy-1 Creating 
 Container birka-edge-check-backup-watch-1 Created 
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

- held: 6. the night's stock and sales are back, the sale after it is not: {'sales': 3, 'on_hand': {'Лоран шоколад шоколад M': 8, 'Лоран шоколад шоколад L': 9}}

Right after step 6, before steps 7 and 8: {'the lost phone': 200, 'its «Покупці»': (200, ['Ірина Винна', 'Ганна Давня', 'Марія Пізня']), 'with phone numbers': 3, 'Дарина signs in': 200, "Ніна's stores": ['MAIN'], 'SECOND': 'ACTIVE'}

- held: the restore brought back both erased names and the lost phone's sign-in: from step 6's start the lost phone reads «Покупці», the two names erased on request among them, with their phone numbers

**7. On the restored server, the names of those listed** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id, customer_name FROM customer_credit WHERE id IN ('ed273108-ea8f-4435-82e9-9c3cfda183ec', '1763901b-f5a8-4766-b6de-5f9907e042c1');
SQL
```

```
ed273108-ea8f-4435-82e9-9c3cfda183ec|Марія Пізня
1763901b-f5a8-4766-b6de-5f9907e042c1|Ганна Давня
```

- held: 7. both names read for the owner

- held: 7. the owner erases both again («Стерти дані покупця», through the API)

**8. The people made again on the owner's word, the sign-out first** — held (exit 0, 3.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 \
  --store MAIN
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-caa13f7cf711 Creating 
 Container birka-edge-check-api-run-caa13f7cf711 Created 
2026-12-04 23:39:37 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=beb5fe7c-0ef6-4e8f-b94c-20396b218580
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-edge-check-api-run-8115faf1ea35 Creating 
 Container birka-edge-check-api-run-8115faf1ea35 Created 
2026-12-04 23:39:38 [info     ] people.removed                 [app.modules.identity.people] membership_id=58d3f0e2-f33f-495f-9f87-e1b6a8127f0c sign_ins_ended=True
removed: 700000406 from MAIN
 Container birka-edge-check-api-run-3949b9ee7c7f Creating 
 Container birka-edge-check-api-run-3949b9ee7c7f Created 
2026-12-04 23:39:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=b60d636c-ef91-41b4-8a24-8c99156f502d role=SELLER
granted: 700000407 is SELLER in SECOND
 Container birka-edge-check-api-run-994ddc337b11 Creating 
 Container birka-edge-check-api-run-994ddc337b11 Created 
2026-12-04 23:39:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=3d963561-93de-4966-a77a-edde1ee774da role=SELLER
granted: 700000432 is SELLER in MAIN
 Container birka-edge-check-api-run-4d43a9b14f9d Creating 
 Container birka-edge-check-api-run-4d43a9b14f9d Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

- held: 8. made again: the lost phone refused, Дарина out, Ніна in SECOND, SECOND blocked on «Магазини» (through its request): {'the lost phone': 401, 'Дарина signs in': 401, "Ніна's stores": ['MAIN', 'SECOND'], 'SECOND': 'BLOCKED'}

The lost phone worked for 4 s of this script, from step 6's start to step 8's sign-out: steps 7 and 8 by hand take longer. Its «Покупці» after step 7 and before the sign-out: (200, ['Ірина Винна', '—', '—']).

**`scripts.people list`** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-4e0356c6da78 Creating 
 Container birka-edge-check-api-run-4e0356c6da78 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

- held: the people's list after step 8 (Лариса a seller again)

**6's plaintext dump deleted; 9. the new server's first night, its state** — held (exit 0, 4.0 s)

```sh
rm backups/birka.dump
docker compose --profile ops run --rm ops
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-ops-run-0ccfaa503509 Creating 
 Container birka-edge-check-ops-run-0ccfaa503509 Created 
{"started_at": "2026-12-04T23:39:43.101787+00:00", "ok": true, "problems": [], "archive": "birka-20261204T233943Z.dump.age", "bytes": 371159, "rows": 154, "drill": {"ok": true, "restore_seconds": 0.188, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-04T23:39:43.590237+00:00"}
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-run-8ec93ec191d9 Creating 
 Container birka-edge-check-backup-watch-run-8ec93ec191d9 Created 
{"state": "OK", "checked_at": "2026-12-04T23:39:45.368962+00:00", "latest": {"finished_at": "2026-12-04T23:39:43.590237+00:00", "ok": true, "archive": "birka-20261204T233943Z.dump.age", "problems": []}}
```

**This new server goes too, for part 4** — held (exit 0, 1.2 s)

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
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

# Part 4. Restoring again from the same copy: step 8's people before step 6's start

**3. Install step 3's build; `birka.dump` in `backups/`; the database alone** — held (exit 0, 6.8 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
```

```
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

**5. The schema (nothing to do: the code is the night's) and the app's role** — held (exit 0, 1.4 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
Container birka-edge-check-ops-run-c1dd8aebe289 Creating 
 Container birka-edge-check-ops-run-c1dd8aebe289 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-edge-check-ops-run-1c2ff7e7635d Creating 
 Container birka-edge-check-ops-run-1c2ff7e7635d Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Step 8's people, on the owner's word, the sign-out first: `scripts.people` needs only the database** — held (exit 0, 3.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 \
  --store MAIN
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-78b5bb368846 Creating 
 Container birka-edge-check-api-run-78b5bb368846 Created 
2026-12-04 23:39:57 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=beb5fe7c-0ef6-4e8f-b94c-20396b218580
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-edge-check-api-run-807890a5a319 Creating 
 Container birka-edge-check-api-run-807890a5a319 Created 
2026-12-04 23:39:57 [info     ] people.removed                 [app.modules.identity.people] membership_id=58d3f0e2-f33f-495f-9f87-e1b6a8127f0c sign_ins_ended=True
removed: 700000406 from MAIN
 Container birka-edge-check-api-run-42ca1c6ff576 Creating 
 Container birka-edge-check-api-run-42ca1c6ff576 Created 
2026-12-04 23:39:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=9bbdd344-b28c-4013-832d-7d267a8fafdb role=SELLER
granted: 700000407 is SELLER in SECOND
 Container birka-edge-check-api-run-b1c7ec3cff70 Creating 
 Container birka-edge-check-api-run-b1c7ec3cff70 Created 
2026-12-04 23:39:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=3d963561-93de-4966-a77a-edde1ee774da role=SELLER
granted: 700000432 is SELLER in MAIN
 Container birka-edge-check-api-run-486fa1855be8 Creating 
 Container birka-edge-check-api-run-486fa1855be8 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

**6. Start** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Network birka-edge-check_edge Creating 
 Volume birka-edge-check_web_dist Creating 
 Volume birka-edge-check_caddy_config Creating 
 Volume birka-edge-check_caddy_data Creating 
 Container birka-edge-check-backup-watch-1 Creating 
 Container birka-edge-check-api-1 Creating 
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

- held: from step 6's first answer the lost phone is refused and the people are as the owner left them: {'the lost phone': 401, 'its «Покупці»': (401, []), 'Дарина signs in': 401, "Ніна's stores": ['MAIN', 'SECOND']}

- held: then step 7 in the app (both erased again) and the store's state on «Магазини» (SECOND blocked)

- held: a sale on the restored server (201)

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

**Removed** — ran (exit 0, 1.1 s)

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
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_db_data Removing 
 Network birka-edge-check_edge Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_db_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

## Findings

None.
