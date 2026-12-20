# Rehearsal: mistakes with the owner's key — the public key mistyped or someone else's on the server, the key file copied wrong

Main, `6976f6b`; started 2026-12-19 16:02:24 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. The owner's computer is a folder on this Mac; `age` runs in the ops image. Public keys are logged (not secret); no private key is.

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

**Install step 3, the images, at `6976f6b`** — held (exit 0, 1.6 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.1s done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `6976f6b`** — held (exit 0, 10.4 s)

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
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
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
2026-12-19 14:02:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=e56bd95a-30ba-47ce-9327-bba98b604333 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-87b11fc31d1d Creating 
 Container birka-kept-check-api-run-87b11fc31d1d Created 
2026-12-19 14:02:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=08fa3088-b4e9-47f8-8ef5-fa30438b2d16 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-c97b18aee749 Creating 
 Container birka-kept-check-api-run-c97b18aee749 Created 
2026-12-19 14:02:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=b0d7ab5d-6f34-46ae-88b4-10cf55793e9e role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-afa37ab998be Creating 
 Container birka-kept-check-api-run-afa37ab998be Created 
2026-12-19 14:02:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=f32ca855-5310-4f46-b8ee-8e404d8b7312 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-d5f2f8c7adf0 Creating 
 Container birka-kept-check-api-run-d5f2f8c7adf0 Created 
2026-12-19 14:02:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=b280c7fe-5924-4540-a141-e2c7ed040428 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-8d60e5711483 Creating 
 Container birka-kept-check-api-run-8d60e5711483 Created 
2026-12-19 14:02:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=fea38014-e3ef-4585-ac72-00ddeff1cca9 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-478707074a40 Creating 
 Container birka-kept-check-api-run-478707074a40 Created 
2026-12-19 14:02:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=d3d2de5e-15bc-4d87-a845-6c4de268db74 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-28bec53ea5da Creating 
 Container birka-kept-check-api-run-28bec53ea5da Created 
2026-12-19 14:02:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=4884f04e-c80d-4c7c-ae07-72ed9425dae2 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**A night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops; echo "the night exited $?"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-5288a1ea9caa Creating 
 Container birka-kept-check-ops-run-5288a1ea9caa Created 
{"started_at": "2026-12-19T14:02:49.235539+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140249Z.dump.age", "bytes": 362597, "rows": 123, "drill": {"ok": true, "restore_seconds": 0.182, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:02:49.726615+00:00"}
the night exited 0
{
  "started_at": "2026-12-19T14:02:49.235539+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140249Z.dump.age",
  "bytes": 362597,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.182,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:02:49.726615+00:00"
}
```

**The owner's computer collects `birka-20261219T140249Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's steps 1-2: `birka-20261219T140249Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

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

- held: the API runs `6976f6b`; `birka-20261219T140249Z` held and opens with the owner's key (`age12rx6s2vf…`)

# Part 2 (K1). The public key mistyped in `.env`: first a character short, then a character changed

`.env`: `BIRKA_BACKUP_AGE_RECIPIENTS=age12rx6s2vfq4c0mddsa9m0hlnjal97cdzkwrwx4w3ztxe0qqrre9hsnrd3u` (a character short).

**The night, the key a character short** — DID NOT HOLD (exit 2, 1.7 s)

```sh
docker compose --profile ops run --rm ops; echo "the night exited $?"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-35c16df044eb Creating 
 Container birka-kept-check-ops-run-35c16df044eb Created 
Not an age public key: age12rx6s2vf…
```

> **Finding:** the rehearsal stopped: RuntimeError('The night, the key a character short exited 2')


**Removed** — ran (exit 0, 1.2 s)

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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('The night, the key a character short exited 2')
