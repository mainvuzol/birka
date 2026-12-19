# Rehearsal: an older night onto newer code, and a failed disk that leaves the database restarting

From `7d6835db` (main on 2026-10-16, schema `0040_warehouse_stocktake`) to main at `de9f78c` (`0041_first_days_mark`); started 2026-12-19 01:56:47 Kyiv. Compose project `birka-kept-check`, one server at a time, Caddy on 127.0.0.1:58280/58643; every network internal but Caddy's loopback; test secrets, the tests' fake bot token. Each server's shell has a home of its own. The copy line both runbooks print, its remote half run on the server: `umask 077 && cat > ~/birka.dump`.

# Part 1. The shop on `7d6835db`, schema `0040_warehouse_stocktake`; its night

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

**Install step 3, the images, at `7d6835db`** — held (exit 0, 8.9 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.3s done
#16 DONE 0.4s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `7d6835db`** — held (exit 0, 10.5 s)

```sh
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58643 
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
7d6835d
0040_warehouse_stocktake.py
0040_warehouse_stocktake
```

- DID NOT HOLD: the API runs `7d6835db` on schema `0040_warehouse_stocktake`

> **Finding:** the API runs `7d6835db` on schema `0040_warehouse_stocktake`


**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.5 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" --with-child-warehouse
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER --name "Оксана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000406 --store MAIN --role SELLER --name "Дарина"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 --store MAIN --role SELLER --name "Ніна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000431 --store MAIN --role SELLER --name "Віра"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 --store MAIN --role MANAGER --name "Лариса"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000435 --store MAIN --role MANAGER --name "Олена"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000436 --store MAIN --role MANAGER --name "Богдана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000433 --store SECOND --role SELLER --name "Тетяна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000437 --store SECOND --role SELLER --name "Зоряна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000434 --store MAIN --role SELLER --name "Марко"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000434 --store SECOND --role SELLER

```

```
2026-12-18 23:57:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=a7cf45c7-1c67-48bc-96d4-a233e5f11dae role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-f31107e6a006 Creating 
 Container birka-kept-check-api-run-f31107e6a006 Created 
2026-12-18 23:57:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=3991d2d9-9a12-4de4-b718-4ff99a73cdcb role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-07a757047224 Creating 
 Container birka-kept-check-api-run-07a757047224 Created 
2026-12-18 23:57:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=84d34a1f-584b-47de-8494-b01f12239684 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-63afe85833b4 Creating 
 Container birka-kept-check-api-run-63afe85833b4 Created 
2026-12-18 23:57:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=cdeffdaf-1db6-4700-9896-2ac6d7d7ad85 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-d20148e36598 Creating 
 Container birka-kept-check-api-run-d20148e36598 Created 
2026-12-18 23:57:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=dca63637-11d9-482a-9b61-df690f9f5dfa role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-a8fbd3ea0409 Creating 
 Container birka-kept-check-api-run-a8fbd3ea0409 Created 
2026-12-18 23:57:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=1b2928ba-bd80-4ed4-92d8-bdfd30e191a6 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-dc4af61955b8 Creating 
 Container birka-kept-check-api-run-dc4af61955b8 Created 
2026-12-18 23:57:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=db3ebd23-c2e7-4641-8607-44e32fe2c2e2 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-f5533575fe04 Creating 
 Container birka-kept-check-api-run-f5533575fe04 Created 
2026-12-18 23:57:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=f4087d2c-ff13-42e7-9e31-4d802121d9fe role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
f8848089-3df7-4224-b11e-95602d3f17db
```

**What the old release holds of the three tables `0041` changes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sale', count(*) FROM sale UNION ALL SELECT 'refund', count(*) FROM refund
UNION ALL SELECT 'credit_entry', count(*) FROM credit_entry;
SQL
```

```
sale|2
refund|1
credit_entry|2
```

- held: on `7d6835db`: Марта Давня owes 1200.00; sales, returns and debt entries {'sale': (2,), 'refund': (1,), 'credit_entry': (2,)}

**The night on `7d6835db` (cron's command, by hand)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-7bff7e69d9a4 Creating 
 Container birka-kept-check-ops-run-7bff7e69d9a4 Created 
{"started_at": "2026-12-18T23:57:19.950710+00:00", "ok": true, "problems": [], "archive": "birka-20261218T235719Z.dump.age", "bytes": 375129, "rows": 213, "drill": {"ok": true, "restore_seconds": 0.211, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-18T23:57:20.488801+00:00"}
{
  "started_at": "2026-12-18T23:57:19.950710+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261218T235719Z.dump.age",
  "bytes": 375129,
  "rows": 213,
  "drill": {
    "ok": true,
    "restore_seconds": 0.211,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-18T23:57:20.488801+00:00"
}
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-older-night-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-older-night-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- DID NOT HOLD: the owner's computer holds `birka-20261218T235719Z`: its manifest names `None`, its drill ok: True

> **Finding:** the owner's computer holds `birka-20261218T235719Z`: its manifest names `None`, its drill ok: True


# Part 2. The server lost; a new one at main, `de9f78c`, restored from the `0040_warehouse_stocktake` night by the backup runbook's steps 3-6

**The old server is lost, its volumes too** — held (exit 0, 1.1 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-caddy-1 Stopped 
 Container birka-kept-check-caddy-1 Removing 
 Container birka-kept-check-caddy-1 Removed 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-web-1 Stopping 
 Container birka-kept-check-web-1 Stopped 
 Container birka-kept-check-web-1 Removing 
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

Step 3: main's code, a release newer than the night; the `.env` from the password manager, written for `7d6835db`, in `infra/`. Keys main's example has that it lacks: ['BIRKA_EDGE_SUBNET'].

- held: restoring for real's steps 1-2: `birka-20261218T235719Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Step 3, the copy, from the owner's computer** — held (exit 0, 0.0 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-older-night-1219/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

**Step 3: build at main, and the database alone** — held (exit 0, 11.8 s)

```sh
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-older-night-1219/new-server/srv/birka rev-parse --short HEAD)
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
```

```
 Container birka-kept-check-db-1 Creating 
 Container birka-kept-check-db-1 Created 
 Container birka-kept-check-db-1 Starting 
 Container birka-kept-check-db-1 Started 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy
```

**Step 4: the restore of the `0040` night** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
```

```

```

**The schema the restore brought** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0040_warehouse_stocktake
```

- held: after step 4 the schema is the night's: `0040_warehouse_stocktake`

**Step 5: the schema brought up to the code, and the app's role** — held (exit 0, 1.4 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
Container birka-kept-check-ops-run-4ea580b2f252 Creating 
 Container birka-kept-check-ops-run-4ea580b2f252 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.migration] Running upgrade 0040_warehouse_stocktake -> 0041_first_days_mark, «З паперу»: the first days' paper, a mark of its own. Owner decisions, 2026-10-15 and 2026-10-16.
 Container birka-kept-check-ops-run-a825595607b9 Creating 
 Container birka-kept-check-ops-run-a825595607b9 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

- held: step 5 ran `0040_warehouse_stocktake -> 0041_first_days_mark`

**The migrated schema against main's models** — ran (exit 0, 0.9 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic check
```

```
Container birka-kept-check-ops-run-3f58f1e25b58 Creating 
 Container birka-kept-check-ops-run-3f58f1e25b58 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.schemas
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
No new upgrade operations detected.
```

- held: `alembic check`: no difference between the migrated schema and main's models

**Step 6: started (no people to make again)** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Volume birka-kept-check_caddy_config Creating 
 Network birka-kept-check_edge Creating 
 Volume birka-kept-check_caddy_config Created 
 Volume birka-kept-check_caddy_data Created 
 Volume birka-kept-check_web_dist Created 
 Network birka-kept-check_outside Created 
 Network birka-kept-check_edge Created 
 Container birka-kept-check-backup-watch-1 Creating 
 Container birka-kept-check-api-1 Creating 
 Network birka-kept-check_default Created 
 Container birka-kept-check-web-1 Creating 
 Container birka-kept-check-api-1 Created 
 Container birka-kept-check-backup-watch-1 Created 
 Container birka-kept-check-web-1 Created 
 Container birka-kept-check-caddy-1 Creating 
 Container birka-kept-check-caddy-1 Created 
 Container birka-kept-check-web-1 Starting 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58643 
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
de9f78c
0041_first_days_mark.py
0041_first_days_mark
```

- held: `de9f78c` runs on `0041_first_days_mark`

**The three tables: rows, and rows with `0041`'s mark** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sale', count(*), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'refund', count(*), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'credit_entry', count(*), count(*) FILTER (WHERE outage_first_days) FROM credit_entry;
SQL
```

```
sale|2|0
refund|1|0
credit_entry|2|0
```

- held: restored and migrated: Марта Давня owes 1200.00; rows and marked rows {'sale': (2, 0), 'refund': (1, 0), 'credit_entry': (2, 0)}

**After a payment and a sale on main** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sale', count(*) FROM sale UNION ALL SELECT 'refund', count(*) FROM refund
UNION ALL SELECT 'credit_entry', count(*) FROM credit_entry;
SQL
```

```
sale|3
refund|1
credit_entry|3
```

- held: main writes on the migrated tables: Марта Давня owes 1000.00; {'sale': (3,), 'refund': (1,), 'credit_entry': (3,)}

**Step 6: «on the server (`rm ~/birka.dump`)»** — held (exit 0, 0.0 s)

```sh
rm ~/birka.dump
```

```

```

## Step 9: backups on the new server

**Before a night runs here** — ran (exit 1, 1.9 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status; echo "exit $?"
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-7129e09f8daa Creating 
 Container birka-kept-check-backup-watch-run-7129e09f8daa Created 
{"state": "NOT_SET_UP", "checked_at": "2026-12-18T23:57:43.322585+00:00", "latest": null}
```

**The new server's first night** — held (exit 0, 2.3 s)

```sh
mkdir -p backups
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-36a7fc29dc18 Creating 
 Container birka-kept-check-ops-run-36a7fc29dc18 Created 
{"started_at": "2026-12-18T23:57:45.121878+00:00", "ok": true, "problems": [], "archive": "birka-20261218T235745Z.dump.age", "bytes": 378664, "rows": 220, "drill": {"ok": true, "restore_seconds": 0.187, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-18T23:57:45.629303+00:00"}
{
  "started_at": "2026-12-18T23:57:45.121878+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261218T235745Z.dump.age",
  "bytes": 378664,
  "rows": 220,
  "drill": {
    "ok": true,
    "restore_seconds": 0.187,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-18T23:57:45.629303+00:00"
}
```

**`--status`, as step 9 prints it** — ran (exit 0, 1.9 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-e5317f9040c3 Creating 
 Container birka-kept-check-backup-watch-run-e5317f9040c3 Created 
{"state": "OK", "checked_at": "2026-12-18T23:57:47.465166+00:00", "latest": {"finished_at": "2026-12-18T23:57:45.629303+00:00", "ok": true, "archive": "birka-20261218T235745Z.dump.age", "problems": []}}
```

**The owner's computer, pointed at the new server, collects** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-older-night-1219/new-server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-older-night-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- DID NOT HOLD: the first night on the migrated data, `birka-20261218T235745Z`: manifest `None`, drill ok: True (archive, restore, migration, rows, triggers, locale, cyrillic, ledger); status exit 0

> **Finding:** the first night on the migrated data, `birka-20261218T235745Z`: manifest `None`, drill ok: True (archive, restore, migration, rows, triggers, locale, cyrillic, ledger); status exit 0


# Part 3. The disk fails under the database: its container restarting over a broken data directory

- held: after the night 100 paid and a sale: Марта Давня owes 900.00

**The database's image** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q db)
```

```
postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24
```

**The database stopped, as the server's reboot stops it** — held (exit 0, 0.2 s)

```sh
docker compose stop db
```

```
Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped
```

**The failed disk: `global/pg_control` of the data directory overwritten with zeros** — held (exit 0, 0.1 s)

```sh
docker run --rm --network none -v birka-kept-check_db_data:/data --entrypoint sh postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24 -c 'ls -l /data/global/pg_control && dd if=/dev/zero of=/data/global/pg_control bs=8192 count=1 conv=notrunc 2>&1 && od -An -tx1 -N16 /data/global/pg_control'
```

```
-rw-------    1 postgres postgres      8192 Dec 18 23:57 /data/global/pg_control
1+0 records in
1+0 records out
8192 bytes (8.0KB) copied, 0.000015 seconds, 520.8MB/s
 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
```

**The database started, as the server's start starts it** — ran (exit 0, 0.1 s)

```sh
docker compose start db
```

```
Container birka-kept-check-db-1 Starting 
 Container birka-kept-check-db-1 Started
```

**The administrator's checks 1-4 ("When the server does not answer"), and the table's: `docker compose ps db`, the database's log, the disk, `docker volume ls`** — ran (exit 0, 0.5 s)

```sh
docker compose ps
echo '--- ps db'; docker compose ps db
echo '--- ps -a db'; docker compose ps -a db
echo '--- ready'; curl -ksS https://localhost:58643/api/v1/ready; echo
echo '--- api'; docker compose logs --since 15m api | tail -4
echo '--- db'; docker compose logs --since 15m db | tail -6
echo '--- disk'; df -h /
echo '--- volumes'; docker volume ls
```

```
NAME                              IMAGE                                                                                        COMMAND                  SERVICE        CREATED              STATUS                          PORTS
birka-kept-check-api-1            birka-kept-check-api                                                                         "uvicorn app.main:ap…"   api            55 seconds ago       Up 55 seconds (healthy)         8000/tcp
birka-kept-check-backup-watch-1   birka-kept-check-backup-watch                                                                "python -m scripts.b…"   backup-watch   55 seconds ago       Up 55 seconds                   8000/tcp
birka-kept-check-caddy-1          caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028       "caddy run --config …"   caddy          55 seconds ago       Up 54 seconds                   127.0.0.1:58280->80/tcp, 127.0.0.1:58643->443/tcp, 127.0.0.1:58643->443/udp
birka-kept-check-db-1             postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24   "docker-entrypoint.s…"   db             About a minute ago   Restarting (1) 18 seconds ago   
--- ps db
NAME                    IMAGE                                                                                        COMMAND                  SERVICE   CREATED              STATUS                          PORTS
birka-kept-check-db-1   postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24   "docker-entrypoint.s…"   db        About a minute ago   Restarting (1) 19 seconds ago   
--- ps -a db
NAME                    IMAGE                                                                                        COMMAND                  SERVICE   CREATED              STATUS                          PORTS
birka-kept-check-db-1   postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24   "docker-entrypoint.s…"   db        About a minute ago   Restarting (1) 19 seconds ago   
--- ready
{"status":"not_ready","reason":"database"}
--- api
api-1  | {"logger": "app.api.internal", "error": "gaierror", "cause": null, "event": "database.unreachable", "level": "warning", "request_id": "643cd445-f6bb-49cc-b444-519f15a6ec6f", "timestamp": "2026-12-18T23:58:13.690738Z"}
api-1  | 127.0.0.1:38198 - "GET /api/v1/ready HTTP/1.1" 503
api-1  | {"logger": "app.api.internal", "error": "gaierror", "cause": null, "event": "database.unreachable", "level": "warning", "request_id": "99df9ea6-0146-43a3-b4bd-b6b0a989c80e", "timestamp": "2026-12-18T23:58:33.822564Z"}
api-1  | 172.19.0.1:0 - "GET /api/v1/ready HTTP/1.1" 503
--- db
db-1  | 2026-12-18 23:58:01.749 UTC [1] LOG:  database system is shut down
db-1  | 
db-1  | PostgreSQL Database directory appears to contain a database; Skipping initialization
db-1  | 
db-1  | 2026-12-18 23:58:14.632 UTC [1] FATAL:  database files are incompatible with server
db-1  | 2026-12-18 23:58:14.632 UTC [1] LOG:  database system is shut down
--- disk
Filesystem        Size    Used   Avail Capacity iused ifree %iused  Mounted on
/dev/disk3s1s1   926Gi    12Gi   593Gi     2%    459k  4.3G    0%   /
--- volumes
DRIVER    VOLUME NAME
local     5f61d529d7ed476a6eda3e7919783b27545028dbcfbf3115895571529b245e47
local     05ece1493cede86c6bb642b937374cb297887b945783d2b488b4c05e2a0fe24f
local     9cd5554f637b311f84a579aa2a9136b3fe392e532700ba1ccec62a202a0a009a
local     45a77213b80e3698b98a710a8ac8acdc6a2e552d2f2af0eb3d08d69a5b2d5cd3
local     62c390450e0ac33537614b0752e7b1e8adaab3c52b86adf5c01b83766046634e
local     2286a293f6016539483fc0af12fcedb7adede545bc3acd789c0505fc8ef16e7d
local     3140d0f5b6898f9fa70cd820baacf530e315443ee22ce1ca810ee3f8f28edb30
local     63141c3b244b1700b7d75e5c7773c2ee0159cda411278b83027d7ce676754a61
local     174571dd57ceb6d5fda98734f58f4c33a96075d003d14a6c3e3b54b7f44513f6
local     ba7f51689a0e8f4a1f17d38949b81410f9d4cff640bb92b68782a87dce000afd
local     birka-kept-check_caddy_config
local     birka-kept-check_caddy_data
local     birka-kept-check_db_data
local     birka-kept-check_web_dist
local     d00f015e477bbe237e206708d717044a5e948ad666645f6cc089acf685cc75c4
local     e54160489674e97c7dc15552f830d11dd8e0fde6e6952c8cf70f1f3b966ff35a
local     fabe50c23845992db03cd4f579d9d9042e19a18d7170ee03ee4a46d5816c2fd0
```

- held: readiness from outside: not ready, `database`

- held: the volume is there: `birka-kept-check_db_data` in `docker volume ls`

`docker compose ps` lists the database: False; `docker compose ps -a db`: ['birka-kept-check-db-1   postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24   "docker-entrypoint.s…"   db        About a minute ago   Restarting (1) 19 seconds ago']

**The watcher, 7 minutes after the disk failed** — ran (exit 0, 0.2 s)

```sh
docker compose logs --since 10m backup-watch | grep -E 'server_trouble|telegram|chat_' | tail -8
```

```
backup-watch-1  | {"logger": "__main__", "look": "stocktakes", "event": "backup_watch.failed", "level": "error", "timestamp": "2026-12-19T00:01:40.250405Z", "exception": "Traceback (most recent call last):\n  File \"/app/scripts/backup_watch.py\", line 601, in every\n    await asyncio.wait_for(job(datetime.now(UTC)), timeout)\n  File \"/usr/local/lib/python3.12/asyncio/tasks.py\", line 520, in wait_for\n    return await fut\n           ^^^^^^^^^\n  File \"/app/scripts/backup_watch.py\", line 282, in tell_stocktakes\n    sent = await deliver_stocktakes(session, send=send, now=now)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/stocktake/messages.py\", line 67, in deliver\n    return await outbox.deliver(\n           ^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/telegram/outbox.py\", line 56, in deliver\n    await session.scalars(\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 562, in scalars\n    result = await self.execute(\n             ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 449, in execute\n    result = await greenlet_spawn(\n             ^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 201, in greenlet_spawn\n    result = context.throw(*sys.exc_info())\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2373, in execute\n    return self._execute_internal(\n           ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2261, in _execute_internal\n    conn = self._connection_for_bind(bind)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2113, in _connection_for_bind\n    return trans._connection_for_bind(engine, execution_options)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"<string>\", line 2, in _connection_for_bind\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/state_changes.py\", line 137, in _go\n    ret_value = fn(self, *arg, **kw)\n                ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 1191, in _connection_for_bind\n    conn = bind.connect()\n           ^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3295, in connect\n    return self._connection_cls(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 144, in __init__\n    self._dbapi_connection = engine.raw_connection()\n                             ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3319, in raw_connection\n    return self.pool.connect()\n           ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 448, in connect\n    return _ConnectionFairy._checkout(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 1290, in _checkout\n    fairy = _ConnectionRecord.checkout(pool)\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 717, in checkout\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 715, in checkout\n    dbapi_connection = rec.get_connection()\n                       ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 837, in get_connection\n    self.__connect()\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 900, in __connect\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 896, in __connect\n    self.dbapi_connection = connection = pool._invoke_creator(self)\n                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/create.py\", line 667, in connect\n    return dialect.connect(*cargs_tup, **cparams)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/default.py\", line 630, in connect\n    return self.loaded_dbapi.connect(*cargs, **cparams)  # type: ignore[no-any-return]  # NOQA: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py\", line 955, in connect\n    await_only(creator_fn(*arg, **kw)),\n    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 132, in await_only\n    return current.parent.switch(awaitable)  # type: ignore[no-any-return,attr-defined] # noqa: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 196, in greenlet_spawn\n    value = await result\n            ^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connection.py\", line 2443, in connect\n    return await connect_utils._connect(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1249, in _connect\n    raise last_error or exceptions.TargetServerAttributeNotMatched(\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1218, in _connect\n    conn = await _connect_addr(\n           ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1054, in _connect_addr\n    return await __connect_addr(params, True, *args)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1099, in __connect_addr\n    tr, pr = await connector\n             ^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 969, in _create_ssl_connection\n    tr, pr = await loop.create_connection(\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1083, in create_connection\n    infos = await self._ensure_resolved(\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1466, in _ensure_resolved\n    return await loop.getaddrinfo(host, port, family=family, type=type,\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 905, in getaddrinfo\n    return await self.run_in_executor(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/concurrent/futures/thread.py\", line 59, in run\n    result = self.fn(*self.args, **self.kwargs)\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/socket.py\", line 978, in getaddrinfo\n    for res in _socket.getaddrinfo(host, port, family, type, proto, flags):\n               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nsocket.gaierror: [Errno -3] Temporary failure in name resolution"}
backup-watch-1  | {"logger": "__main__", "look": "stocktakes", "event": "backup_watch.failed", "level": "error", "timestamp": "2026-12-19T00:02:40.336444Z", "exception": "Traceback (most recent call last):\n  File \"/app/scripts/backup_watch.py\", line 601, in every\n    await asyncio.wait_for(job(datetime.now(UTC)), timeout)\n  File \"/usr/local/lib/python3.12/asyncio/tasks.py\", line 520, in wait_for\n    return await fut\n           ^^^^^^^^^\n  File \"/app/scripts/backup_watch.py\", line 282, in tell_stocktakes\n    sent = await deliver_stocktakes(session, send=send, now=now)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/stocktake/messages.py\", line 67, in deliver\n    return await outbox.deliver(\n           ^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/telegram/outbox.py\", line 56, in deliver\n    await session.scalars(\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 562, in scalars\n    result = await self.execute(\n             ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 449, in execute\n    result = await greenlet_spawn(\n             ^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 201, in greenlet_spawn\n    result = context.throw(*sys.exc_info())\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2373, in execute\n    return self._execute_internal(\n           ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2261, in _execute_internal\n    conn = self._connection_for_bind(bind)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2113, in _connection_for_bind\n    return trans._connection_for_bind(engine, execution_options)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"<string>\", line 2, in _connection_for_bind\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/state_changes.py\", line 137, in _go\n    ret_value = fn(self, *arg, **kw)\n                ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 1191, in _connection_for_bind\n    conn = bind.connect()\n           ^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3295, in connect\n    return self._connection_cls(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 144, in __init__\n    self._dbapi_connection = engine.raw_connection()\n                             ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3319, in raw_connection\n    return self.pool.connect()\n           ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 448, in connect\n    return _ConnectionFairy._checkout(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 1290, in _checkout\n    fairy = _ConnectionRecord.checkout(pool)\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 717, in checkout\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 715, in checkout\n    dbapi_connection = rec.get_connection()\n                       ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 837, in get_connection\n    self.__connect()\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 900, in __connect\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 896, in __connect\n    self.dbapi_connection = connection = pool._invoke_creator(self)\n                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/create.py\", line 667, in connect\n    return dialect.connect(*cargs_tup, **cparams)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/default.py\", line 630, in connect\n    return self.loaded_dbapi.connect(*cargs, **cparams)  # type: ignore[no-any-return]  # NOQA: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py\", line 955, in connect\n    await_only(creator_fn(*arg, **kw)),\n    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 132, in await_only\n    return current.parent.switch(awaitable)  # type: ignore[no-any-return,attr-defined] # noqa: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 196, in greenlet_spawn\n    value = await result\n            ^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connection.py\", line 2443, in connect\n    return await connect_utils._connect(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1249, in _connect\n    raise last_error or exceptions.TargetServerAttributeNotMatched(\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1218, in _connect\n    conn = await _connect_addr(\n           ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1054, in _connect_addr\n    return await __connect_addr(params, True, *args)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1099, in __connect_addr\n    tr, pr = await connector\n             ^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 969, in _create_ssl_connection\n    tr, pr = await loop.create_connection(\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1083, in create_connection\n    infos = await self._ensure_resolved(\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1466, in _ensure_resolved\n    return await loop.getaddrinfo(host, port, family=family, type=type,\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 905, in getaddrinfo\n    return await self.run_in_executor(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/concurrent/futures/thread.py\", line 59, in run\n    result = self.fn(*self.args, **self.kwargs)\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/socket.py\", line 978, in getaddrinfo\n    for res in _socket.getaddrinfo(host, port, family, type, proto, flags):\n               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nsocket.gaierror: [Errno -3] Temporary failure in name resolution"}
backup-watch-1  | {"logger": "__main__", "kind": "NOT_ANSWERING", "moment": "START", "event": "backup_watch.server_trouble", "level": "warning", "timestamp": "2026-12-19T00:02:40.354500Z"}
backup-watch-1  | {"logger": "__main__", "error": "TelegramNetworkError: HTTP Client says - ClientConnectorDNSError: Cannot connect to host api.telegram.org:443 ssl:default [Temporary failure in name resolution]", "event": "backup_watch.telegram_unreachable", "level": "warning", "timestamp": "2026-12-19T00:02:40.619337Z"}
backup-watch-1  | {"logger": "__main__", "look": "stocktakes", "event": "backup_watch.failed", "level": "error", "timestamp": "2026-12-19T00:03:40.409012Z", "exception": "Traceback (most recent call last):\n  File \"/app/scripts/backup_watch.py\", line 601, in every\n    await asyncio.wait_for(job(datetime.now(UTC)), timeout)\n  File \"/usr/local/lib/python3.12/asyncio/tasks.py\", line 520, in wait_for\n    return await fut\n           ^^^^^^^^^\n  File \"/app/scripts/backup_watch.py\", line 282, in tell_stocktakes\n    sent = await deliver_stocktakes(session, send=send, now=now)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/stocktake/messages.py\", line 67, in deliver\n    return await outbox.deliver(\n           ^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/telegram/outbox.py\", line 56, in deliver\n    await session.scalars(\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 562, in scalars\n    result = await self.execute(\n             ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 449, in execute\n    result = await greenlet_spawn(\n             ^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 201, in greenlet_spawn\n    result = context.throw(*sys.exc_info())\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2373, in execute\n    return self._execute_internal(\n           ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2261, in _execute_internal\n    conn = self._connection_for_bind(bind)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2113, in _connection_for_bind\n    return trans._connection_for_bind(engine, execution_options)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"<string>\", line 2, in _connection_for_bind\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/state_changes.py\", line 137, in _go\n    ret_value = fn(self, *arg, **kw)\n                ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 1191, in _connection_for_bind\n    conn = bind.connect()\n           ^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3295, in connect\n    return self._connection_cls(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 144, in __init__\n    self._dbapi_connection = engine.raw_connection()\n                             ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3319, in raw_connection\n    return self.pool.connect()\n           ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 448, in connect\n    return _ConnectionFairy._checkout(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 1290, in _checkout\n    fairy = _ConnectionRecord.checkout(pool)\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 717, in checkout\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 715, in checkout\n    dbapi_connection = rec.get_connection()\n                       ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 837, in get_connection\n    self.__connect()\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 900, in __connect\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 896, in __connect\n    self.dbapi_connection = connection = pool._invoke_creator(self)\n                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/create.py\", line 667, in connect\n    return dialect.connect(*cargs_tup, **cparams)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/default.py\", line 630, in connect\n    return self.loaded_dbapi.connect(*cargs, **cparams)  # type: ignore[no-any-return]  # NOQA: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py\", line 955, in connect\n    await_only(creator_fn(*arg, **kw)),\n    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 132, in await_only\n    return current.parent.switch(awaitable)  # type: ignore[no-any-return,attr-defined] # noqa: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 196, in greenlet_spawn\n    value = await result\n            ^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connection.py\", line 2443, in connect\n    return await connect_utils._connect(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1249, in _connect\n    raise last_error or exceptions.TargetServerAttributeNotMatched(\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1218, in _connect\n    conn = await _connect_addr(\n           ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1054, in _connect_addr\n    return await __connect_addr(params, True, *args)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1099, in __connect_addr\n    tr, pr = await connector\n             ^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 969, in _create_ssl_connection\n    tr, pr = await loop.create_connection(\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1083, in create_connection\n    infos = await self._ensure_resolved(\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1466, in _ensure_resolved\n    return await loop.getaddrinfo(host, port, family=family, type=type,\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 905, in getaddrinfo\n    return await self.run_in_executor(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/concurrent/futures/thread.py\", line 59, in run\n    result = self.fn(*self.args, **self.kwargs)\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/socket.py\", line 978, in getaddrinfo\n    for res in _socket.getaddrinfo(host, port, family, type, proto, flags):\n               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nsocket.gaierror: [Errno -3] Temporary failure in name resolution"}
backup-watch-1  | {"logger": "__main__", "error": "TelegramNetworkError: HTTP Client says - ClientConnectorDNSError: Cannot connect to host api.telegram.org:443 ssl:default [Temporary failure in name resolution]", "event": "backup_watch.telegram_unreachable", "level": "warning", "timestamp": "2026-12-19T00:03:40.901950Z"}
backup-watch-1  | {"logger": "__main__", "look": "stocktakes", "event": "backup_watch.failed", "level": "error", "timestamp": "2026-12-19T00:04:40.487740Z", "exception": "Traceback (most recent call last):\n  File \"/app/scripts/backup_watch.py\", line 601, in every\n    await asyncio.wait_for(job(datetime.now(UTC)), timeout)\n  File \"/usr/local/lib/python3.12/asyncio/tasks.py\", line 520, in wait_for\n    return await fut\n           ^^^^^^^^^\n  File \"/app/scripts/backup_watch.py\", line 282, in tell_stocktakes\n    sent = await deliver_stocktakes(session, send=send, now=now)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/stocktake/messages.py\", line 67, in deliver\n    return await outbox.deliver(\n           ^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/telegram/outbox.py\", line 56, in deliver\n    await session.scalars(\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 562, in scalars\n    result = await self.execute(\n             ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 449, in execute\n    result = await greenlet_spawn(\n             ^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 201, in greenlet_spawn\n    result = context.throw(*sys.exc_info())\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2373, in execute\n    return self._execute_internal(\n           ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2261, in _execute_internal\n    conn = self._connection_for_bind(bind)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2113, in _connection_for_bind\n    return trans._connection_for_bind(engine, execution_options)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"<string>\", line 2, in _connection_for_bind\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/state_changes.py\", line 137, in _go\n    ret_value = fn(self, *arg, **kw)\n                ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 1191, in _connection_for_bind\n    conn = bind.connect()\n           ^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3295, in connect\n    return self._connection_cls(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 144, in __init__\n    self._dbapi_connection = engine.raw_connection()\n                             ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3319, in raw_connection\n    return self.pool.connect()\n           ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 448, in connect\n    return _ConnectionFairy._checkout(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 1290, in _checkout\n    fairy = _ConnectionRecord.checkout(pool)\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 717, in checkout\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 715, in checkout\n    dbapi_connection = rec.get_connection()\n                       ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 837, in get_connection\n    self.__connect()\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 900, in __connect\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 896, in __connect\n    self.dbapi_connection = connection = pool._invoke_creator(self)\n                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/create.py\", line 667, in connect\n    return dialect.connect(*cargs_tup, **cparams)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/default.py\", line 630, in connect\n    return self.loaded_dbapi.connect(*cargs, **cparams)  # type: ignore[no-any-return]  # NOQA: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py\", line 955, in connect\n    await_only(creator_fn(*arg, **kw)),\n    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 132, in await_only\n    return current.parent.switch(awaitable)  # type: ignore[no-any-return,attr-defined] # noqa: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 196, in greenlet_spawn\n    value = await result\n            ^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connection.py\", line 2443, in connect\n    return await connect_utils._connect(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1249, in _connect\n    raise last_error or exceptions.TargetServerAttributeNotMatched(\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1218, in _connect\n    conn = await _connect_addr(\n           ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1054, in _connect_addr\n    return await __connect_addr(params, True, *args)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1099, in __connect_addr\n    tr, pr = await connector\n             ^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 969, in _create_ssl_connection\n    tr, pr = await loop.create_connection(\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1083, in create_connection\n    infos = await self._ensure_resolved(\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1466, in _ensure_resolved\n    return await loop.getaddrinfo(host, port, family=family, type=type,\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 905, in getaddrinfo\n    return await self.run_in_executor(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/concurrent/futures/thread.py\", line 59, in run\n    result = self.fn(*self.args, **self.kwargs)\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/socket.py\", line 978, in getaddrinfo\n    for res in _socket.getaddrinfo(host, port, family, type, proto, flags):\n               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nsocket.gaierror: [Errno -3] Temporary failure in name resolution"}
backup-watch-1  | {"logger": "__main__", "error": "TelegramNetworkError: HTTP Client says - ClientConnectorDNSError: Cannot connect to host api.telegram.org:443 ssl:default [Temporary failure in name resolution]", "event": "backup_watch.telegram_unreachable", "level": "warning", "timestamp": "2026-12-19T00:04:41.179610Z"}
```

# Part 4. Going back whole on the same server, by the server runbook's block

- held: restoring for real's step 1 on the owner's computer: the newest night whose drill says ok is `birka-20261218T235745Z`

- held: restoring for real's steps 1-2: `birka-20261218T235745Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**The copy, from the owner's computer** — held (exit 0, 0.0 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-older-night-1219/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

**The block's first line, as printed: «the state being left, kept too»** — ran (exit 1, 0.1 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-older-night-1219/new-server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
```

```
Container birka-kept-check-db-1 Starting 
 Container birka-kept-check-db-1 Started 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Error dependency db failed to start
dependency failed to start: container birka-kept-check-db-1 is unhealthy
```

It exited 1; new in `backups/`: nothing; `last-run.json` says ok: True.

**The block to its first `# here`, its first line left out** — held (exit 0, 2.0 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-older-night-1219/new-server/srv/birka/infra
git -C ~/.cache/birka-runtime/rehearsal-older-night-1219/new-server/srv/birka checkout de9f78c   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-older-night-1219/new-server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 exporting manifest list sha256:2bea0a1089c33a889e0e51fa01ffd58ef58ed7dfd8064bfdad7ead849ff6c987 done
#16 naming to docker.io/library/birka-kept-check-ops:latest done
#16 unpacking to docker.io/library/birka-kept-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built 
 Container birka-kept-check-backup-watch-1 Stopping 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-api-1 Stopped
```

**At its first `# here`: can the database still be read?** — ran (exit 1, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT 1"'
```

```
Error response from daemon: Container 0a8e4d02bcd71efab0624593976ca6a0383ee41ea18c561650f3446135c4a7c5 is restarting, wait until the container is running
```

**The block, to its second `# here`: the database removed, restored from `~/birka.dump`, its rights** — held (exit 0, 6.8 s)

```sh
docker compose rm -sf db && docker volume rm birka-kept-check_db_data   # the database, and every row since the backup
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
```

```
 Container birka-kept-check-db-1 Creating 
 Container birka-kept-check-db-1 Created 
 Container birka-kept-check-db-1 Starting 
 Container birka-kept-check-db-1 Started 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-241f0469eb6b Creating 
 Container birka-kept-check-ops-run-241f0469eb6b Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**The block, its end: started** — held (exit 0, 2.8 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready
```

```
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**What the restored database holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sale', count(*) FROM sale UNION ALL SELECT 'refund', count(*) FROM refund
UNION ALL SELECT 'credit_entry', count(*) FROM credit_entry;
SQL
```

```
sale|3
refund|1
credit_entry|3
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
de9f78c
0041_first_days_mark.py
0041_first_days_mark
```

- held: gone back: `de9f78c` on `0041_first_days_mark`; Марта Давня owes 1000.00, the 100 and the sale lost with the disk; {'sale': (3,), 'refund': (1,), 'credit_entry': (3,)}

**Every service** — held (exit 0, 0.1 s)

```sh
docker compose ps --format '{{.Service}} {{.State}} {{.Status}}'
```

```
api running Up 3 seconds (health: starting)
backup-watch running Up 3 seconds
caddy running Up 7 minutes
db running Up 9 seconds (healthy)
```

**«Delete `birka.dump`, here (`rm ~/birka.dump`)»** — held (exit 0, 0.0 s)

```sh
rm ~/birka.dump
```

```

```

**The watcher, started again by the block, 2.5 minutes on** — ran (exit 0, 0.3 s)

```sh
docker compose logs --since 4m backup-watch | grep -E 'server_trouble|telegram|started' | tail -8
```

```
backup-watch-1  | {"logger": "__main__", "look": "stocktakes", "event": "backup_watch.failed", "level": "error", "timestamp": "2026-12-19T00:03:40.409012Z", "exception": "Traceback (most recent call last):\n  File \"/app/scripts/backup_watch.py\", line 601, in every\n    await asyncio.wait_for(job(datetime.now(UTC)), timeout)\n  File \"/usr/local/lib/python3.12/asyncio/tasks.py\", line 520, in wait_for\n    return await fut\n           ^^^^^^^^^\n  File \"/app/scripts/backup_watch.py\", line 282, in tell_stocktakes\n    sent = await deliver_stocktakes(session, send=send, now=now)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/stocktake/messages.py\", line 67, in deliver\n    return await outbox.deliver(\n           ^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/telegram/outbox.py\", line 56, in deliver\n    await session.scalars(\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 562, in scalars\n    result = await self.execute(\n             ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 449, in execute\n    result = await greenlet_spawn(\n             ^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 201, in greenlet_spawn\n    result = context.throw(*sys.exc_info())\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2373, in execute\n    return self._execute_internal(\n           ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2261, in _execute_internal\n    conn = self._connection_for_bind(bind)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2113, in _connection_for_bind\n    return trans._connection_for_bind(engine, execution_options)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"<string>\", line 2, in _connection_for_bind\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/state_changes.py\", line 137, in _go\n    ret_value = fn(self, *arg, **kw)\n                ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 1191, in _connection_for_bind\n    conn = bind.connect()\n           ^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3295, in connect\n    return self._connection_cls(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 144, in __init__\n    self._dbapi_connection = engine.raw_connection()\n                             ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3319, in raw_connection\n    return self.pool.connect()\n           ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 448, in connect\n    return _ConnectionFairy._checkout(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 1290, in _checkout\n    fairy = _ConnectionRecord.checkout(pool)\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 717, in checkout\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 715, in checkout\n    dbapi_connection = rec.get_connection()\n                       ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 837, in get_connection\n    self.__connect()\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 900, in __connect\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 896, in __connect\n    self.dbapi_connection = connection = pool._invoke_creator(self)\n                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/create.py\", line 667, in connect\n    return dialect.connect(*cargs_tup, **cparams)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/default.py\", line 630, in connect\n    return self.loaded_dbapi.connect(*cargs, **cparams)  # type: ignore[no-any-return]  # NOQA: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py\", line 955, in connect\n    await_only(creator_fn(*arg, **kw)),\n    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 132, in await_only\n    return current.parent.switch(awaitable)  # type: ignore[no-any-return,attr-defined] # noqa: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 196, in greenlet_spawn\n    value = await result\n            ^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connection.py\", line 2443, in connect\n    return await connect_utils._connect(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1249, in _connect\n    raise last_error or exceptions.TargetServerAttributeNotMatched(\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1218, in _connect\n    conn = await _connect_addr(\n           ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1054, in _connect_addr\n    return await __connect_addr(params, True, *args)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1099, in __connect_addr\n    tr, pr = await connector\n             ^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 969, in _create_ssl_connection\n    tr, pr = await loop.create_connection(\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1083, in create_connection\n    infos = await self._ensure_resolved(\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1466, in _ensure_resolved\n    return await loop.getaddrinfo(host, port, family=family, type=type,\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 905, in getaddrinfo\n    return await self.run_in_executor(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/concurrent/futures/thread.py\", line 59, in run\n    result = self.fn(*self.args, **self.kwargs)\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/socket.py\", line 978, in getaddrinfo\n    for res in _socket.getaddrinfo(host, port, family, type, proto, flags):\n               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nsocket.gaierror: [Errno -3] Temporary failure in name resolution"}
backup-watch-1  | {"logger": "__main__", "error": "TelegramNetworkError: HTTP Client says - ClientConnectorDNSError: Cannot connect to host api.telegram.org:443 ssl:default [Temporary failure in name resolution]", "event": "backup_watch.telegram_unreachable", "level": "warning", "timestamp": "2026-12-19T00:03:40.901950Z"}
backup-watch-1  | {"logger": "__main__", "look": "stocktakes", "event": "backup_watch.failed", "level": "error", "timestamp": "2026-12-19T00:04:40.487740Z", "exception": "Traceback (most recent call last):\n  File \"/app/scripts/backup_watch.py\", line 601, in every\n    await asyncio.wait_for(job(datetime.now(UTC)), timeout)\n  File \"/usr/local/lib/python3.12/asyncio/tasks.py\", line 520, in wait_for\n    return await fut\n           ^^^^^^^^^\n  File \"/app/scripts/backup_watch.py\", line 282, in tell_stocktakes\n    sent = await deliver_stocktakes(session, send=send, now=now)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/stocktake/messages.py\", line 67, in deliver\n    return await outbox.deliver(\n           ^^^^^^^^^^^^^^^^^^^^^\n  File \"/app/app/modules/telegram/outbox.py\", line 56, in deliver\n    await session.scalars(\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 562, in scalars\n    result = await self.execute(\n             ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/session.py\", line 449, in execute\n    result = await greenlet_spawn(\n             ^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 201, in greenlet_spawn\n    result = context.throw(*sys.exc_info())\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2373, in execute\n    return self._execute_internal(\n           ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2261, in _execute_internal\n    conn = self._connection_for_bind(bind)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 2113, in _connection_for_bind\n    return trans._connection_for_bind(engine, execution_options)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"<string>\", line 2, in _connection_for_bind\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/state_changes.py\", line 137, in _go\n    ret_value = fn(self, *arg, **kw)\n                ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/orm/session.py\", line 1191, in _connection_for_bind\n    conn = bind.connect()\n           ^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3295, in connect\n    return self._connection_cls(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 144, in __init__\n    self._dbapi_connection = engine.raw_connection()\n                             ^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py\", line 3319, in raw_connection\n    return self.pool.connect()\n           ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 448, in connect\n    return _ConnectionFairy._checkout(self)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 1290, in _checkout\n    fairy = _ConnectionRecord.checkout(pool)\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 717, in checkout\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 715, in checkout\n    dbapi_connection = rec.get_connection()\n                       ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 837, in get_connection\n    self.__connect()\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 900, in __connect\n    with util.safe_reraise():\n         ^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/langhelpers.py\", line 122, in __exit__\n    raise exc_value.with_traceback(exc_tb)\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/pool/base.py\", line 896, in __connect\n    self.dbapi_connection = connection = pool._invoke_creator(self)\n                                         ^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/create.py\", line 667, in connect\n    return dialect.connect(*cargs_tup, **cparams)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/default.py\", line 630, in connect\n    return self.loaded_dbapi.connect(*cargs, **cparams)  # type: ignore[no-any-return]  # NOQA: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py\", line 955, in connect\n    await_only(creator_fn(*arg, **kw)),\n    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 132, in await_only\n    return current.parent.switch(awaitable)  # type: ignore[no-any-return,attr-defined] # noqa: E501\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py\", line 196, in greenlet_spawn\n    value = await result\n            ^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connection.py\", line 2443, in connect\n    return await connect_utils._connect(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1249, in _connect\n    raise last_error or exceptions.TargetServerAttributeNotMatched(\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1218, in _connect\n    conn = await _connect_addr(\n           ^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1054, in _connect_addr\n    return await __connect_addr(params, True, *args)\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 1099, in __connect_addr\n    tr, pr = await connector\n             ^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/site-packages/asyncpg/connect_utils.py\", line 969, in _create_ssl_connection\n    tr, pr = await loop.create_connection(\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1083, in create_connection\n    infos = await self._ensure_resolved(\n            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 1466, in _ensure_resolved\n    return await loop.getaddrinfo(host, port, family=family, type=type,\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/asyncio/base_events.py\", line 905, in getaddrinfo\n    return await self.run_in_executor(\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/concurrent/futures/thread.py\", line 59, in run\n    result = self.fn(*self.args, **self.kwargs)\n             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\n  File \"/usr/local/lib/python3.12/socket.py\", line 978, in getaddrinfo\n    for res in _socket.getaddrinfo(host, port, family, type, proto, flags):\n               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nsocket.gaierror: [Errno -3] Temporary failure in name resolution"}
backup-watch-1  | {"logger": "__main__", "error": "TelegramNetworkError: HTTP Client says - ClientConnectorDNSError: Cannot connect to host api.telegram.org:443 ssl:default [Temporary failure in name resolution]", "event": "backup_watch.telegram_unreachable", "level": "warning", "timestamp": "2026-12-19T00:04:41.179610Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-19T00:05:00.377951Z"}
```

**Restoring for real's step 9: before a night runs here** — ran (exit 1, 1.9 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status; echo "exit $?"
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-64d13c4ef802 Creating 
 Container birka-kept-check-backup-watch-run-64d13c4ef802 Created 
{"state": "NOT_SET_UP", "checked_at": "2026-12-19T00:07:33.926630+00:00", "latest": null}
```

**The first night here** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-8ba6a268be83 Creating 
 Container birka-kept-check-ops-run-8ba6a268be83 Created 
{"started_at": "2026-12-19T00:07:35.679872+00:00", "ok": true, "problems": [], "archive": "birka-20261219T000735Z.dump.age", "bytes": 378721, "rows": 221, "drill": {"ok": true, "restore_seconds": 0.189, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T00:07:36.170221+00:00"}
{
  "started_at": "2026-12-19T00:07:35.679872+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T000735Z.dump.age",
  "bytes": 378721,
  "rows": 221,
  "drill": {
    "ok": true,
    "restore_seconds": 0.189,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T00:07:36.170221+00:00"
}
```

**`--status`** — ran (exit 0, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-8f72281eb342 Creating 
 Container birka-kept-check-backup-watch-run-8f72281eb342 Created 
{"state": "OK", "checked_at": "2026-12-19T00:07:37.915591+00:00", "latest": {"finished_at": "2026-12-19T00:07:36.170221+00:00", "ok": true, "archive": "birka-20261219T000735Z.dump.age", "problems": []}}
```

- held: the night held; status exit 0

**Removed** — ran (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-web-1 Stopping 
 Container birka-kept-check-web-1 Stopped 
 Container birka-kept-check-web-1 Removing 
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_outside Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the API runs `7d6835db` on schema `0040_warehouse_stocktake`
- the owner's computer holds `birka-20261218T235719Z`: its manifest names `None`, its drill ok: True
- the first night on the migrated data, `birka-20261218T235745Z`: manifest `None`, drill ok: True (archive, restore, migration, rows, triggers, locale, cyrillic, ledger); status exit 0
