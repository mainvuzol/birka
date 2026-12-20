# Rehearsal: mistakes with the owner's key — the public key mistyped or someone else's on the server, the key file copied wrong

Main, `6976f6b`; started 2026-12-19 16:03:27 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. The owner's computer is a folder on this Mac; `age` runs in the ops image. Public keys are logged (not secret); no private key is.

# Part 1. Installed at main, `6976f6b`; a night, collected, opened with the owner's key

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

**Install step 3, the images, at `6976f6b`** — held (exit 0, 1.5 s)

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

**Install step 4 and 8's directory, at `6976f6b`** — held (exit 0, 10.3 s)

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
2026-12-19 14:03:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=5a7ac2af-a986-4fa2-84a1-055d2ab02e22 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b36dfd2984fa Creating 
 Container birka-kept-check-api-run-b36dfd2984fa Created 
2026-12-19 14:03:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=efb93794-19ec-41a7-b7db-95fa3c86b7ea role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-8f32a75cddf7 Creating 
 Container birka-kept-check-api-run-8f32a75cddf7 Created 
2026-12-19 14:03:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=76e66ec7-a54d-4358-8a23-b392da82d40e role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-7df9bc81c6e7 Creating 
 Container birka-kept-check-api-run-7df9bc81c6e7 Created 
2026-12-19 14:03:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=d2da8673-7483-45f7-a385-c4b2c5f5a13f role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-79f37bd93b6e Creating 
 Container birka-kept-check-api-run-79f37bd93b6e Created 
2026-12-19 14:03:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=fa42613f-4a66-401c-a664-14d8409f2100 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-c44084c1467b Creating 
 Container birka-kept-check-api-run-c44084c1467b Created 
2026-12-19 14:03:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=5a067bee-1a5d-46de-852b-971753fe6a84 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-f4ea85aba0a3 Creating 
 Container birka-kept-check-api-run-f4ea85aba0a3 Created 
2026-12-19 14:03:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=cebb038d-230a-47fe-9d5b-b3e647805eb9 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-815903acd128 Creating 
 Container birka-kept-check-api-run-815903acd128 Created 
2026-12-19 14:03:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=8d21ff23-826f-4281-bd34-463ecddeaa17 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**A night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-8e0486add501 Creating 
 Container birka-kept-check-ops-run-8e0486add501 Created 
{"started_at": "2026-12-19T14:03:51.598097+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140351Z.dump.age", "bytes": 362577, "rows": 123, "drill": {"ok": true, "restore_seconds": 0.184, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:03:52.089533+00:00"}
the night exited 0
{
  "started_at": "2026-12-19T14:03:51.598097+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140351Z.dump.age",
  "bytes": 362577,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.184,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:03:52.089533+00:00"
}
```

**The owner's computer collects `birka-20261219T140351Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's steps 1-2: `birka-20261219T140351Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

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

- held: the API runs `6976f6b`; `birka-20261219T140351Z` held and opens with the owner's key (`age1dgwrqjzh…`)

# Part 2 (K1). The public key mistyped in `.env`: first a character short, then a character changed

`.env`: `BIRKA_BACKUP_AGE_RECIPIENTS=age1dgwrqjzhqmvgk3avxc52azluxvrcj68wefqh2xsmj6hkqm7rxuysrn0hl` (a character short).

**The night, the key a character short** — held (exit 0, 1.7 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-bf16e49cc337 Creating 
 Container birka-kept-check-ops-run-bf16e49cc337 Created 
Not an age public key: age1dgwrqjzh…
the night exited 2
{
  "started_at": "2026-12-19T14:03:51.598097+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140351Z.dump.age",
  "bytes": 362577,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.184,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:03:52.089533+00:00"
}
```

**What the watcher says («Резервні копії»'s status)** — held (exit 0, 1.9 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-fb8a67e5eea4 Creating 
 Container birka-kept-check-backup-watch-run-fb8a67e5eea4 Created 
{"state": "OK", "checked_at": "2026-12-19T14:03:56.099763+00:00", "latest": {"finished_at": "2026-12-19T14:03:52.089533+00:00", "ok": true, "archive": "birka-20261219T140351Z.dump.age", "problems": []}}
```

- held: the night refuses the key before it starts (exit 2): nothing written, `last-run.json` still the night before's; the watcher's status is the night before's

`.env`: `BIRKA_BACKUP_AGE_RECIPIENTS=age1dgwrqjzhqmvgk3avxc52azluxvrcj68wefqh2xsmj6hkqm7rxuysrn0hll` (its last character changed: a key's shape, not its checksum).

**The night, a character of the key changed** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-af81d7448ee3 Creating 
 Container birka-kept-check-ops-run-af81d7448ee3 Created 
{"started_at": "2026-12-19T14:03:57.913725+00:00", "ok": false, "problems": [{"step": "encrypt", "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age1dgwrqjzhqmvgk3avxc52azluxvrcj68wefqh2xsmj6hkqm7rxuysrn0hll\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"}], "archive": "birka-20261219T140357Z.dump", "bytes": 362413, "rows": 124, "drill": {"ok": true, "restore_seconds": 0.186, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:03:58.359853+00:00"}
the night exited 1
{
  "started_at": "2026-12-19T14:03:57.913725+00:00",
  "ok": false,
  "problems": [
    {
      "step": "encrypt",
      "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age1dgwrqjzhqmvgk3avxc52azluxvrcj68wefqh2xsmj6hkqm7rxuysrn0hll\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"
    }
  ],
  "archive": "birka-20261219T140357Z.dump",
  "bytes": 362413,
  "rows": 124,
  "drill": {
    "ok": true,
    "restore_seconds": 0.186,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:03:58.359853+00:00"
}
```

**What it left on the server's disk** — held (exit 0, 0.0 s)

```sh
ls -l backups/birka-20261219T140357Z*
```

```
-rw-r--r--  1 <user>  staff    1434 Dec 19 16:03 backups/birka-20261219T140357Z.drill.json
-rw-------@ 1 <user>  staff  362413 Dec 19 16:03 backups/birka-20261219T140357Z.dump
-rw-r--r--  1 <user>  staff    7639 Dec 19 16:03 backups/birka-20261219T140357Z.json
```

**The owner's computer runs its collector** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**The watcher's next look (started again)** — ran (exit 0, 20.5 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-19T14:03:58.780933Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-19T14:04:00.369647Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-19T14:04:00.435150Z"}
backup-watch-1  | {"logger": "__main__", "queued": 1, "sent": 0, "event": "backup_watch.told", "level": "info", "timestamp": "2026-12-19T14:04:00.705949Z"}
```

**What the watcher says («Резервні копії»'s status)** — DID NOT HOLD (exit 1, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-27763eaff49a Creating 
 Container birka-kept-check-backup-watch-run-27763eaff49a Created 
{"state": "FAILED", "checked_at": "2026-12-19T14:04:20.708139+00:00", "latest": {"finished_at": "2026-12-19T14:03:58.359853+00:00", "ok": false, "archive": "birka-20261219T140357Z.dump", "problems": [{"step": "encrypt", "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age1dgwrqjzhqmvgk3avxc52azluxvrcj68wefqh2xsmj6hkqm7rxuysrn0hll\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"}]}}
```

> **Finding:** the rehearsal stopped: RuntimeError("What the watcher says («Резервні копії»'s status) exited 1")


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
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_outside Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError("What the watcher says («Резервні копії»'s status) exited 1")
