# A harder update, by the Ukrainian page — rules

Started 2026-12-23 00:43:47 EET. Releases: {'base': 'd085b0d', 'old': 'ea8524e'}. Test secrets, the tests' fake bot token; no way out but Caddy's loopback.

# The shop, installed and used on `ea8524e`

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

**Install steps 3, 4 and 8's directory** — held (exit 0, 18.3 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready; echo
```

```
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-backup-watch-1 Started 
 Container birka-harder-updates-web-1 Exited 
 Container birka-harder-updates-caddy-1 Starting 
 Container birka-harder-updates-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58444 
{"status":"ready"}
```

**Install steps 6 and 7** — held (exit 0, 2.1 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER
```

```
 Container birka-harder-updates-api-run-8345bbad34df Created 
seed complete for organization 5cdba5e5-c735-44b4-bb8e-2a8525b46029
 Container birka-harder-updates-api-run-ba315164728d Creating 
 Container birka-harder-updates-api-run-ba315164728d Created 
2026-12-22 22:44:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=aa9bb331-bcb4-4607-b912-2b8844c14266 role=SELLER
granted: 700000402 is SELLER in MAIN
```

- held: a sale before anything moves (201)

- held: a model «Лоран 1» made on the old release

- held: a model «Лоран 9» made on the old release

- held: a model «Лоран ↂ» made on the old release

- held: a model «Лоран ↀ» made on the old release

- held: a model «Лоран ₨» made on the old release

**Every index against its table (`pg_amcheck`)** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_amcheck --username="$POSTGRES_USER" --install-missing --heapallindexed --parent-check "$POSTGRES_DB"' 2>&1 || true
```

```

```

**The checking tool taken out again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
DROP EXTENSION IF EXISTS amcheck;
SQL
```

```
DROP EXTENSION
```

- held: every index holds on the old release

# The image moves, its sorting rules with it: `ea8524e` → `d085b0d`

**Блок «Нова версія»** — held (exit 0, 16.5 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # копія, перш ніж щось змінити
git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka checkout d085b0d   # не вдалося — зупиніться
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # образи релізу; не вдалося — зупиніться
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # не вдалося — зупиніться
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # права, і на нові таблиці
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready   # поки API стартує — 502
```

```
 Container birka-harder-updates-backup-watch-1 Recreated 
 Container birka-harder-updates-api-1 Recreated 
 Container birka-harder-updates-db-1 Starting 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-db-1 Started 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-web-1 Exited 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-backup-watch-1 Started 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
d085b0d
```

- held: updated; stock, sales and the debt as they were

**The sorting rules the indexes were built by, and the image's** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT datcollversion, pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database();
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
153.121.44|153.136.48
```

- held: a real move: built by `153.121.44`, the image has `153.136.48`

**Запитання зі сторінки** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -Atc "SELECT datcollversion = pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database()"'   # t
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
f
```

- held: the page's question answers `f`

**Ready?** — ran (exit 0, 0.0 s)

```sh
curl -ks https://localhost:58444/api/v1/ready; echo
```

```
{"status":"ready"}
```

**Ready?** — ran (exit 0, 0.0 s)

```sh
curl -ks https://localhost:58444/api/v1/ready; echo
```

```
{"status":"ready"}
```

- held: and the app says it is ready: nobody is told

**Every index against its table (`pg_amcheck`)** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_amcheck --username="$POSTGRES_USER" --install-missing --heapallindexed --parent-check "$POSTGRES_DB"' 2>&1 || true
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
btree index "birka.public.uq_canonical_concept_org_normalized":
    ERROR:  item order invariant violated for index "uq_canonical_concept_org_normalized"
    DETAIL:  Lower index tid=(1,1) (points to heap tid=(0,11)) higher index tid=(1,2) (points to heap tid=(0,10)) page lsn=0/1D43368.
```

**The checking tool taken out again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
DROP EXTENSION IF EXISTS amcheck;
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
DROP EXTENSION
```

- held: indexes that no longer agree with their table: uq_canonical_concept_org_normalized

**«лоран ₨», by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ₨';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
0
```

**«лоран ₨», by reading the table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ₨';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
SET
1
```

**«лоран ↀ», by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ↀ';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
0
```

**«лоран ↀ», by reading the table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ↀ';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
SET
1
```

**«лоран ↂ», by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ↂ';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
1
```

**«лоран ↂ», by reading the table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ↂ';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
SET
1
```

**«лоран 1», by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран 1';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
0
```

**«лоран 1», by reading the table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран 1';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
SET
1
```

**«лоран 9», by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран 9';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
0
```

**«лоран 9», by reading the table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран 9';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
SET
1
```

**«лоран шоколад», by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран шоколад';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
1
```

**«лоран шоколад», by reading the table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран шоколад';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
SET
1
```

**«лоран ґранатовий», by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ґранатовий';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
1
```

**«лоран ґранатовий», by reading the table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ґранатовий';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
SET
1
```

Found by the index and in the table: {'лоран ₨': ['0', '1'], 'лоран ↀ': ['0', '1'], 'лоран ↂ': ['1', '1'], 'лоран 1': ['0', '1'], 'лоран 9': ['0', '1'], 'лоран шоколад': ['1', '1'], 'лоран ґранатовий': ['1', '1']}

- held: the index misses a name the table holds

- held: Ukrainian names are found

# A double let in while the index was wrong

**The same name again, as a screen that asked the index would write it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
INSERT INTO canonical_concept SELECT (jsonb_populate_record(c, jsonb_build_object('id', gen_random_uuid()))).* FROM canonical_concept c WHERE normalized_name = 'лоран ₨';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
INSERT 0 1
```

**In the table** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ₨';
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
SET
SET
SET
2
```

- held: «лоран ₨» is there twice: the unique index did not refuse it

**The page's remedy, up to its last line** — ran (exit 1, 1.0 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
docker compose stop api backup-watch
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -v ON_ERROR_STOP=1 -c "REINDEX DATABASE" -c "ALTER DATABASE \"$POSTGRES_DB\" REFRESH COLLATION VERSION"'
```

```
Container birka-harder-updates-backup-watch-1 Stopping 
 Container birka-harder-updates-api-1 Stopping 
 Container birka-harder-updates-backup-watch-1 Stopped 
 Container birka-harder-updates-api-1 Stopped 
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
ERROR:  could not create unique index "uq_canonical_concept_org_normalized"
DETAIL:  Key (organization_id, normalized_name)=(5cdba5e5-c735-44b4-bb8e-2a8525b46029, лоран ₨) is duplicated.
```

- held: `REINDEX` refuses, as the page says

It names the pair itself: `DETAIL:  Key (organization_id, normalized_name)=(5cdba5e5-c735-44b4-bb8e-2a8525b46029, лоран ₨) is duplicated.`

- held: its own words name the double

**The sorting rules the indexes were built by, and the image's** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT datcollversion, pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database();
SQL
```

```
WARNING:  database "birka" has a collation version mismatch
DETAIL:  The database was created using collation version 153.121.44, but the operating system provides version 153.136.48.
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
153.121.44|153.136.48
```

- held: the version is left as it was, so the question still answers `f`

# Back to the release before, as the page says: `d085b0d` → `ea8524e`

**Блок «Лише код»** — held (exit 0, 10.8 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka checkout ea8524e
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready
```

```
 Container birka-harder-updates-api-1 Recreated 
 Container birka-harder-updates-backup-watch-1 Recreated 
 Container birka-harder-updates-db-1 Starting 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-db-1 Started 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-web-1 Exited 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-backup-watch-1 Started 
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
153.121.44|153.121.44
```

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
ea8524e
```

- held: the old image, the rules its indexes were built by

**Запитання зі сторінки, на попередній версії** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -Atc "SELECT datcollversion = pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database()"'   # t
```

```
t
```

- held: the question answers `t` here

**Every index against its table (`pg_amcheck`)** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_amcheck --username="$POSTGRES_USER" --install-missing --heapallindexed --parent-check "$POSTGRES_DB"' 2>&1 || true
```

```
btree index "birka.public.uq_canonical_concept_org_normalized":
    ERROR:  item order invariant violated for index "uq_canonical_concept_org_normalized"
    DETAIL:  Lower index tid=(1,11) (points to heap tid=(0,1)) higher index tid=(1,12) (points to heap tid=(0,12)) page lsn=0/25510F0.
```

**The checking tool taken out again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
DROP EXTENSION IF EXISTS amcheck;
SQL
```

```
DROP EXTENSION
```

Yet what was written by the new rules stands where they put it: ['uq_canonical_concept_org_normalized']

- held: stock, sales and the debt are as they were

- held: a sale on the release before (201)

# The two found and told apart, then forward again

**The two, read past the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; SELECT id, name, created_at FROM canonical_concept WHERE normalized_name = 'лоран ₨' ORDER BY created_at;
SQL
```

```
SET
SET
SET
aeb1664a-cfeb-4992-91e9-61832712bccb|Лоран ₨|2026-12-22 22:44:10.433245+00
4af195aa-3cf7-415a-9a16-46b987e6f3c8|Лоран ₨|2026-12-22 22:44:10.433245+00
```

**The one nothing points at, taken away** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off; DELETE FROM canonical_concept WHERE normalized_name = 'лоран ₨' AND NOT EXISTS (SELECT 1 FROM product_family f WHERE f.canonical_concept_id = canonical_concept.id);
SQL
```

```
SET
SET
SET
DELETE 1
```

**Індекси заново, ще на попередній версії** — held (exit 0, 1.5 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
docker compose stop api backup-watch
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -v ON_ERROR_STOP=1 -c "REINDEX DATABASE" -c "ALTER DATABASE \"$POSTGRES_DB\" REFRESH COLLATION VERSION"'
docker compose up -d
```

```
 Container birka-harder-updates-api-1 Stopped 
REINDEX
ALTER DATABASE
NOTICE:  version has not changed
 Container birka-harder-updates-caddy-1 Running 
 Container birka-harder-updates-db-1 Running 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-backup-watch-1 Started 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-web-1 Exited
```

**Every index against its table (`pg_amcheck`)** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_amcheck --username="$POSTGRES_USER" --install-missing --heapallindexed --parent-check "$POSTGRES_DB"' 2>&1 || true
```

```

```

**The checking tool taken out again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
DROP EXTENSION IF EXISTS amcheck;
SQL
```

```
DROP EXTENSION
```

**«лоран ₨» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ₨';
SQL
```

```
SET
SET
1
```

**«лоран ↀ» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ↀ';
SQL
```

```
SET
SET
1
```

**«лоран ↂ» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ↂ';
SQL
```

```
SET
SET
1
```

**«лоран 1» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран 1';
SQL
```

```
SET
SET
1
```

**«лоран 9» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран 9';
SQL
```

```
SET
SET
1
```

**«лоран шоколад» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран шоколад';
SQL
```

```
SET
SET
1
```

**«лоран ґранатовий» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ґранатовий';
SQL
```

```
SET
SET
1
```

- held: with the double gone the same block is let through on the release before: every index holds, every name is found

**Блок «Нова версія» знову** — held (exit 0, 18.2 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # копія, перш ніж щось змінити
git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka checkout d085b0d   # не вдалося — зупиніться
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # образи релізу; не вдалося — зупиніться
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # не вдалося — зупиніться
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # права, і на нові таблиці
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready   # поки API стартує — 502
```

```
 Container birka-harder-updates-api-1 Recreated 
 Container birka-harder-updates-db-1 Starting 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-db-1 Started 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-web-1 Exited 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-backup-watch-1 Started 
curl: (56) The requested URL returned error: 502
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**Індекси заново** — held (exit 0, 1.6 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
docker compose stop api backup-watch
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -v ON_ERROR_STOP=1 -c "REINDEX DATABASE" -c "ALTER DATABASE \"$POSTGRES_DB\" REFRESH COLLATION VERSION"'
docker compose up -d
```

```
HINT:  Rebuild all objects in this database that use the default collation and run ALTER DATABASE birka REFRESH COLLATION VERSION, or build PostgreSQL with the right library version.
REINDEX
NOTICE:  changing version from 153.121.44 to 153.136.48
ALTER DATABASE
 Container birka-harder-updates-caddy-1 Running 
 Container birka-harder-updates-db-1 Running 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-backup-watch-1 Started 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-web-1 Exited
```

**Запитання зі сторінки** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -Atc "SELECT datcollversion = pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database()"'   # t
```

```
t
```

- held: the question answers `t`

**Every index against its table (`pg_amcheck`)** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_amcheck --username="$POSTGRES_USER" --install-missing --heapallindexed --parent-check "$POSTGRES_DB"' 2>&1 || true
```

```

```

**The checking tool taken out again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
DROP EXTENSION IF EXISTS amcheck;
SQL
```

```
DROP EXTENSION
```

- held: every index holds

**«лоран ₨» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ₨';
SQL
```

```
SET
SET
1
```

**«лоран ↀ» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ↀ';
SQL
```

```
SET
SET
1
```

**«лоран ↂ» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ↂ';
SQL
```

```
SET
SET
1
```

**«лоран 1» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран 1';
SQL
```

```
SET
SET
1
```

**«лоран 9» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран 9';
SQL
```

```
SET
SET
1
```

**«лоран шоколад» by the index** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран шоколад';
SQL
```

```
SET
SET
1
```

**«лоран ґранатовий» by the index** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET enable_seqscan = off; SET enable_bitmapscan = off; SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) AND normalized_name = 'лоран ґранатовий';
SQL
```

```
SET
SET
1
```

- held: every name is found by its index

- held: nothing lost

- held: a sale after it (201)

**Removed** — ran (exit 0, 1.5 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Network birka-harder-updates_data Removed 
 Network birka-harder-updates_edge Removed 
 Network birka-harder-updates_outside Removed
```

## Findings

None.
