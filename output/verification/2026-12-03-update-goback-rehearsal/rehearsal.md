# Rehearsal: a new version, and going back

From `50dbac4d` (main on 2026-10-10, schema `0038_customer_erasure`) to main at `2a03bbe6` (`0041_first_days_mark`); started 2026-12-03 19:00:38 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

# Part 1. The old release, `50dbac4d`, installed and used

**Install step 2: .env from the example** — held (exit 0, 0.0 s)

```sh
cp .env.example .env && chmod 600 .env
```

```

```

**POSTGRES_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.0 s)

```sh
openssl rand -base64 32
```

```
(not logged)
```

**BIRKA_APP_DB_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.0 s)

```sh
openssl rand -base64 32
```

```
(not logged)
```

**BIRKA_SESSION_SECRET: `openssl rand -base64 48`** — held (exit 0, 0.0 s)

```sh
openssl rand -base64 48
```

```
(not logged)
```

**Install steps 3, 4 and 8's directory, at `50dbac4d`** — held (exit 0, 12.7 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Network birka-edge-check_edge Creating 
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
{"status":"ready"}
```

**The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0038_customer_erasure
```

- held: the old release's schema is `0038_customer_erasure`

**Install steps 6 and 7: the owner, the places, a seller** — held (exit 0, 1.5 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER
```

```
Container birka-edge-check-api-run-010ab9e929bd Creating 
 Container birka-edge-check-api-run-010ab9e929bd Created 
seed complete for organization bf916213-4f68-4a5e-8fc5-2a899b2a2c49
 Container birka-edge-check-api-run-77e3044e038a Creating 
 Container birka-edge-check-api-run-77e3044e038a Created 
2026-12-03 17:00:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=d4a46e52-ae49-4b87-861f-73aada39bff0 role=SELLER
granted: 700000402 is SELLER in MAIN
```

Used at the old release: an opening list of 7 approved, a delivery of 4, four sales (one typed from paper during an outage, «продано під час збою», yesterday 18:00; two in parts), Марія paid off. State: {'on_hand': {'Лоран шоколад шоколад L': 4, 'Лоран шоколад шоколад M': 2, 'Лоран бежевий бежевий M': 1}, 'sales': 4, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('1000.00')}, 'names': {'Марія Пізня': 'Марія Пізня', 'Ірина Винна': 'Ірина Винна'}}

- held: four sales; Марія paid off, Ірина owes 1000

- held: the old release's paper sale carries its mark: {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-12-02T16:00:00Z'}

# Part 2. A new version: `50dbac4d` → `2a03bbe6`

**A new version (server runbook), the block whole** — held (exit 0, 9.6 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 2a03bbe6
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-edge-check-ops-run-f7aee438ae17 Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

- held: the update's first line took a backup: ['birka-20261203T170056Z']

- held: its manifest names the previous release's head: `alembic_revision` `0038_customer_erasure`

**The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

- held: migrated to `0041_first_days_mark`

**What the API runs: its release, and its code's newest migration** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
```

```
2a03bbe6
0041_first_days_mark.py
```

- held: the API runs `2a03bbe6`, its code's newest migration `0041_first_days_mark`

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

**Each container as Docker runs it** — held (exit 0, 0.4 s)

```sh
for s in db api backup-watch caddy web; do for id in $(docker compose ps -a -q $s); do printf '%s ' $s; docker inspect -f '{{.HostConfig.Privileged}} {{.HostConfig.ReadonlyRootfs}} {{.HostConfig.CapDrop}} {{.HostConfig.CapAdd}} {{.HostConfig.Memory}} {{.HostConfig.MemorySwap}}' $id; done; done
```

```
db false true [ALL] [CAP_CHOWN CAP_DAC_READ_SEARCH CAP_FOWNER CAP_SETGID CAP_SETUID] 1073741824 1073741824
api false true [ALL] [] 805306368 805306368
backup-watch false true [ALL] [] 536870912 536870912
caddy false true [ALL] [CAP_NET_BIND_SERVICE] 268435456 268435456
web false true [ALL] [] 134217728 134217728
```

- held: every container held

- held: stock, sales and debts as they were: {'on_hand': {'Лоран бежевий бежевий M': 1, 'Лоран шоколад шоколад M': 2, 'Лоран шоколад шоколад L': 4}, 'sales': 4, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('1000.00')}, 'names': {'Марія Пізня': 'Марія Пізня', 'Ірина Винна': 'Ірина Винна'}}

- held: the old release's paper sale reads as an outage's, not «з паперу»: {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-12-02T16:00:00Z', 'first_days': False}

- held: a page left open sends an outage's mark as it always did (no `first_days`): taken (201), an outage's ({'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-12-02T17:00:00Z', 'first_days': False})

# Part 3. Going back, 2: the downgrade, while it is lossless

**The previous release's head revision, in the manifest of the backup the update took first** — held (exit 0, 0.0 s)

```sh
grep alembic_revision backups/birka-20261203T170056Z.json
```

```
"alembic_revision": "0038_customer_erasure",
```

- held: the runbook's `grep` prints the head the downgrade takes: `"alembic_revision": "0038_customer_erasure",`

**Going back, 2 (server runbook), the block** — held (exit 0, 8.7 s)

```sh
docker compose --profile ops run --rm ops       # a backup first
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0038_customer_erasure
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 50dbac4d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
#16 DONE 0.4s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0038_customer_erasure
```

**Is sale.outage_first_days there (0041)?** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM information_schema.columns WHERE table_name = 'sale' AND column_name = 'outage_first_days';
SQL
```

```
0
```

**The stocktake's tables (0040)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE 'stocktake%';
SQL
```

```
0
```

- held: the schema is `0038_customer_erasure` again: no first days' column, no stocktake tables

**What the API runs: its release, and its code's newest migration** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
```

```
50dbac4d
0038_customer_erasure.py
```

- held: the API runs `50dbac4d`

- held: stock, sales and debts as before going back: {'on_hand': {'Лоран шоколад шоколад L': 3, 'Лоран шоколад шоколад M': 2, 'Лоран бежевий бежевий M': 1}, 'sales': 5, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('1000.00')}, 'names': {'Марія Пізня': 'Марія Пізня', 'Ірина Винна': 'Ірина Винна'}}

**Updated again: the block whole** — held (exit 0, 9.5 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 2a03bbe6
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-edge-check-ops-run-9ca5ab6d87f2 Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

**What the API runs: its release, and its code's newest migration** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
```

```
2a03bbe6
0041_first_days_mark.py
```

- held: migrated again; the API runs main

- held: and nothing changed

# Part 4. What only the new version records

- held: the stocktake's tables, made again by the migration, are the app's to read: `scripts.app_role` gave their rights (200)

A stocktake of the warehouse: «Лоран шоколад L» counted 2 of 3; finished, sums {'counted_positions': 1, 'unchecked_positions': 2, 'shortage_units': 1, 'shortage_positions': 1, 'surplus_units': 0, 'surplus_positions': 0}.

- held: Ірина pays 100, typed from paper during an outage (201)

**Going back, 2, asked once a stocktake exists** — ran (exit 1, 3.0 s)

```sh
docker compose --profile ops run --rm ops       # a backup first
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0038_customer_erasure
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 50dbac4d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py", line 196, in greenlet_spawn
    value = await result
            ^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 563, in _prepare_and_execute
    self._handle_exception(error)
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 513, in _handle_exception
    self._adapt_connection._handle_exception(error)
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 797, in _handle_exception
    raise translated_error from error
sqlalchemy.exc.DBAPIError: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.RaiseError'>: 0039 cannot hold a stocktake of a whole warehouse: 1 exist. Keep this revision.
[SQL: 
        DO $$
        DECLARE
            taken bigint;
        BEGIN
            SELECT count(*) INTO taken FROM stocktake;
            IF taken > 0 THEN
                RAISE EXCEPTION
                    '0039 cannot hold a stocktake of a whole warehouse: % exist. '
                    'Keep this revision.', taken;
            END IF;
        END $$;
        ]
(Background on this error at: https://sqlalche.me/e/20/dbapi)
```

- held: the downgrade is refused by `0040`: «0039 cannot hold a stocktake of a whole warehouse: 1 exist. Keep this revision.»

**The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

**Is sale.outage_first_days there (0041)?** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM information_schema.columns WHERE table_name = 'sale' AND column_name = 'outage_first_days';
SQL
```

```
1
```

**The stocktake's tables (0040)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE 'stocktake%';
SQL
```

```
3
```

- held: and changes nothing: the schema is still `0041`, its column too, though `0041`'s own downgrade had run before `0040` refused: one transaction

**What the API runs: its release, and its code's newest migration** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
```

```
2a03bbe6
0041_first_days_mark.py
```

- held: the new code still runs

- held: a first days' paper sale, «з паперу», three days back (201; {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-11-30T13:30:00Z', 'first_days': True})

Марія asked to be erased, after the update: {'erased': 1, 'still_open': 0, 'network': True, 'credit': {'id': '38f95e01-e77e-486b-9ea8-14b4a496c0d7', 'sale_id': '93d615a6-1c96-4ab8-b9e4-cfefe1a926a1', 'store_id': 'e1d2035a-cec9-4410-91f3-f407293d868b', 'store_name': 'Магазин на Ринку', 'store_state': 'ACTIVE', 'customer_name': None, 'customer_phone': None, 'customer_erased_at': '2026-12-03T17:01:28.798168Z', 'amount': '1500.00', 'currency_code': 'UAH', 'status': 'SETTLED', 'paid': '1500.00', 'returned': '0.00', 'cash_back': '0.00', 'written_off': '0.00', 'owed': '0.00', 'opened_at': '2026-12-03T17:00:55.247436Z', 'last_payment_at': '2026-12-03T17:00:55.282167Z', 'closed_at': '2026-12-03T17:00:55.284386Z', 'goods': ['Лоран бежевий бежевий × 1'], 'entries': [{'kind': 'PAYMENT', 'amount': '500.00', 'cash_back': '0.00', 'at': '2026-12-03T17:00:55.247436Z', 'by': 'Власниця', 'note': None, 'taken_at': None, 'payment_method': 'CASH', 'corrected': False, 'outage': None}, {'kind': 'PAYMENT', 'amount': '1000.00', 'cash_back': '0.00', 'at': '2026-12-03T17:00:55.282167Z', 'by': 'Власниця', 'note': None, 'taken_at': None, 'payment_method': 'CASH', 'corrected': False, 'outage': None}]}}.

State: {'on_hand': {'Лоран бежевий бежевий M': 1, 'Лоран шоколад шоколад M': 2, 'Лоран шоколад шоколад L': 1}, 'sales': 6, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('900.00')}, 'names': {'Марія Пізня': None, 'Ірина Винна': 'Ірина Винна'}}

# Part 5. Going back, 1: the code alone

**Going back, 1 (server runbook): the previous commit, the release, the build, `up -d`** — held (exit 0, 6.0 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 50dbac4d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
#16 DONE 0.4s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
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
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

**What the API runs: its release, and its code's newest migration** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
```

```
50dbac4d
0038_customer_erasure.py
```

- held: the old code runs (`50dbac4d`) on the schema left at `0041_first_days_mark`

- held: nothing recorded is lost: the stocktake's count is in the stock, Ірина owes 900, Марія erased: {'on_hand': {'Лоран шоколад шоколад L': 1, 'Лоран шоколад шоколад M': 2, 'Лоран бежевий бежевий M': 1}, 'sales': 6, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('900.00')}, 'names': {'Марія Пізня': None, 'Ірина Винна': 'Ірина Винна'}}

- held: the old code reads the first days' paper sale as an outage's, «продано під час збою»: {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-11-30T13:30:00Z'}

- held: from a page of the new version, the old code refuses, and nothing is recorded: a first days' paper sale 422; a payment typed from paper 422; a stocktake 404

- held: an ordinary sale on the old code (201)

**Fixed forward: the block whole** — held (exit 0, 9.8 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 2a03bbe6
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-edge-check-ops-run-dcf28787d393 Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

**What the API runs: its release, and its code's newest migration** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
```

```
2a03bbe6
0041_first_days_mark.py
```

- held: main runs again; nothing to migrate

- held: the old code's sale reads without a mark on the new

- held: the first days' sale is «з паперу» again

# Part 6. Going back, 2, asked once a first days' sale exists

**Going back, 2, asked again** — ran (exit 1, 3.1 s)

```sh
docker compose --profile ops run --rm ops       # a backup first
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0038_customer_erasure
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 50dbac4d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
            ^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 563, in _prepare_and_execute
    self._handle_exception(error)
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 513, in _handle_exception
    self._adapt_connection._handle_exception(error)
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 797, in _handle_exception
    raise translated_error from error
sqlalchemy.exc.DBAPIError: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.RaiseError'>: 0040 cannot hold the mark «з паперу»: 1 rows carry it. Keep this revision.
[SQL: 
        DO $$
        DECLARE
            marked bigint;
        BEGIN
            SELECT (SELECT count(*) FROM sale WHERE outage_first_days)
                 + (SELECT count(*) FROM refund WHERE outage_first_days)
                 + (SELECT count(*) FROM credit_entry WHERE outage_first_days)
            INTO marked;
            IF marked > 0 THEN
                RAISE EXCEPTION
                    '0040 cannot hold the mark «з паперу»: % rows carry it. '
                    'Keep this revision.', marked;
            END IF;
        END $$;
        ]
(Background on this error at: https://sqlalche.me/e/20/dbapi)
```

- held: refused by `0041`: «0040 cannot hold the mark «з паперу»: 1 rows carry it. Keep this revision.»

**The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

**What the API runs: its release, and its code's newest migration** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
```

```
2a03bbe6
0041_first_days_mark.py
```

- held: nothing changed; the new code runs

# Part 7. Going back, 3: everything, from the backup the update took first

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-update-1203/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
6 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds the night taken before the update: birka-20261203T170056Z

- held: restoring for real's steps 1-2: opened with the owner's key; its SHA-256 equals `archive_sha256`

**Restoring's step 7, its first query, while the database being left can be read (where going back whole now puts it)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-03 17:00:56+00'
ORDER BY created_at;
SQL
```

```
38f95e01-e77e-486b-9ea8-14b4a496c0d7|2026-12-03 17:01:28.795433+00
```

- held: before it goes, the query lists Марія's debt: `38f95e01-e77e-486b-9ea8-14b4a496c0d7|2026-12-03 17:01:28.795433+00`

**Going back, 3, on the same server (server runbook), the block** — held (exit 0, 15.4 s)

```sh
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 50dbac4d   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
docker compose rm -sf db && docker volume rm birka-edge-check_db_data   # birka_db_data on a server
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-ops-run-912edc1d1229 Created 
birka_app: created
72 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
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
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The schema's version** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0038_customer_erasure
```

**What the API runs: its release, and its code's newest migration** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
```

```
50dbac4d
0038_customer_erasure.py
```

- held: the schema is `0038_customer_erasure`, the API runs `50dbac4d`

- held: the state before the update is back exactly: {'on_hand': {'Лоран шоколад шоколад L': 4, 'Лоран шоколад шоколад M': 2, 'Лоран бежевий бежевий M': 1}, 'sales': 4, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('1000.00')}, 'names': {'Марія Пізня': 'Марія Пізня', 'Ірина Винна': 'Ірина Винна'}}

**The same query where going back whole had put it before this rehearsal: after the restore** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-03 17:00:56+00'
ORDER BY created_at;
SQL
```

```

```

- held: there, the query finds nothing: the audit log is the night's (``); the database being left was removed with its volume

**Step 7, on the restored database: the names of those asked since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id, customer_name FROM customer_credit WHERE id IN ('38f95e01-e77e-486b-9ea8-14b4a496c0d7');
SQL
```

```
38f95e01-e77e-486b-9ea8-14b4a496c0d7|Марія Пізня
```

- held: Марія's name is back: `Марія Пізня`

- held: the owner erases her again, on the old code

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

Left on the new version before going back whole: {'on_hand': {'Лоран бежевий бежевий M': 1, 'Лоран шоколад шоколад M': 1, 'Лоран шоколад шоколад L': 1}, 'sales': 7, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('900.00')}, 'names': {'Марія Пізня': None, 'Ірина Винна': 'Ірина Винна'}}.

**Removed** — ran (exit 0, 1.0 s)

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
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_db_data Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

**The kept images built at main again** — ran (exit 0, 2.3 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout -q 2a03bbe6
docker compose build && docker compose --profile ops build ops
```

```
#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built
```

## Findings

None.
