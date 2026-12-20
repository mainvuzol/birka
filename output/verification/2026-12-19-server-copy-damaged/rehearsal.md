# Rehearsal: a night's archive damaged on the server after its night

Main, `6976f6b`; started 2026-12-19 16:00:20 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. The owner's computer is a folder on this Mac; `age` runs in the ops image. The damage (staging): 4 KiB in the middle of an archive zeroed on the server's disk, as a disk fault would.

# Part 1. Installed at main, `6976f6b`; a night, collected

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

**Install step 3, the images, at `6976f6b`** — held (exit 0, 7.1 s)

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

**Install step 4 and 8's directory, at `6976f6b`** — held (exit 0, 10.8 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.5 s)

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
2026-12-19 14:00:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=4f706356-4b69-4247-9d58-5a7032b052f1 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-6ee47ecfd1b8 Creating 
 Container birka-kept-check-api-run-6ee47ecfd1b8 Created 
2026-12-19 14:00:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=0a2f7fac-1d92-48b2-9132-11838be8cf14 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-a1d1c6160a61 Creating 
 Container birka-kept-check-api-run-a1d1c6160a61 Created 
2026-12-19 14:00:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=3dabf520-ed11-4fd3-a2a5-f784dd2e495b role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-7a18f4ca3fe7 Creating 
 Container birka-kept-check-api-run-7a18f4ca3fe7 Created 
2026-12-19 14:00:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=226f4397-3255-4696-8283-dd34d6670c2a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-da98343657c2 Creating 
 Container birka-kept-check-api-run-da98343657c2 Created 
2026-12-19 14:00:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=8ce5724f-ed2c-499c-aab3-7c648a8ffeb8 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-347cd9cdc4da Creating 
 Container birka-kept-check-api-run-347cd9cdc4da Created 
2026-12-19 14:00:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=7ca81342-81e2-43b5-91d6-4cba292ce24c role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-5ffa141c9ca5 Creating 
 Container birka-kept-check-api-run-5ffa141c9ca5 Created 
2026-12-19 14:00:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=2ce983bc-ca2f-4ab4-8666-9d199fe656aa role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-803d76aee07e Creating 
 Container birka-kept-check-api-run-803d76aee07e Created 
2026-12-19 14:00:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=513927f7-0454-4765-a4cd-65d520c09c7c role=SELLER
granted: 700000434 is SELLER in SECOND
```

**A night (cron's command, by hand)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-b68fb4cf460f Creating 
 Container birka-kept-check-ops-run-b68fb4cf460f Created 
{"started_at": "2026-12-19T14:00:51.648740+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140051Z.dump.age", "bytes": 362588, "rows": 123, "drill": {"ok": true, "restore_seconds": 0.2, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:00:52.182924+00:00"}
{
  "started_at": "2026-12-19T14:00:51.648740+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140051Z.dump.age",
  "bytes": 362588,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.2,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:00:52.182924+00:00"
}
```

**The owner's computer collects `birka-20261219T140051Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups sh infra/pull-backups.sh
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
6976f6b
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `6976f6b`; `birka-20261219T140051Z` collected, whole

# Part 2 (S1). `birka-20261219T140051Z`'s archive damaged on the server, the owner's computer having it

**On the server: the night's files, its archive's sum and the one its manifest recorded** — held (exit 0, 0.0 s)

```sh
ls -l backups/birka-20261219T140051Z.*; shasum -a 256 backups/birka-20261219T140051Z.dump.age; grep encrypted_sha256 backups/birka-20261219T140051Z.json
```

```
-rw-r--r--  1 <user>  staff    1430 Dec 19 16:00 backups/birka-20261219T140051Z.drill.json
-rw-r--r--@ 1 <user>  staff  362588 Dec 19 16:00 backups/birka-20261219T140051Z.dump.age
-rw-r--r--  1 <user>  staff    7908 Dec 19 16:00 backups/birka-20261219T140051Z.json
7166075c5128667c76226bb8bc0e48102c86d8d6a181c28250aaf7d26b0954fd  backups/birka-20261219T140051Z.dump.age
  "encrypted_sha256": "9554870d0dd7852b9fdd470721ffd91355a6a27f052e87092ba574d3adeafb27",
```

**The collector, the server's copy damaged** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's steps 1-2: `birka-20261219T140051Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

- held: the owner's copy stays whole and opens; the collector says nothing of the server's: it never fetches a night it has

# Part 3 (S2). The next night's archive damaged on the server before the owner's computer collects it; the runbook's recipe

**The next night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-fa7b8f44f728 Creating 
 Container birka-kept-check-ops-run-fa7b8f44f728 Created 
{"started_at": "2026-12-19T14:00:54.532530+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140054Z.dump.age", "bytes": 362703, "rows": 124, "drill": {"ok": true, "restore_seconds": 0.19, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:00:54.993688+00:00"}
{
  "started_at": "2026-12-19T14:00:54.532530+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140054Z.dump.age",
  "bytes": 362703,
  "rows": 124,
  "drill": {
    "ok": true,
    "restore_seconds": 0.19,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:00:54.993688+00:00"
}
```

**The owner's computer collects `birka-20261219T140054Z`** — exit 1

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 1 damaged or missing
0 nights older than 3 months deleted here
DAMAGED OR MISSING: ~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups/birka-20261219T140054Z.dump.age
```

**The recipe, 1: `birka-20261219T140054Z`'s files deleted here, run again** — exit 1

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 1 damaged or missing
0 nights older than 3 months deleted here
DAMAGED OR MISSING: ~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups/birka-20261219T140054Z.dump.age
```

**The recipe, 2: `birka-20261219T140054Z`'s files deleted here, run again** — exit 1

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 1 damaged or missing
0 nights older than 3 months deleted here
DAMAGED OR MISSING: ~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups/birka-20261219T140054Z.dump.age
```

- held: it arrives damaged and is said (exit 1); the recipe fetches the same damaged file each time, and the line comes back: exits [1, 1]

Restoring for real meanwhile: step 1 picks `birka-20261219T140054Z` (its drill `"ok": true` here); step 2: `age` exits 1: `age: error: failed to decrypt and authenticate payload chunk
age: report unexpected or unhelpful errors at https://filippo.io/age/report`

- held: restoring for real's steps 1-2: `birka-20261219T140051Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

- held: step 1 picks the damaged night; step 2 refuses it with the runbook's words; the night before, `birka-20261219T140051Z`, opens, as step 2 says

**The night after (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-d5b90338d7aa Creating 
 Container birka-kept-check-ops-run-d5b90338d7aa Created 
{"started_at": "2026-12-19T14:00:57.392866+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140057Z.dump.age", "bytes": 362758, "rows": 125, "drill": {"ok": true, "restore_seconds": 0.207, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:00:57.880042+00:00"}
{
  "started_at": "2026-12-19T14:00:57.392866+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140057Z.dump.age",
  "bytes": 362758,
  "rows": 125,
  "drill": {
    "ok": true,
    "restore_seconds": 0.207,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:00:57.880042+00:00"
}
```

**The owner's computer collects `birka-20261219T140057Z`** — exit 1

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 1 damaged or missing
0 nights older than 3 months deleted here
DAMAGED OR MISSING: ~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups/birka-20261219T140054Z.dump.age
```

- held: the next night arrives whole, and every run still fails on `birka-20261219T140054Z` (exit 1) while the server keeps its damaged copy

**The administrator deletes `birka-20261219T140054Z`'s files on the server** — held (exit 0, 0.0 s)

```sh
ls backups/birka-20261219T140054Z.*
rm backups/birka-20261219T140054Z.*
```

```
backups/birka-20261219T140054Z.drill.json
backups/birka-20261219T140054Z.dump.age
backups/birka-20261219T140054Z.json
```

**`birka-20261219T140054Z`'s files deleted here too, run again** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**The next night, after it (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-ef48f7d00608 Creating 
 Container birka-kept-check-ops-run-ef48f7d00608 Created 
{"started_at": "2026-12-19T14:00:59.896491+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140059Z.dump.age", "bytes": 362807, "rows": 126, "drill": {"ok": true, "restore_seconds": 0.199, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:01:00.376542+00:00"}
{
  "started_at": "2026-12-19T14:00:59.896491+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140059Z.dump.age",
  "bytes": 362807,
  "rows": 126,
  "drill": {
    "ok": true,
    "restore_seconds": 0.199,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:01:00.376542+00:00"
}
```

**The owner's computer collects `birka-20261219T140059Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-server-copy-damaged-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
3 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**On the server: the last night, the files** — held (exit 0, 0.0 s)

```sh
cat backups/last-run.json; echo; ls backups
```

```
  "finished_at": "2026-12-19T14:01:00.376542+00:00"
}
birka-20261219T140051Z.drill.json
birka-20261219T140051Z.dump.age
birka-20261219T140051Z.json
birka-20261219T140057Z.drill.json
birka-20261219T140057Z.dump.age
birka-20261219T140057Z.json
birka-20261219T140059Z.drill.json
birka-20261219T140059Z.dump.age
birka-20261219T140059Z.json
last-run.json
```

- held: with its files deleted on the server and here, the runs are clean (exits 0, 0); `birka-20261219T140054Z` is gone from both; the nights before and after it are whole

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_outside Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
