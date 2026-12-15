# Rehearsal: the restore lines that moved on 2026-12-14, as printed

Main, `5e425f2`; started 2026-12-15 01:20:04 Kyiv. Compose project `birka-kept-check`, one server at a time, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets, the tests' fake bot token. Each server's shell has a home of its own. The copy line both runbooks print, its remote half run on the server: `umask 077 && cat > ~/birka.dump`.

# Part 1. Installed at main, `5e425f2`; Ганна Платна's debt; the night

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

**Install step 3, the images, at `5e425f2`** — held (exit 0, 9.2 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.0s done
#16 DONE 0.2s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `5e425f2`** — held (exit 0, 10.4 s)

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
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.6 s)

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
2026-12-14 23:20:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=853f555f-5046-40ae-b349-c347162f982a role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-9426dd28a9ad Creating 
 Container birka-kept-check-api-run-9426dd28a9ad Created 
2026-12-14 23:20:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=7017f957-6741-4188-8e25-09e9e41e5c93 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-62b6e4896a41 Creating 
 Container birka-kept-check-api-run-62b6e4896a41 Created 
2026-12-14 23:20:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=6bf2eff7-d739-4083-9aaf-6813f2cc27d5 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-b882f238d780 Creating 
 Container birka-kept-check-api-run-b882f238d780 Created 
2026-12-14 23:20:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=171963f0-051b-4b0f-a831-fabc91a29436 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-2c51f0285f4f Creating 
 Container birka-kept-check-api-run-2c51f0285f4f Created 
2026-12-14 23:20:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=55ff0101-603c-439f-8161-18add4b31da8 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-2c7730a020e2 Creating 
 Container birka-kept-check-api-run-2c7730a020e2 Created 
2026-12-14 23:20:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=bf70825f-62e6-4e43-812f-888f5219cf0d role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-f376e0e81b8e Creating 
 Container birka-kept-check-api-run-f376e0e81b8e Created 
2026-12-14 23:20:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=5db50665-7a72-4755-bafd-788e4095dfe7 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-a11bbc70d028 Creating 
 Container birka-kept-check-api-run-a11bbc70d028 Created 
2026-12-14 23:20:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=4e4e0892-040f-4b64-bbf1-babf06391283 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
b559238f-456a-403b-bc9a-856fdb25ff1d
```

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-d5d3401a809b Creating 
 Container birka-kept-check-ops-run-d5d3401a809b Created 
{"started_at": "2026-12-14T23:20:37.796764+00:00", "ok": true, "problems": [], "archive": "birka-20261214T232037Z.dump.age", "bytes": 375058, "rows": 206, "drill": {"ok": true, "restore_seconds": 0.198, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-14T23:20:38.323386+00:00"}
{
  "started_at": "2026-12-14T23:20:37.796764+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261214T232037Z.dump.age",
  "bytes": 375058,
  "rows": 206,
  "drill": {
    "ok": true,
    "restore_seconds": 0.198,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-14T23:20:38.323386+00:00"
}
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-moved-1215/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-moved-1215/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261214T232037Z: Ганна Платна owes 1 500

- held: after the night 300 paid: Ганна Платна owes 1200.00

# Part 2. Going back whole on the same server, by the server runbook's block

- held: restoring for real's steps 1-2: `birka-20261214T232037Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**The copy, from the owner's computer: the line's remote half** — held (exit 0, 0.0 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-copy-moved-1215/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

- held: the block has its two `# here` lines (3 parts) and restores from `~/birka.dump`

**Going back 3, the block to its first `# here`** — held (exit 0, 4.2 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-copy-moved-1215/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-copy-moved-1215/server/srv/birka checkout 5e425f2   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-copy-moved-1215/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 exporting manifest list sha256:583df29bc590c89c50bb0c2b3cf2f865e36b5af0cddaee43f86a2d51acab7789 done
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

At its first `# here`: nothing was erased or changed in access since the night; the queries are the earlier rehearsals' (2026-12-06), not repeated.

**The block, to its second `# here`: the database removed, restored from `~/birka.dump`, its rights** — held (exit 0, 7.0 s)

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
 Container birka-kept-check-ops-run-57f203bf01f0 Creating 
 Container birka-kept-check-ops-run-57f203bf01f0 Created 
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

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
5e425f2
0041_first_days_mark.py
0041_first_days_mark
```

- held: gone back: `5e425f2` runs; Ганна Платна owes 1500.00, the 300 lost with the night

**The owner's computer collects after going back** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-moved-1215/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-moved-1215/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: nothing plaintext in `backups/` (none) nor among what the owner's computer collects (none)

**«Delete `birka.dump`, here (`rm ~/birka.dump`)»** — held (exit 0, 0.0 s)

```sh
rm ~/birka.dump
```

```

```

- held: no `birka.dump` on the server nor on the owner's computer

- held: after going back 200 paid: Ганна Платна owes 1300.00

# Part 3. The server lost; restoring for real onto a new one, by the backup runbook's steps 3-6

**The old server is lost, its volumes too** — held (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-api-1 Stopping 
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
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_outside Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_outside Removed
```

Step 3: the code at the release the shop ran, the `.env` from the password manager in `infra/`.

- held: the backup runbook's step 3 prints the copy line; its step 4 restores from `~/birka.dump`

- held: restoring for real's steps 1-2: `birka-20261214T232037Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Step 3, the copy, from the owner's computer: the line's remote half** — held (exit 0, 0.0 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-copy-moved-1215/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

**Step 3: build, and the database alone** — held (exit 0, 7.1 s)

```sh
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-copy-moved-1215/new-server/srv/birka rev-parse --short HEAD)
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

**Step 4: the restore, from `~/birka.dump`** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
```

```

```

**Step 5: the schema and the app's role** — held (exit 0, 1.4 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
Container birka-kept-check-ops-run-84ba6911efc5 Creating 
 Container birka-kept-check-ops-run-84ba6911efc5 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-kept-check-ops-run-79ca25ad6daf Creating 
 Container birka-kept-check-ops-run-79ca25ad6daf Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Step 6: started (no people to make again)** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Volume birka-kept-check_caddy_config Creating 
 Volume birka-kept-check_web_dist Creating 
 Volume birka-kept-check_caddy_config Created 
 Volume birka-kept-check_caddy_data Created 
 Volume birka-kept-check_web_dist Created 
 Network birka-kept-check_edge Created 
 Container birka-kept-check-backup-watch-1 Creating 
 Container birka-kept-check-api-1 Creating 
 Network birka-kept-check_outside Created 
 Network birka-kept-check_default Created 
 Container birka-kept-check-web-1 Creating 
 Container birka-kept-check-backup-watch-1 Created 
 Container birka-kept-check-api-1 Created 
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
5e425f2
0041_first_days_mark.py
0041_first_days_mark
```

- held: restored: `5e425f2` runs; Ганна Платна owes 1500.00, the 200 lost with the old server

**The owner's computer collects from the new server** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-moved-1215/new-server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-moved-1215/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: nothing plaintext in `backups/` (none) nor among what the owner's computer collects (none)

**Step 6: «on the server (`rm ~/birka.dump`)»** — held (exit 0, 0.0 s)

```sh
rm ~/birka.dump
```

```

```

- held: no `birka.dump` on the new server nor on the owner's computer

**Removed** — ran (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-api-1 Stopping 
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
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_outside Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
