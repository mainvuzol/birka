# Rehearsal: a new version, and going back

From `50dbac4d` (main on 2026-10-10, schema `0038_customer_erasure`) to main at `2a03bbe6` (`0041_first_days_mark`); started 2026-12-03 18:57:22 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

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

**Install steps 3, 4 and 8's directory, at `50dbac4d`** — held (exit 0, 16.6 s)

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
 Volume birka-edge-check_caddy_config Created 
 Volume birka-edge-check_caddy_data Created 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-api-1 Created 
 Container birka-edge-check-backup-watch-1 Created 
 Container birka-edge-check-web-1 Created 
 Container birka-edge-check-caddy-1 Creating 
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
Container birka-edge-check-api-run-58199805ad02 Creating 
 Container birka-edge-check-api-run-58199805ad02 Created 
seed complete for organization 486a83f4-4ff4-4df5-afea-a01b030a8657
 Container birka-edge-check-api-run-e17a847d07d8 Creating 
 Container birka-edge-check-api-run-e17a847d07d8 Created 
2026-12-03 16:57:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=5b458db3-4f44-4aad-b1b2-ad07e2ae1607 role=SELLER
granted: 700000402 is SELLER in MAIN
```

Used at the old release: an opening list of 7 approved, a delivery of 4, four sales (one typed from paper during an outage, «продано під час збою», yesterday 18:00; two in parts), Марія paid off. State: {'on_hand': {'Лоран бежевий бежевий M': 1, 'Лоран шоколад шоколад L': 4, 'Лоран шоколад шоколад M': 2}, 'sales': 4, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('1000.00')}, 'names': {'Марія Пізня': 'Марія Пізня', 'Ірина Винна': 'Ірина Винна'}}

- held: four sales; Марія paid off, Ірина owes 1000

- held: the old release's paper sale carries its mark: {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-12-02T16:00:00Z'}

# Part 2. A new version: `50dbac4d` → `2a03bbe6`

**A new version (server runbook), the block whole** — held (exit 0, 15.0 s)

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
 Container birka-edge-check-ops-run-5846af5a9a1c Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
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

- held: the update's first line took a backup: ['birka-20261203T165743Z']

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

- DID NOT HOLD: the API runs `2a03bbe6`, its code's newest migration `0041_first_days_mark`

> **Finding:** the API runs `2a03bbe6`, its code's newest migration `0041_first_days_mark`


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

The previous release's head revision, read from the manifest of the backup the update took first (`backups/birka-20261203T165743Z.json`): `0038_customer_erasure`.

**Going back, 2 (server runbook), the block** — held (exit 0, 7.6 s)

```sh
docker compose --profile ops run --rm ops       # a backup first
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0038_customer_erasure
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 50dbac4d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
```

```
#16 unpacking to docker.io/library/birka-edge-check-ops:latest
#16 unpacking to docker.io/library/birka-edge-check-ops:latest 0.3s done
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
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-web-1 Exited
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

- DID NOT HOLD: the API runs `50dbac4d`

> **Finding:** the API runs `50dbac4d`


- held: stock, sales and debts as before going back: {'on_hand': {'Лоран бежевий бежевий M': 1, 'Лоран шоколад шоколад L': 3, 'Лоран шоколад шоколад M': 2}, 'sales': 5, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('1000.00')}, 'names': {'Марія Пізня': 'Марія Пізня', 'Ірина Винна': 'Ірина Винна'}}

**Updated again: the block whole** — held (exit 0, 11.5 s)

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
 Container birka-edge-check-ops-run-573c3ce7c77d Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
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
2a03bbe6
0041_first_days_mark.py
```

- DID NOT HOLD: migrated again; the API runs main

> **Finding:** migrated again; the API runs main


- held: and nothing changed

# Part 4. What only the new version records

- held: the stocktake's tables, made again by the migration, are the app's to read: `scripts.app_role` gave their rights (200)

A stocktake of the warehouse: «Лоран шоколад L» counted 2 of 3; finished, sums {'counted_positions': 1, 'unchecked_positions': 2, 'shortage_units': 1, 'shortage_positions': 1, 'surplus_units': 0, 'surplus_positions': 0}.

- held: Ірина pays 100, typed from paper during an outage (201)

**Going back, 2, asked once a stocktake exists** — ran (exit 1, 3.4 s)

```sh
docker compose --profile ops run --rm ops       # a backup first
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0038_customer_erasure
git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka checkout 50dbac4d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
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

- DID NOT HOLD: the new code still runs

> **Finding:** the new code still runs


- held: a first days' paper sale, «з паперу», three days back (201; {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-11-30T13:30:00Z', 'first_days': True})

Марія asked to be erased, after the update: {'erased': 1, 'still_open': 0, 'network': True, 'credit': {'id': '99c53d46-df66-4ddd-88e6-ecfa1cb5e27b', 'sale_id': '8600a0c0-49b3-4fca-b8b0-55b8e8e92faa', 'store_id': 'c33d565b-801d-42f6-8a86-22073d7c130c', 'store_name': 'Магазин на Ринку', 'store_state': 'ACTIVE', 'customer_name': None, 'customer_phone': None, 'customer_erased_at': '2026-12-03T16:58:24.628696Z', 'amount': '1500.00', 'currency_code': 'UAH', 'status': 'SETTLED', 'paid': '1500.00', 'returned': '0.00', 'cash_back': '0.00', 'written_off': '0.00', 'owed': '0.00', 'opened_at': '2026-12-03T16:57:42.087160Z', 'last_payment_at': '2026-12-03T16:57:42.120690Z', 'closed_at': '2026-12-03T16:57:42.122873Z', 'goods': ['Лоран бежевий бежевий × 1'], 'entries': [{'kind': 'PAYMENT', 'amount': '500.00', 'cash_back': '0.00', 'at': '2026-12-03T16:57:42.087160Z', 'by': 'Власниця', 'note': None, 'taken_at': None, 'payment_method': 'CASH', 'corrected': False, 'outage': None}, {'kind': 'PAYMENT', 'amount': '1000.00', 'cash_back': '0.00', 'at': '2026-12-03T16:57:42.120690Z', 'by': 'Власниця', 'note': None, 'taken_at': None, 'payment_method': 'CASH', 'corrected': False, 'outage': None}]}}.

State: {'on_hand': {'Лоран бежевий бежевий M': 1, 'Лоран шоколад шоколад M': 2, 'Лоран шоколад шоколад L': 1}, 'sales': 6, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('900.00')}, 'names': {'Марія Пізня': None, 'Ірина Винна': 'Ірина Винна'}}

# Part 5. Going back, 1: the code alone

**Going back, 1 (server runbook): the previous commit, the release, the build, `up -d`** — held (exit 0, 6.3 s)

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
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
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

- DID NOT HOLD: the old code runs (`50dbac4d`) on the schema left at `0041_first_days_mark`

> **Finding:** the old code runs (`50dbac4d`) on the schema left at `0041_first_days_mark`


- held: nothing recorded is lost: the stocktake's count is in the stock, Ірина owes 900, Марія erased: {'on_hand': {'Лоран бежевий бежевий M': 1, 'Лоран шоколад шоколад L': 1, 'Лоран шоколад шоколад M': 2}, 'sales': 6, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('900.00')}, 'names': {'Марія Пізня': None, 'Ірина Винна': 'Ірина Винна'}}

- held: the old code reads the first days' paper sale as an outage's, «продано під час збою»: {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-11-30T13:30:00Z'}

- held: from a page of the new version, the old code refuses, and nothing is recorded: a first days' paper sale 422; a payment typed from paper 422; a stocktake 404

- held: an ordinary sale on the old code (201)

**Fixed forward: the block whole** — held (exit 0, 10.5 s)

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
 Container birka-edge-check-ops-run-93173042e548 Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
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

- DID NOT HOLD: main runs again; nothing to migrate

> **Finding:** main runs again; nothing to migrate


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

- DID NOT HOLD: nothing changed; the new code runs

> **Finding:** nothing changed; the new code runs


# Part 7. Going back, 3: everything, from the backup the update took first

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-update-1203/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-update-1203/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
6 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds the night taken before the update: birka-20261203T165743Z

- held: restoring for real's steps 1-2: opened with the owner's key; its SHA-256 equals `archive_sha256`

**Restoring's step 7, while the database being left can be read** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-03 16:57:43+00'
ORDER BY created_at;
SQL
```

```
99c53d46-df66-4ddd-88e6-ecfa1cb5e27b|2026-12-03 16:58:24.62601+00
```

- held: before it goes, the query lists Марія's debt: `99c53d46-df66-4ddd-88e6-ecfa1cb5e27b|2026-12-03 16:58:24.62601+00`

**Going back, 3, on the same server (server runbook), the block** — held (exit 0, 15.9 s)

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
 Container birka-edge-check-ops-run-0ff22b3844ae Created 
birka_app: created
72 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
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

- DID NOT HOLD: the schema is `0038_customer_erasure`, the API runs `50dbac4d`

> **Finding:** the schema is `0038_customer_erasure`, the API runs `50dbac4d`


- held: the state before the update is back exactly: {'on_hand': {'Лоран бежевий бежевий M': 1, 'Лоран шоколад шоколад L': 4, 'Лоран шоколад шоколад M': 2}, 'sales': 4, 'owed': {'Марія Пізня': Decimal('0.00'), 'Ірина Винна': Decimal('1000.00')}, 'names': {'Марія Пізня': 'Марія Пізня', 'Ірина Винна': 'Ірина Винна'}}

**Restoring's step 7 where going back puts it: after the restore** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-03 16:57:43+00'
ORDER BY created_at;
SQL
```

```

```

- held: there, the query finds nothing: the audit log is the night's (``); the database being left was removed with its volume

**Step 7, on the restored database: the names of those asked since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id, customer_name FROM customer_credit WHERE id IN ('99c53d46-df66-4ddd-88e6-ecfa1cb5e27b');
SQL
```

```
99c53d46-df66-4ddd-88e6-ecfa1cb5e27b|Марія Пізня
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
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_config Removing 
 Network birka-edge-check_default Removing 
 Network birka-edge-check_edge Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

**The kept images built at main again** — ran (exit 0, 6.7 s)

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

- the API runs `2a03bbe6`, its code's newest migration `0041_first_days_mark`
- the API runs `50dbac4d`
- migrated again; the API runs main
- the new code still runs
- the old code runs (`50dbac4d`) on the schema left at `0041_first_days_mark`
- main runs again; nothing to migrate
- nothing changed; the new code runs
- the schema is `0038_customer_erasure`, the API runs `50dbac4d`
