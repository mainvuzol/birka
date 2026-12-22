# Rehearsal: images moved under a shop's data — update

Started 2026-12-22 22:08:56 EET. Test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

- held: before the install: `postgres:17-alpine@sha256:b0f9560a2de083e2cc73…` is not on this machine

- held: before the install: `caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6…` is not on this machine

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

**Install steps 3, 4 and 8's directory** — held (exit 0, 30.5 s)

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
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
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

**Install steps 6 and 7** — held (exit 0, 1.7 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER
```

```
 Container birka-edge-check-api-run-2394b38035e4 Created 
seed complete for organization 22c81a08-60d5-4735-ae12-efcb1b9bcc8a
 Container birka-edge-check-api-run-238e82b7bbe7 Creating 
 Container birka-edge-check-api-run-238e82b7bbe7 Created 
2026-12-22 20:09:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=9b0c7d1e-683a-415f-8d4b-648054c626ac role=SELLER
granted: 700000402 is SELLER in MAIN
```

- held: a sale before anything moves (201)

**The image db runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q db)
```

```
postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24
```

- held: db runs `ae19a2e`'s image: `postgres:17-alpine@sha256:b0f9560a2de083e2cc73…`

**The image caddy runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q caddy)
```

```
caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028
```

- held: caddy runs `ae19a2e`'s image: `caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6…`

**The versions, said from inside** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db postgres --version
docker compose exec -T caddy caddy version
docker compose exec -T api python --version
docker compose exec -T api printenv BIRKA_RELEASE
```

```
postgres (PostgreSQL) 17.11
v2.11.6 h1:sWxeamdlCZvcH4qeDz8bB0mdxgfYTeqV7HxOjXyIRas=
Python 3.12.14
ae19a2e
```

- held: PostgreSQL 17.11, Caddy v2.11.6, Python 3.12.14, release `ae19a2e`

**The sorting rules the indexes were built by, and the image's** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT datcollversion, pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database();
SQL
```

```
153.136.48|153.136.48
```

State: {'on_hand': {'Лоран бежевий бежевий M': 9, 'Лоран ґранатовий ґранатовий M': 9, 'Лоран єдвабний єдвабний M': 9, 'Лоран індиго індиго M': 9, 'Лоран їжаковий їжаковий M': 9, 'Лоран шоколад шоколад M': 7}, 'sales': 2, 'owed': Decimal('1000.00'), 'customer': 'Ірина Винна', 'found': ['Лоран бежевий бежевий', 'Лоран ґранатовий ґранатовий', 'Лоран єдвабний єдвабний', 'Лоран індиго індиго', 'Лоран їжаковий їжаковий', 'Лоран шоколад шоколад']}. Caddy's certificate: `f2c2fabf2837335b…`.

- held: before the update, as on a server: `postgres:17-alpine@sha256:84962f84a57fd2e6333d…` is not on this machine

- held: before the update, as on a server: `caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2…` is not on this machine

# The update, `ae19a2e` to `5a07375`: both images move, the schema does not

**A new version (server runbook), the block whole** — held (exit 0, 34.2 s)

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
 d01380b75b6b Downloading 14.68MB
 e205c09bcfe5 Extracting 1B
 d01380b75b6b Downloading 14.68MB
 e205c09bcfe5 Extracting 1B
 f16e2332dea4 Download complete 0B
 d01380b75b6b Downloading 15.73MB
 44b8117ba151 Download complete 0B
 e205c09bcfe5 Extracting 1B
 d01380b75b6b Downloading 15.73MB
 cb624abf7506 Pull complete 0B
 31172207f848 Pull complete 0B
 67e06e15bee5 Pull complete 0B
 e205c09bcfe5 Pull complete 0B
 405e9d0db357 Pull complete 0B
 Image postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325 Pulled 
 d01380b75b6b Download complete 0B
 d01380b75b6b Extracting 1B
 d01380b75b6b Pull complete 0B
 Image caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 Pulled 
 Container birka-edge-check-db-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-db-1 Recreated 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-caddy-1 Recreate 
 Container birka-edge-check-caddy-1 Recreated 
 Container birka-edge-check-db-1 Starting 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Started 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58443 
{"status":"ready"}
```

A phone asking every quarter of a second was refused or unanswered for 8.3 s (33 of 132 times).

- held: the block fetched both new images, at its `up -d`

The lines that fetched: Image birka-edge-check-api Building; Image birka-edge-check-backup-watch Building; Image birka-edge-check-ops Building; Image birka-edge-check-web Building; Image caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 Pulled; Image caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 Pulling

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

**The versions, said from inside** — held (exit 0, 0.3 s)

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

**How the database started** — held (exit 0, 0.1 s)

```sh
docker compose logs --no-log-prefix db | grep -E 'shut down|recover|FATAL|PANIC|collation|starting PostgreSQL' | tail -5
```

```
2026-12-22 20:09:58.377 UTC [1] LOG:  starting PostgreSQL 17.12 on aarch64-unknown-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
2026-12-22 20:09:58.379 UTC [30] LOG:  database system was shut down at 2026-12-22 20:09:57 UTC
```

- held: it started on files closed properly: no recovery, no word of the sorting rules

**The schema** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

- held: the schema is `0041`

- held: stock, sales, the debt and the catalogue's order are as they were

**The sorting rules the indexes were built by, and the image's** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT datcollversion, pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database();
SQL
```

```
153.136.48|153.136.48
```

- held: the sorting rules did not move: ('153.136.48', '153.136.48') before, ('153.136.48', '153.136.48') now

**Every index against its table (`pg_amcheck`)** — held (exit 0, 0.3 s)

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

- held: Caddy serves the certificate it had: its volume was read, none asked for again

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

**17.12's notes: the GIN index built again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'time psql -U "$POSTGRES_USER" "$POSTGRES_DB" -c "REINDEX INDEX CONCURRENTLY ix_product_variant_attributes_gin"'
```

```
REINDEX
real	0m 0.00s
user	0m 0.00s
sys	0m 0.00s
```

- held: a sale on the new version (201)

**A night on the new version, its drill and its state** — held (exit 0, 3.7 s)

```sh
docker compose --profile ops run --rm ops
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-ops-run-08272b7425f5 Creating 
 Container birka-edge-check-ops-run-08272b7425f5 Created 
{"started_at": "2026-12-22T20:10:09.862938+00:00", "ok": true, "problems": [], "archive": "birka-20261222T201009Z.dump.age", "bytes": 372984, "rows": 175, "drill": {"ok": true, "restore_seconds": 0.192, "failed": [], "dropped_leftovers": []}, "earlier_checked": 1, "pruned": [], "finished_at": "2026-12-22T20:10:10.297006+00:00"}
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-run-bbf29604d328 Creating 
 Container birka-edge-check-backup-watch-run-bbf29604d328 Created 
{"state": "OK", "checked_at": "2026-12-22T20:10:11.936581+00:00", "latest": {"finished_at": "2026-12-22T20:10:10.297006+00:00", "ok": true, "archive": "birka-20261222T201009Z.dump.age", "problems": []}}
```

- held: the night on the new version is good, its drill held

The app was away for 8.3 s.

# Going back, 1: the code alone, after the prune took the old images

- held: as the update's `docker image prune` leaves it: `postgres:17-alpine@sha256:b0f9560a2de083e2cc73…` is not on this machine

- held: as the update's `docker image prune` leaves it: `caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6…` is not on this machine

**Going back, 1 (server runbook)** — held (exit 0, 29.3 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka checkout ae19a2e
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 2561c1a92c32 Downloading 105.9MB
 2561c1a92c32 Downloading 107MB
 2561c1a92c32 Downloading 109.1MB
 2561c1a92c32 Download complete 0B
 2561c1a92c32 Extracting 1B
 2561c1a92c32 Extracting 1B
 2561c1a92c32 Extracting 1B
 2561c1a92c32 Extracting 1B
 2561c1a92c32 Extracting 1B
 2561c1a92c32 Extracting 1B
 2561c1a92c32 Extracting 1B
 2561c1a92c32 Extracting 1B
 b266f5de3807 Pull complete 0B
 2561c1a92c32 Pull complete 0B
 ba4c01c41a64 Pull complete 0B
 363a00f0fb05 Pull complete 0B
 17bc19c5b6b3 Pull complete 0B
 571d921d3454 Pull complete 0B
 Image postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24 Pulled 
 Container birka-edge-check-db-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-db-1 Recreated 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-caddy-1 Recreate 
 Container birka-edge-check-caddy-1 Recreated 
 Container birka-edge-check-db-1 Starting 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Started 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58443 
{"status":"ready"}
```

A phone asking every quarter of a second was refused or unanswered for 8.5 s (34 of 113 times).

**The image db runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q db)
```

```
postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24
```

- held: db runs `ae19a2e`'s image: `postgres:17-alpine@sha256:b0f9560a2de083e2cc73…`

**The image caddy runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q caddy)
```

```
caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028
```

- held: caddy runs `ae19a2e`'s image: `caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6…`

**The versions, said from inside** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db postgres --version
docker compose exec -T caddy caddy version
docker compose exec -T api python --version
docker compose exec -T api printenv BIRKA_RELEASE
```

```
postgres (PostgreSQL) 17.11
v2.11.6 h1:sWxeamdlCZvcH4qeDz8bB0mdxgfYTeqV7HxOjXyIRas=
Python 3.12.14
ae19a2e
```

- held: PostgreSQL 17.11, Caddy v2.11.6, Python 3.12.14, release `ae19a2e`

**How the database started** — held (exit 0, 0.1 s)

```sh
docker compose logs --no-log-prefix db | grep -E 'shut down|recover|FATAL|PANIC|collation|starting PostgreSQL' | tail -5
```

```
2026-12-22 20:10:34.013 UTC [1] LOG:  starting PostgreSQL 17.11 on aarch64-unknown-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
2026-12-22 20:10:34.016 UTC [30] LOG:  database system was shut down at 2026-12-22 20:10:32 UTC
```

- held: it started on files closed properly: no recovery, no word of the sorting rules

- held: PostgreSQL 17.11 reads what 17.12 wrote: nothing recorded since is lost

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

- held: the certificate is still the same

- held: a sale on the old version again (201)

The app was away for 8.5 s.

# Fixed forward

**A new version again, the block whole** — held (exit 0, 15.5 s)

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
#16 exporting manifest list sha256:56709fc767f959121621b904ea4e7ad5ac2dca7955da7df4c6518f2f1f0041c1 done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 unpacking to docker.io/library/birka-edge-check-ops:latest
#16 unpacking to docker.io/library/birka-edge-check-ops:latest 0.3s done
#16 DONE 0.4s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Container birka-edge-check-ops-run-dad427d114cf Creating 
 Container birka-edge-check-ops-run-dad427d114cf Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-edge-check-ops-run-07d714444eee Creating 
 Container birka-edge-check-ops-run-07d714444eee Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-db-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-db-1 Recreated 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-caddy-1 Recreate 
 Container birka-edge-check-caddy-1 Recreated 
 Container birka-edge-check-db-1 Starting 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Started 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58443 
{"status":"ready"}
```

A phone asking every quarter of a second was refused or unanswered for 8.0 s (32 of 60 times).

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

**The versions, said from inside** — held (exit 0, 0.3 s)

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

**How the database started** — held (exit 0, 0.1 s)

```sh
docker compose logs --no-log-prefix db | grep -E 'shut down|recover|FATAL|PANIC|collation|starting PostgreSQL' | tail -5
```

```
2026-12-22 20:10:51.152 UTC [1] LOG:  starting PostgreSQL 17.12 on aarch64-unknown-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit
2026-12-22 20:10:51.154 UTC [30] LOG:  database system was shut down at 2026-12-22 20:10:49 UTC
```

- held: it started on files closed properly: no recovery, no word of the sorting rules

- held: and nothing is lost on the way forward

**Every index against its table (`pg_amcheck`)** — held (exit 0, 0.3 s)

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

**A night after going back and forward, its drill and its state** — held (exit 0, 3.8 s)

```sh
docker compose --profile ops run --rm ops
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-ops-run-bce3e9fa339d Creating 
 Container birka-edge-check-ops-run-bce3e9fa339d Created 
{"started_at": "2026-12-22T20:11:01.762132+00:00", "ok": true, "problems": [], "archive": "birka-20261222T201101Z.dump.age", "bytes": 373528, "rows": 181, "drill": {"ok": true, "restore_seconds": 0.197, "failed": [], "dropped_leftovers": []}, "earlier_checked": 3, "pruned": [], "finished_at": "2026-12-22T20:11:02.241349+00:00"}
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-run-ed0801931102 Creating 
 Container birka-edge-check-backup-watch-run-ed0801931102 Created 
{"state": "OK", "checked_at": "2026-12-22T20:11:03.884669+00:00", "latest": {"finished_at": "2026-12-22T20:11:02.241349+00:00", "ok": true, "archive": "birka-20261222T201101Z.dump.age", "problems": []}}
```

- held: the night after going back and forward is good, its drill held

**Removed** — ran (exit 0, 1.4 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Network birka-edge-check_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_outside Removed
```

## Findings

None.
