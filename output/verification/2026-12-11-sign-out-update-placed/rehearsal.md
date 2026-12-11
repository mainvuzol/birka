# Rehearsal: restoring's step 8 at `55ab96c`, its `UPDATE` placed before the API starts, for two people

Started 2026-12-11 20:01:09 EET, main at `6ed6347`. Compose project `birka-restore-check`, Caddy on loopback 58180/58543; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

Step 8's two statements, as printed in `backup-restore-runbook.md`:

```sql
UPDATE app_user SET session_epoch = greatest(session_epoch + 1, floor(extract(epoch FROM now() - timestamptz '2026-01-01 00:00:00+00'))::int) WHERE telegram_user_id IN (<each one signed out>);
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (<each one signed out>);
```

# Part 1. Installed at `55ab96c`; Ніна and Віра, sellers of MAIN; a night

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

**Install steps 3, 4 and 8's directory, at `55ab96c`** — held (exit 0, 11.9 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready; echo
```

```
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-backup-watch-1 Starting 
 Container birka-restore-check-api-1 Starting 
 Container birka-restore-check-web-1 Started 
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-web-1 Exited 
 Container birka-restore-check-caddy-1 Starting 
 Container birka-restore-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58543 
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
55ab96c
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `55ab96c` on schema `0041`

**Install steps 6 and 7: the owner and the places; Ніна and Віра, sellers of MAIN** — held (exit 0, 3.1 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store MAIN --role SELLER --name "Ніна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000431 \
  --store MAIN --role SELLER --name "Віра"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-fae18e86dc1d Creating 
 Container birka-restore-check-api-run-fae18e86dc1d Created 
seed complete for organization ac6ab2f4-ccff-4836-873e-08e3c9b7c1dd
 Container birka-restore-check-api-run-4b5524b7de3c Creating 
 Container birka-restore-check-api-run-4b5524b7de3c Created 
2026-12-11 18:01:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=84d46e59-ea03-49da-ab9b-7955cd48cb0e role=SELLER
granted: 700000407 is SELLER in MAIN
 Container birka-restore-check-api-run-1857bc669dc2 Creating 
 Container birka-restore-check-api-run-1857bc669dc2 Created 
2026-12-11 18:01:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=5d151b6c-7a91-4829-948b-344a6ec1ad6f role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-restore-check-api-run-ba9e02f374c8 Creating 
 Container birka-restore-check-api-run-ba9e02f374c8 Created 
700000431  Віра  [Репетиція]
    SELLER   MAIN
700000401  Власниця  [Репетиція]
    OWNER    every store
700000407  Ніна  [Репетиція]
    SELLER   MAIN
```

**A night at the old release (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-restore-check-db-1 Running 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-681cebaae26b Creating 
 Container birka-restore-check-ops-run-681cebaae26b Created 
{"started_at": "2026-12-11T18:01:27.705351+00:00", "ok": true, "problems": [], "archive": "birka-20261211T180127Z.dump.age", "bytes": 361027, "rows": 94, "drill": {"ok": true, "restore_seconds": 0.193, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-11T18:01:28.219575+00:00"}
{
  "started_at": "2026-12-11T18:01:27.705351+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261211T180127Z.dump.age",
  "bytes": 361027,
  "rows": 94,
  "drill": {
    "ok": true,
    "restore_seconds": 0.193,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-11T18:01:28.219575+00:00"
}
```

- held: each signed in on the old release

# Part 2. The update to main, `6ed6347`, by the runbook's block

**The update to `6ed6347`, its block (its first line backs up the state being left)** — held (exit 0, 8.9 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-sign-out-update-placed-1211/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-sign-out-update-placed-1211/server/srv/birka checkout 6ed6347
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-sign-out-update-placed-1211/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-restore-check-web-1 Starting 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-backup-watch-1 Starting 
 Container birka-restore-check-api-1 Starting 
 Container birka-restore-check-web-1 Started 
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
6ed6347
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `6ed6347`; both phones still work; the update's backup is birka-20261211T180130Z

# Part 3. On main: Ніна's phone lost, then her next; Віра's lost once; each holds the next

**Ніна's phone lost: signed out (on main)** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-a3a632eaaf19 Creating 
 Container birka-restore-check-api-run-a3a632eaaf19 Created 
2026-12-11 18:01:40 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=29786500 user_id=a394b1ac-b75a-44fe-bdb0-20a68fd33236
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Віра's phone lost: signed out (on main)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000431
```

```
Container birka-restore-check-api-run-b2e25d82c13d Creating 
 Container birka-restore-check-api-run-b2e25d82c13d Created 
2026-12-11 18:01:43 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=29786503 user_id=c40d8526-e5c0-437d-8101-c6bdb1ef1158
signed out: 700000431, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Ніна's phone lost: signed out (on main)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-20ce865b4895 Creating 
 Container birka-restore-check-api-run-20ce865b4895 Created 
2026-12-11 18:01:46 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=29786506 user_id=a394b1ac-b75a-44fe-bdb0-20a68fd33236
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407, 700000431) ORDER BY telegram_user_id;
SQL
```

```
700000407|29786506
700000431|29786503
```

Their numbers on main: {700000407: 29786506, 700000431: 29786503}. Their phones answer {'Ніна 1': 401, 'Віра 1': 401, 'Ніна 2': 401, 'Віра 2': 200, 'Ніна 3': 200}.

- held: on main each sign-out raises the number to the clock's seconds; the lost phones refused, each holds the next

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-sign-out-update-placed-1211/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-sign-out-update-placed-1211/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds the update's backup birka-20261211T180130Z

# Part 4. Going back whole on the same server to the update's backup birka-20261211T180130Z, at `55ab96c`'s code; step 8 as printed for that code

- held: restoring for real's steps 1-2: `birka-20261211T180130Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

- held: the block has its two `# here` lines (3 parts)

**The block to its first `# here`** — held (exit 0, 4.3 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-sign-out-update-placed-1211/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-sign-out-update-placed-1211/server/srv/birka checkout 55ab96c   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-sign-out-update-placed-1211/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 exporting manifest list sha256:a7e30f5f34e3b4c2574d84694af72f66b0ddf96a6d824fadcff2c7f221271636 done
#16 naming to docker.io/library/birka-restore-check-ops:latest done
#16 unpacking to docker.io/library/birka-restore-check-ops:latest 0.0s done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-restore-check-ops Built 
 Container birka-restore-check-backup-watch-1 Stopping 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-api-1 Stopped
```

**Here, while the database can still be read: step 8's query, with the backup's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-11 18:01:30+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-11 18:01:40.352537+00|people.signed_out||{"session_epoch": 29786500, "telegram_user_id": 700000407}
2026-12-11 18:01:43.197259+00|people.signed_out||{"session_epoch": 29786503, "telegram_user_id": 700000431}
2026-12-11 18:01:46.027212+00|people.signed_out||{"session_epoch": 29786506, "telegram_user_id": 700000407}
```

The last `people.signed_out` line of each person names: {700000407: 29786506, 700000431: 29786503}

**The block to its second `# here`: the database removed, restored, its rights** — held (exit 0, 6.8 s)

```sh
docker compose rm -sf db && docker volume rm birka-restore-check_db_data   # the database, and every row since the backup
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
```

```
 Container birka-restore-check-db-1 Creating 
 Container birka-restore-check-db-1 Created 
 Container birka-restore-check-db-1 Starting 
 Container birka-restore-check-db-1 Started 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-e705640a84f5 Creating 
 Container birka-restore-check-ops-run-e705640a84f5 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407, 700000431) ORDER BY telegram_user_id;
SQL
```

```
700000407|0
700000431|0
```

**Here, before the API starts: step 8's `UPDATE`, as printed, once, for both** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
UPDATE app_user SET session_epoch = greatest(session_epoch + 1, floor(extract(epoch FROM now() - timestamptz '2026-01-01 00:00:00+00'))::int) WHERE telegram_user_id IN (700000407, 700000431);
SELECT 'raised';
SQL
```

```
UPDATE 2
raised
```

**Step 8's check, in the same `psql`** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407, 700000431);
SQL
```

```
700000407|29786517
700000431|29786517
```

Restored: {700000407: 0, 700000431: 0}. Step 8's check after the `UPDATE`: {700000407: 29786517, 700000431: 29786517}.

- held: the `UPDATE` ran before the API, for both people: `UPDATE 2
raised`

**The block's end: start, readiness** — held (exit 0, 2.9 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready
```

```
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
55ab96c
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `55ab96c` on schema `0041`

# Case A. Their phones, from the server's first answer

Their phones answer {'Ніна 1': 401, 'Віра 1': 401, 'Ніна 2': 401, 'Віра 2': 401, 'Ніна 3': 401}; new sign-ins {'Ніна 4': 200, 'Віра 3': 200}, then {'Ніна 4': 200, 'Віра 3': 200}.

- held: case A: from the server's first answer every phone of both is refused, the three lost and the two they held; each signs in again at once, on the old release

# Case B. Step 8's check

- held: case B: each person's number ({700000407: 29786517, 700000431: 29786517}) is at least the one their last line names ({700000407: 29786506, 700000431: 29786503}), and above the restored one ({700000407: 0, 700000431: 0})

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
 Container birka-restore-check-caddy-1 Stopped 
 Container birka-restore-check-caddy-1 Removing 
 Container birka-restore-check-caddy-1 Removed 
 Container birka-restore-check-web-1 Stopping 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-web-1 Stopped 
 Container birka-restore-check-web-1 Removing 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-backup-watch-1 Removing 
 Container birka-restore-check-web-1 Removed 
 Container birka-restore-check-backup-watch-1 Removed 
 Container birka-restore-check-api-1 Stopped 
 Container birka-restore-check-api-1 Removing 
 Container birka-restore-check-api-1 Removed 
 Container birka-restore-check-db-1 Stopping 
 Container birka-restore-check-db-1 Stopped 
 Container birka-restore-check-db-1 Removing 
 Container birka-restore-check-db-1 Removed 
 Volume birka-restore-check_caddy_config Removing 
 Volume birka-restore-check_caddy_data Removing 
 Volume birka-restore-check_db_data Removing 
 Network birka-restore-check_edge Removing 
 Network birka-restore-check_default Removing 
 Volume birka-restore-check_web_dist Removing 
 Volume birka-restore-check_db_data Removed 
 Volume birka-restore-check_caddy_config Removed 
 Volume birka-restore-check_caddy_data Removed 
 Volume birka-restore-check_web_dist Removed 
 Network birka-restore-check_edge Removed 
 Network birka-restore-check_default Removed
```

This project's images removed: ['birka-restore-check-api', 'birka-restore-check-backup-watch', 'birka-restore-check-ops', 'birka-restore-check-web']

## Findings

None.
