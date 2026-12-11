# Rehearsal: one sign-out made again after going back whole, at main `2e5978d` and at `55ab96c`

Started 2026-12-10 20:26:43 EET. Compose project `birka-restore-check`, Caddy on loopback 58180/58543; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

# Part 1. Installed at `55ab96c` (main before the fix), Ніна a seller of MAIN; a night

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

**Install steps 3, 4 and 8's directory, at `55ab96c`** — held (exit 0, 13.7 s)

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

**Install steps 6 and 7: the owner and the places; Ніна, a seller of MAIN** — held (exit 0, 2.4 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store MAIN --role SELLER --name "Ніна"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-b921f6559612 Creating 
 Container birka-restore-check-api-run-b921f6559612 Created 
seed complete for organization e84a8562-470e-49dc-8155-1ee9f7dee9b5
 Container birka-restore-check-api-run-892f14375020 Creating 
 Container birka-restore-check-api-run-892f14375020 Created 
2026-12-10 18:27:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=3764f7d8-73d5-48e7-9448-790e9af4b38c role=SELLER
granted: 700000407 is SELLER in MAIN
 Container birka-restore-check-api-run-335d26819619 Creating 
 Container birka-restore-check-api-run-335d26819619 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000407  Ніна  [Репетиція]
    SELLER   MAIN
```

**A night at the old release (cron's command, by hand)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-restore-check-db-1 Running 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-7dd9b83021aa Creating 
 Container birka-restore-check-ops-run-7dd9b83021aa Created 
{"started_at": "2026-12-10T18:27:03.384392+00:00", "ok": true, "problems": [], "archive": "birka-20261210T182703Z.dump.age", "bytes": 360875, "rows": 91, "drill": {"ok": true, "restore_seconds": 0.19, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-10T18:27:03.900676+00:00"}
{
  "started_at": "2026-12-10T18:27:03.384392+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261210T182703Z.dump.age",
  "bytes": 360875,
  "rows": 91,
  "drill": {
    "ok": true,
    "restore_seconds": 0.19,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-10T18:27:03.900676+00:00"
}
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|0
```

- held: Ніна's first phone signed in on the old release; her number 0

# Part 2. «A new version»: the update to main, `2e5978d`, by the runbook's block

**The update to `2e5978d`, its block (its first line backs up the state being left)** — held (exit 0, 14.1 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka checkout 2e5978d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka rev-parse --short HEAD)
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
2e5978d
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `2e5978d`; Ніна's first phone still works; the update's backup is birka-20261210T182705Z

# Part 3. On main: Ніна's first phone lost; a night; her next two lost; she holds a fourth

**Her first phone lost: signed out (on main)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-2b8ee66ddc2a Creating 
 Container birka-restore-check-api-run-2b8ee66ddc2a Created 
2026-12-10 18:27:21 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=29701641 user_id=30aafd7a-dae7-44af-9bfa-8b201073baf9
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|29701641
```

**A night at main (cron's command, by hand)** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-restore-check-db-1 Running 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-af030fdc4f07 Creating 
 Container birka-restore-check-ops-run-af030fdc4f07 Created 
{"started_at": "2026-12-10T18:27:23.067700+00:00", "ok": true, "problems": [], "archive": "birka-20261210T182723Z.dump.age", "bytes": 361145, "rows": 94, "drill": {"ok": true, "restore_seconds": 0.185, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-10T18:27:23.528132+00:00"}
{
  "started_at": "2026-12-10T18:27:23.067700+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261210T182723Z.dump.age",
  "bytes": 361145,
  "rows": 94,
  "drill": {
    "ok": true,
    "restore_seconds": 0.185,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-10T18:27:23.528132+00:00"
}
```

**Her second phone lost: signed out** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-9b83bf5bb605 Creating 
 Container birka-restore-check-api-run-9b83bf5bb605 Created 
2026-12-10 18:27:26 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=29701646 user_id=30aafd7a-dae7-44af-9bfa-8b201073baf9
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|29701646
```

**Her third phone lost too: signed out** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-83b4bf0fb45c Creating 
 Container birka-restore-check-api-run-83b4bf0fb45c Created 
2026-12-10 18:27:29 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=29701649 user_id=30aafd7a-dae7-44af-9bfa-8b201073baf9
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|29701649
```

Her number after each sign-out on main: 29701641, 29701646, 29701649. Her phones answer {'1': 401, '2': 401, '3': 401, '4': 200}.

- held: on main each sign-out raises her number to the clock's seconds, each above the last; the three lost phones refused, the fourth works

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
3 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds the update's backup birka-20261210T182705Z and main's night birka-20261210T182723Z

# Case A. Going back whole on the same server to main's night birka-20261210T182723Z, at main's code; step 8 as printed now: one sign-out made again for each person a line names

- held: restoring for real's steps 1-2: `birka-20261210T182723Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

- held: the block has its two `# here` lines (3 parts)

**The block to its first `# here`** — held (exit 0, 4.0 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka checkout 2e5978d   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 exporting manifest list sha256:7b2ac48125e9798a163e552caa3d3c2c51c7e0046a35bc5694c3ab71073df25b done
#16 naming to docker.io/library/birka-restore-check-ops:latest done
#16 unpacking to docker.io/library/birka-restore-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-restore-check-ops Built 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-backup-watch-1 Stopping 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-api-1 Stopped
```

**Here, while the database can still be read: step 8's query, with the night's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-10 18:27:23+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-10 18:27:26.47826+00|people.signed_out||{"session_epoch": 29701646, "telegram_user_id": 700000407}
2026-12-10 18:27:29.433015+00|people.signed_out||{"session_epoch": 29701649, "telegram_user_id": 700000407}
```

- held: step 8 lists two `people.signed_out` lines for Ніна since the night, each naming her number after it: [29701646, 29701649]

**The block to its second `# here`: the database removed, restored, its rights** — held (exit 0, 7.0 s)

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
 Container birka-restore-check-ops-run-85a16bb321e7 Creating 
 Container birka-restore-check-ops-run-85a16bb321e7 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|29701641
```

**Here, before the API starts: step 8's people: Ніна signed out once, as step 8 now says** — held (exit 0, 1.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-7728e4c8afba Creating 
 Container birka-restore-check-api-run-7728e4c8afba Created 
2026-12-10 18:27:41 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=29701661 user_id=30aafd7a-dae7-44af-9bfa-8b201073baf9
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-0cd5f5aa6a5c Creating 
 Container birka-restore-check-api-run-0cd5f5aa6a5c Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000407  Ніна  [Репетиція]
    SELLER   MAIN
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|29701661
```

**The block's end: start, readiness** — held (exit 0, 2.8 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready
```

```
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
2e5978d
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `2e5978d` on schema `0041`

Her number: the night's 29701641 on the restored database; 29701661 after the one sign-out. Her phones answer {'1': 401, '2': 401, '3': 401, '4': 401}; a new sign-in 200.

- held: case A: one sign-out made again ends every phone signed in before it, those since the night too; she signs in again at once

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

**On the restored server her fourth phone is found lost after all: signed out (on main)** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-37a75bfd925e Creating 
 Container birka-restore-check-api-run-37a75bfd925e Created 
2026-12-10 18:27:48 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=29701668 user_id=30aafd7a-dae7-44af-9bfa-8b201073baf9
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|29701668
```

- held: her fifth phone refused, she holds a sixth

# Case B. Going back whole on the same server to the update's backup birka-20261210T182705Z, at `55ab96c`'s code; step 8 as printed now for a release from before 2026-12-10: each line made again, one by one

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
4 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's steps 1-2: `birka-20261210T182705Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**The block to its first `# here`** — held (exit 0, 5.0 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka checkout 55ab96c   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-sign-out-after-restore-1210/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 exporting manifest list sha256:3f8e11930920cffea2414c652627da68a8f412e68ed8d714bcb641db726428d4 done
#16 naming to docker.io/library/birka-restore-check-ops:latest done
#16 unpacking to docker.io/library/birka-restore-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-restore-check-ops Built 
 Container birka-restore-check-backup-watch-1 Stopping 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-api-1 Stopped
```

**Here: step 8's query, with the update's backup's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-10 18:27:05+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-10 18:27:21.319607+00|people.signed_out||{"session_epoch": 29701641, "telegram_user_id": 700000407}
2026-12-10 18:27:41.793013+00|people.signed_out||{"session_epoch": 29701661, "telegram_user_id": 700000407}
2026-12-10 18:27:48.859005+00|people.signed_out||{"session_epoch": 29701668, "telegram_user_id": 700000407}
```

Step 8's `people.signed_out` lines since the update's backup name the numbers [29701641, 29701661, 29701668].

**The block to its second `# here`: the database removed, restored, its rights** — held (exit 0, 6.9 s)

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
 Container birka-restore-check-ops-run-17865bc66ba4 Creating 
 Container birka-restore-check-ops-run-17865bc66ba4 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|0
```

**Here, before the API starts: each `people.signed_out` line made again, one by one (3), with `55ab96c`'s `scripts.people`** — held (exit 0, 3.4 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-550eaa69cdc6 Creating 
 Container birka-restore-check-api-run-550eaa69cdc6 Created 
2026-12-10 18:28:02 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=30aafd7a-dae7-44af-9bfa-8b201073baf9
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-428b92aa9697 Creating 
 Container birka-restore-check-api-run-428b92aa9697 Created 
2026-12-10 18:28:03 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=2 user_id=30aafd7a-dae7-44af-9bfa-8b201073baf9
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-7e8a4a31236e Creating 
 Container birka-restore-check-api-run-7e8a4a31236e Created 
2026-12-10 18:28:03 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=3 user_id=30aafd7a-dae7-44af-9bfa-8b201073baf9
signed out: 700000407, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-35f92c35beed Creating 
 Container birka-restore-check-api-run-35f92c35beed Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000407  Ніна  [Репетиція]
    SELLER   MAIN
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|3
```

**The block's end: start, readiness** — held (exit 0, 2.9 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready
```

```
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
55ab96c
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `55ab96c` on schema `0041`

Her number: 0 on the restored database; 3 after the 3 sign-outs made again. Her phones answer {'1': 401, '2': 200, '3': 200, '4': 200, '5': 200, '6': 200} (1-5 lost, 6 hers).

- DID NOT HOLD: case B: on the old release, each line made again ends every lost phone

> **Finding:** case B: on the old release, each line made again ends every lost phone


**Lost phones that still work: ['2', '3', '4', '5'].** Each signed in after a sign-out made on main, so its sign-in carries a number of the clock's seconds (above 20000000); `55ab96c`'s sign-out raises the restored number by one, to 3.

## What reaches them on the old release (an observation, not a runbook step)

**Her number raised in `psql` as main's code raises it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
UPDATE app_user SET session_epoch = greatest(session_epoch + 1, floor(extract(epoch FROM now() - timestamptz '2026-01-01 00:00:00+00'))::int) WHERE telegram_user_id = 700000407 RETURNING session_epoch;
SQL
```

```
29701688
UPDATE 1
```

Her phones answer {'1': 401, '2': 401, '3': 401, '4': 401, '5': 401, '6': 401}; a new sign-in 200.

- held: raised to the clock's seconds, every phone of hers is refused, and she signs in again on the old release

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-restore-check-caddy-1 Stopped 
 Container birka-restore-check-caddy-1 Removing 
 Container birka-restore-check-caddy-1 Removed 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-web-1 Stopping 
 Container birka-restore-check-web-1 Stopped 
 Container birka-restore-check-web-1 Removing 
 Container birka-restore-check-web-1 Removed 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-backup-watch-1 Removing 
 Container birka-restore-check-backup-watch-1 Removed 
 Container birka-restore-check-api-1 Stopped 
 Container birka-restore-check-api-1 Removing 
 Container birka-restore-check-api-1 Removed 
 Container birka-restore-check-db-1 Stopping 
 Container birka-restore-check-db-1 Stopped 
 Container birka-restore-check-db-1 Removing 
 Container birka-restore-check-db-1 Removed 
 Volume birka-restore-check_web_dist Removing 
 Volume birka-restore-check_caddy_data Removing 
 Volume birka-restore-check_caddy_config Removing 
 Network birka-restore-check_default Removing 
 Network birka-restore-check_edge Removing 
 Volume birka-restore-check_db_data Removing 
 Volume birka-restore-check_web_dist Removed 
 Volume birka-restore-check_caddy_data Removed 
 Volume birka-restore-check_caddy_config Removed 
 Volume birka-restore-check_db_data Removed 
 Network birka-restore-check_default Removed 
 Network birka-restore-check_edge Removed
```

This project's images removed: ['birka-restore-check-api', 'birka-restore-check-backup-watch', 'birka-restore-check-ops', 'birka-restore-check-web']

## Findings

- case B: on the old release, each line made again ends every lost phone
