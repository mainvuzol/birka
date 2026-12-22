# Rehearsal: images moved under a shop's data — trouble

Started 2026-12-22 22:11:06 EET. Test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

# The shop, installed and used on `ae19a2e`

**Install step 2** — held (exit 0, 0.0 s)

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

**Install steps 3, 4 and 8's directory** — held (exit 0, 12.9 s)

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

**Install steps 6 and 7** — held (exit 0, 1.7 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER
```

```
 Container birka-edge-check-api-run-94805d5dd510 Created 
seed complete for organization 50b3883d-f3ec-41bd-aed6-b438725d3b94
 Container birka-edge-check-api-run-52163fbea68a Creating 
 Container birka-edge-check-api-run-52163fbea68a Created 
2026-12-22 20:11:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=779b2291-ef9c-4327-98c8-b64ab3d8d078 role=SELLER
granted: 700000402 is SELLER in MAIN
```

- held: a sale before anything moves (201)

**What runs before the update** — held (exit 0, 0.3 s)

```sh
for s in db api caddy backup-watch; do echo $s $(docker compose ps -q $s); done
```

```
db be1ee063a8828474125a39d100b2cce6e548383f0d5ba4f3c571ebf4188c85e7
api 8bcd65f522e990de8790cef168453680a5d659c3775ac649aceff4a6a997617a
caddy b906f5dc8f38769016e65d766487ae06df878b6f60795b398f3effcb223c95a5
backup-watch 727e91e2611c664bb2ab4ec137c251dbaaf0ff2cab29967f7a8bd6a390bab5bc
```

# An image that cannot be fetched

**The update's first line: a backup now** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
```

```
 Container birka-edge-check-ops-run-cb1fb489f15d Creating 
 Container birka-edge-check-ops-run-cb1fb489f15d Created 
{"started_at": "2026-12-22T20:11:24.364474+00:00", "ok": true, "problems": [], "archive": "birka-20261222T201124Z.dump.age", "bytes": 372445, "rows": 170, "drill": {"ok": true, "restore_seconds": 0.193, "failed": [], "dropped_leftovers": []}, "earlier_checked": 0, "pruned": [], "finished_at": "2026-12-22T20:11:24.865839+00:00"}
```

**The rest of the block, the registry not answering** — ran (exit 1, 4.1 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka checkout 5a07375
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Image birka-edge-check-ops Built 
 Container birka-edge-check-ops-run-7941d09285ac Creating 
 Container birka-edge-check-ops-run-7941d09285ac Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-edge-check-ops-run-748950437a43 Creating 
 Container birka-edge-check-ops-run-748950437a43 Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Image 127.0.0.1:9/postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325 Pulling 
 Image 127.0.0.1:9/postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325 Error failed to resolve reference "127.0.0.1:9/postgres@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": failed to do request: Head "https://127.0.0.1:9/v2/postgres/manifests/sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": dial tcp 127.0.0.1:9: connect: connection refused
Error response from daemon: failed to resolve reference "127.0.0.1:9/postgres@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": failed to do request: Head "https://127.0.0.1:9/v2/postgres/manifests/sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": dial tcp 127.0.0.1:9: connect: connection refused
```

- held: the block stops at `up -d` (exit 1)

**What runs after it** — held (exit 0, 0.3 s)

```sh
for s in db api caddy backup-watch; do echo $s $(docker compose ps -q $s); done
```

```
db be1ee063a8828474125a39d100b2cce6e548383f0d5ba4f3c571ebf4188c85e7
api 8bcd65f522e990de8790cef168453680a5d659c3775ac649aceff4a6a997617a
caddy b906f5dc8f38769016e65d766487ae06df878b6f60795b398f3effcb223c95a5
backup-watch 727e91e2611c664bb2ab4ec137c251dbaaf0ff2cab29967f7a8bd6a390bab5bc
```

- held: not one container was touched: the old version runs on

- held: the shops noticed nothing: away for 0.0 s

- held: stock, sales and the debt are as they were

- held: a sale meanwhile, on the old version (201)

**The same images asked for alone, the registry back** — held (exit 0, 1.5 s)

```sh
docker compose pull db caddy
```

```
Image postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325 Pulling 
 Image caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 Pulling 
 Image caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 Pulled 
 Image postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325 Pulled
```

- held: `docker compose pull db caddy` fetches exactly the release's two

**The block again, the registry back** — held (exit 0, 13.8 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now
git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka checkout 5a07375
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
#16 exporting layers done
#16 exporting manifest sha256:27f5a1e574f9d39b9acde58913dbecd8021114c06c056d1f7ef2dc4f3b4fd2d0 done
#16 exporting config sha256:33305733204513105dda2d6ac985b3dce440fd447eee77db52f3a90edf651f63 done
#16 exporting attestation manifest sha256:1916d3757bb05b6ff73f4baa0b49dbaf63d0173366e8e469a701f1fb5ed84945 done
#16 exporting manifest list sha256:9d8e29d8207416919dc764023feab55ed54b789f31f9e9cc13c917d0d6c85a0c done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 unpacking to docker.io/library/birka-edge-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Container birka-edge-check-ops-run-b77b4a0d5662 Creating 
 Container birka-edge-check-ops-run-b77b4a0d5662 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-edge-check-ops-run-7e843201393b Creating 
 Container birka-edge-check-ops-run-7e843201393b Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-caddy-1 Recreate 
 Container birka-edge-check-caddy-1 Recreated 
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
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

A phone asking every quarter of a second was refused or unanswered for 12.6 s (12 of 53 times).

**The image db runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q db)
```

```
postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325
```

- held: db runs `5a07375`'s image: `postgres:17-alpine@sha256:84962f84a57fd2e6333d…`

**The image caddy runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q caddy)
```

```
caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0
```

- held: caddy runs `5a07375`'s image: `caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2…`

**The versions, said from inside** — held (exit 0, 0.4 s)

```sh
docker compose exec -T db postgres --version
docker compose exec -T caddy caddy version
docker compose exec -T api python --version
docker compose exec -T api printenv BIRKA_RELEASE
```

```
postgres (PostgreSQL) 17.12
v2.11.9 h1:bhZtcRKQOq0fuLvEgCdPYvUxXyGn9kzjG4lh2332DTE=
Python 3.12.16
5a07375
```

- held: PostgreSQL 17.12, Caddy v2.11.9, Python 3.12.16, release `5a07375`

- held: updated, nothing lost

# The database's sorting rules changed under it

**As another build of ICU would leave it (the catalogue's row, for the rehearsal only)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
UPDATE pg_database SET datcollversion = '153.120' WHERE datname = current_database();
SQL
```

```
UPDATE 1
```

**Started again on it** — held (exit 0, 2.9 s)

```sh
docker compose restart db api backup-watch
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The sorting rules the indexes were built by, and the image's** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT datcollversion, pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database();
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.120, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
153.120|153.136.48
```

- held: the query names it: built by `153.120`, the image has `153.136.48`

**What the database itself says** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -c "SELECT 1"' 2>&1
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.120, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
 ?column? 
----------
        1
(1 row)
```

- held: PostgreSQL warns on every connection: «collation version mismatch»

- held: and the app says it is ready (200): nobody is told

**The remedy: the indexes built again, then the version** — held (exit 0, 4.7 s)

```sh
docker compose stop api backup-watch
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -v ON_ERROR_STOP=1 -c "REINDEX DATABASE" -c "ALTER DATABASE \"$POSTGRES_DB\" REFRESH COLLATION VERSION"'
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The sorting rules the indexes were built by, and the image's** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT datcollversion, pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database();
SQL
```

```
153.136.48|153.136.48
```

- held: they agree again: `153.136.48`, `153.136.48`

**Every index against its table (`pg_amcheck`)** — held (exit 0, 0.4 s)

```sh
docker compose exec -T db sh -c 'pg_amcheck --username="$POSTGRES_USER" --install-missing --heapallindexed --parent-check "$POSTGRES_DB" && echo every index holds'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -qc "DROP EXTENSION amcheck"'
```

```
every index holds
```

- held: every btree index agrees with its table

**How it is asked** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; EXPLAIN (COSTS OFF) SELECT count(*) FROM product_variant WHERE attributes @> '{}';
SQL
```

```
SET
Aggregate
  ->  Bitmap Heap Scan on product_variant
        Recheck Cond: (attributes @> '{}'::jsonb)
        ->  Bitmap Index Scan on ix_product_variant_attributes_gin
              Index Cond: (attributes @> '{}'::jsonb)
```

- held: asked through the GIN index

**The product attributes, by the GIN index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = on; SELECT count(*) FROM product_variant WHERE attributes @> '{}';
SQL
```

```
SET
SET
6
```

**The product attributes, by reading the table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = on; SET enable_bitmapscan = off; SELECT count(*) FROM product_variant WHERE attributes @> '{}';
SQL
```

```
SET
SET
6
```

- held: the GIN index finds what the table holds, six products: ['6', '6']

- held: nothing else changed

- held: a sale after it (201)

**Removed** — ran (exit 0, 1.4 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Network birka-edge-check_outside Removed 
 Network birka-edge-check_data Removed 
 Network birka-edge-check_edge Removed
```

## Findings

None.
