# Rehearsal: a copy damaged or missing on the owner's computer, and nights encrypted to a key the owner no longer has

Main, `d9877b7`; started 2026-12-19 14:11:02 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. The owner's computer is a folder on this Mac; `age` runs in the ops image.

# Part 1. Installed at main, `d9877b7`; a night, collected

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

**Install step 3, the images, at `d9877b7`** — held (exit 0, 1.5 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.0s done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `d9877b7`** — held (exit 0, 10.4 s)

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
2026-12-19 12:11:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=99a0b53e-b8ff-4ddb-94d6-0d803bd89d95 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-0db00c48f501 Creating 
 Container birka-kept-check-api-run-0db00c48f501 Created 
2026-12-19 12:11:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=3c05a82a-a5fb-4603-8ffd-0db1788f25c2 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-a082e3da3172 Creating 
 Container birka-kept-check-api-run-a082e3da3172 Created 
2026-12-19 12:11:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=edb9fc22-a80c-4739-88fa-85a21d095ced role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-6382f8f2e1ba Creating 
 Container birka-kept-check-api-run-6382f8f2e1ba Created 
2026-12-19 12:11:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=44157038-448e-489c-b327-0fda825b2636 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-8abe2c9d51b5 Creating 
 Container birka-kept-check-api-run-8abe2c9d51b5 Created 
2026-12-19 12:11:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=a2328ad7-4369-49e7-9118-d43aa2daefe0 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-c98f77b90b36 Creating 
 Container birka-kept-check-api-run-c98f77b90b36 Created 
2026-12-19 12:11:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=72aa7f3e-8ce8-4451-9624-8c1d597ace9f role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-baeb651f7241 Creating 
 Container birka-kept-check-api-run-baeb651f7241 Created 
2026-12-19 12:11:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=5afcb335-09de-4838-9cd2-12f526de218b role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-ef3145a4b106 Creating 
 Container birka-kept-check-api-run-ef3145a4b106 Created 
2026-12-19 12:11:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=3acde979-794a-4c26-8158-c55bae45f08f role=SELLER
granted: 700000434 is SELLER in SECOND
```

**A night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-7cbf5a06c474 Creating 
 Container birka-kept-check-ops-run-7cbf5a06c474 Created 
{"started_at": "2026-12-19T12:11:26.342481+00:00", "ok": true, "problems": [], "archive": "birka-20261219T121126Z.dump.age", "bytes": 362593, "rows": 123, "drill": {"ok": true, "restore_seconds": 0.192, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T12:11:26.849326+00:00"}
{
  "started_at": "2026-12-19T12:11:26.342481+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T121126Z.dump.age",
  "bytes": 362593,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.192,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T12:11:26.849326+00:00"
}
```

**The owner's computer collects `birka-20261219T121126Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
d9877b7
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `d9877b7`; `birka-20261219T121126Z` collected, whole

# Part 2 (C1). `birka-20261219T121126Z`'s copy damaged on the owner's computer (staging: 4 KiB of it zeroed); the collector run twice; then the runbook's line

**The collector, run 1 after the damage** — exit 1

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
0 encrypted backups here are whole; 1 damaged or missing
0 nights older than 3 months deleted here
DAMAGED OR MISSING: ~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups/birka-20261219T121126Z.dump.age
```

**The collector, run 2 after the damage** — exit 1

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
0 encrypted backups here are whole; 1 damaged or missing
0 nights older than 3 months deleted here
DAMAGED OR MISSING: ~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups/birka-20261219T121126Z.dump.age
```

- held: each run says `DAMAGED OR MISSING` of it and exits [1, 1]: it is not collected again on its own

As the runbook says: «Delete that night's files here (`birka-<time>.*`) and run again»: ['birka-20261219T121126Z.drill.json', 'birka-20261219T121126Z.dump.age', 'birka-20261219T121126Z.json']

**The collector, run again** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: collected again, whole (exit 0)

- held: restoring for real's steps 1-2: `birka-20261219T121126Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

# Part 3 (C1). `birka-20261219T121126Z`'s archive missing on the owner's computer, its manifest and drill report there; then another night missing here and gone from the server

**The collector, `birka-20261219T121126Z.dump.age` missing here** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: a copy missing here is collected again on its own while the server has it: exit 0, nothing said of it

**Another night (cron's command, by hand)** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-06d9e7bd4178 Creating 
 Container birka-kept-check-ops-run-06d9e7bd4178 Created 
{"started_at": "2026-12-19T12:11:29.319389+00:00", "ok": true, "problems": [], "archive": "birka-20261219T121129Z.dump.age", "bytes": 362708, "rows": 124, "drill": {"ok": true, "restore_seconds": 0.187, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T12:11:29.772142+00:00"}
{
  "started_at": "2026-12-19T12:11:29.319389+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T121129Z.dump.age",
  "bytes": 362708,
  "rows": 124,
  "drill": {
    "ok": true,
    "restore_seconds": 0.187,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T12:11:29.772142+00:00"
}
```

**The owner's computer collects `birka-20261219T121129Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**Staging: `birka-20261219T121129Z` gone from the server, all its files, as its prune deletes a night** — held (exit 0, 0.0 s)

```sh
rm backups/birka-20261219T121129Z.*
```

```

```

**The collector, `birka-20261219T121129Z.dump.age` missing here and on the server, run 1** — exit 1

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 1 damaged or missing
0 nights older than 3 months deleted here
DAMAGED OR MISSING: ~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups/birka-20261219T121129Z.dump.age
```

**The collector, `birka-20261219T121129Z.dump.age` missing here and on the server, run 2** — exit 1

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 1 damaged or missing
0 nights older than 3 months deleted here
DAMAGED OR MISSING: ~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups/birka-20261219T121129Z.dump.age
```

**The runbook's line: `birka-20261219T121129Z`'s files deleted here, run again** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: missing here and on the server, each run says `DAMAGED OR MISSING` of it and exits [1, 1]; with its files here deleted the run is clean (exit 0) and the night is gone

# Part 4 (C2). The owner's key lost (staging: its file deleted); a new one made and put on the server, as setting up steps 1 and 2 say

Setting up step 1, `age-keygen -o birka-backup-key.txt`, on the owner's computer; step 2, the new public key as `BIRKA_BACKUP_AGE_RECIPIENTS` in `infra/.env` (a public key: not secret).

Restoring for real, step 1, before any night under the new key: `birka-20261219T121126Z` (its drill `"ok": true`). Step 2 with the key the owner has: `age` exits 1: `age: error: no identity matched any of the recipients
age: report unexpected or unhelpful errors at https://filippo.io/age/report`

- held: until a night under the new key, the newest night, its drill ok, cannot be opened: `age` says «no identity matched any of the recipients»

**Setting up step 2: the first night under the new key, by hand** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T12:11:32.550855+00:00"
}
```

**The owner's computer collects `birka-20261219T121132Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's step 1 now picks `birka-20261219T121132Z`

- held: restoring for real's steps 1-2: `birka-20261219T121132Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

The night before the new key, `birka-20261219T121126Z`, with the new key: `age` exits 1: `age: error: no identity matched any of the recipients
age: report unexpected or unhelpful errors at https://filippo.io/age/report`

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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
