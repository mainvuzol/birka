# Rehearsal: two keys, and a month's first night failed at encryption

Main, `b10b81d`, with the re-check of earlier copies applied; started 2026-12-20 21:48:51 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. The owner's computer is a folder on this Mac; `age` runs in the ops image. Public keys are logged (not secret); no private key is.

The change: `kept-recheck.patch` (sha256 a640afbc47913ff7…) applied on main `b10b81d` in a throwaway clone and committed there as `a584c16`; installed from it.

# Part 1. Installed at `a584c16`; a night with the owner's key, collected and opened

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

**Install step 3, the images, at `a584c16`** — held (exit 0, 7.2 s)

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

**Install step 4 and 8's directory, at `a584c16`** — held (exit 0, 10.4 s)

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
2026-12-20 19:49:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=dd5b89b2-7607-49b4-a704-96623e9cb90d role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-e5b8f2d032c9 Creating 
 Container birka-kept-check-api-run-e5b8f2d032c9 Created 
2026-12-20 19:49:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=781351bb-be69-4a37-99d4-0fb8db5787a1 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-66803ad0d40a Creating 
 Container birka-kept-check-api-run-66803ad0d40a Created 
2026-12-20 19:49:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=bdfca343-d280-4e87-b511-3057d5dfce3b role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-27146ab7cda1 Creating 
 Container birka-kept-check-api-run-27146ab7cda1 Created 
2026-12-20 19:49:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=65b85616-225b-47c2-a6df-77fb883fc3ed role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-9af79844178e Creating 
 Container birka-kept-check-api-run-9af79844178e Created 
2026-12-20 19:49:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=68ce116f-67db-492d-8159-ea5ccd739bb6 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-6e05f652d060 Creating 
 Container birka-kept-check-api-run-6e05f652d060 Created 
2026-12-20 19:49:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=13a5e3a0-00b2-4b4f-a223-72573abf0e62 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-ebdae451521f Creating 
 Container birka-kept-check-api-run-ebdae451521f Created 
2026-12-20 19:49:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=97efdd84-7c58-42df-83f1-1c9a52861585 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-5a6194eb9c3a Creating 
 Container birka-kept-check-api-run-5a6194eb9c3a Created 
2026-12-20 19:49:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=19db9d87-c437-48f8-b9f4-7a9ecd62ab97 role=SELLER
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
 Container birka-kept-check-ops-run-8f049d85d64f Creating 
 Container birka-kept-check-ops-run-8f049d85d64f Created 
{"started_at": "2026-12-20T19:49:23.351063+00:00", "ok": true, "problems": [], "archive": "birka-20261220T194923Z.dump.age", "bytes": 362602, "rows": 123, "drill": {"ok": true, "restore_seconds": 0.186, "failed": [], "dropped_leftovers": []}, "earlier_checked": 0, "pruned": [], "finished_at": "2026-12-20T19:49:23.866610+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T19:49:23.351063+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T194923Z.dump.age",
  "bytes": 362602,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.186,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 0,
  "pruned": [],
  "finished_at": "2026-12-20T19:49:23.866610+00:00"
}
```

**The owner's computer collects `birka-20261220T194923Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-two-keys-failed-month-1220/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-two-keys-failed-month-1220/owners-computer/birka-backups sh infra/pull-backups.sh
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
a584c16
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `a584c16`; `birka-20261220T194923Z` held and opens with the owner's key (`age1dhph09g7…`), its SHA-256 as its manifest says

# Part 2 (T1). Two public keys in `.env`: the owner's and «the administrator's»

`.env`, a comma: `BIRKA_BACKUP_AGE_RECIPIENTS=age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrud4,age1dk8p4fcjzhx6tl9sz2lzrnljcsude6g02e7fncfc20ajs7nvpv6swv9xg8`

**The night, two keys with a comma** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-d8c6cec4d4d4 Creating 
 Container birka-kept-check-ops-run-d8c6cec4d4d4 Created 
{"started_at": "2026-12-20T19:49:26.320275+00:00", "ok": true, "problems": [], "archive": "birka-20261220T194926Z.dump.age", "bytes": 362814, "rows": 124, "drill": {"ok": true, "restore_seconds": 0.189, "failed": [], "dropped_leftovers": []}, "earlier_checked": 1, "pruned": [], "finished_at": "2026-12-20T19:49:26.778895+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T19:49:26.320275+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T194926Z.dump.age",
  "bytes": 362814,
  "rows": 124,
  "drill": {
    "ok": true,
    "restore_seconds": 0.189,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 1,
  "pruned": [],
  "finished_at": "2026-12-20T19:49:26.778895+00:00"
}
```

**The owner's computer collects `birka-20261220T194926Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-two-keys-failed-month-1220/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-two-keys-failed-month-1220/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**The watcher's next look (started again)** — ran (exit 0, 20.5 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-20T19:49:27.236528Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-20T19:49:28.837709Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-20T19:49:28.900770Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 0, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-8550e27cb940 Creating 
 Container birka-kept-check-backup-watch-run-8550e27cb940 Created 
{"state": "OK", "checked_at": "2026-12-20T19:49:49.144364+00:00", "latest": {"finished_at": "2026-12-20T19:49:26.778895+00:00", "ok": true, "archive": "birka-20261220T194926Z.dump.age", "problems": []}}
```

`birka-20261220T194926Z` with `birka-backup-key.txt`: `age` exits 0; SHA-256 as its manifest says

`birka-20261220T194926Z` with `administrators-key.txt`: `age` exits 0; SHA-256 as its manifest says

a comma: {'held': True, 'recipients': ['age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrud4', 'age1dk8p4fcjzhx6tl9sz2lzrnljcsude6g02e7fncfc20ajs7nvpv6swv9xg8'], 'both open': True, 'night': 'birka-20261220T194926Z', 'code': 0, 'problems': [], 'state': 'OK', 'checked': 1}

`.env`, a space: `BIRKA_BACKUP_AGE_RECIPIENTS=age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrud4 age1dk8p4fcjzhx6tl9sz2lzrnljcsude6g02e7fncfc20ajs7nvpv6swv9xg8`

**The night, two keys with a space** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-4bd6f8d0e63a Creating 
 Container birka-kept-check-ops-run-4bd6f8d0e63a Created 
{"started_at": "2026-12-20T19:49:51.210391+00:00", "ok": true, "problems": [], "archive": "birka-20261220T194951Z.dump.age", "bytes": 362872, "rows": 125, "drill": {"ok": true, "restore_seconds": 0.184, "failed": [], "dropped_leftovers": []}, "earlier_checked": 2, "pruned": [], "finished_at": "2026-12-20T19:49:51.668229+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T19:49:51.210391+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T194951Z.dump.age",
  "bytes": 362872,
  "rows": 125,
  "drill": {
    "ok": true,
    "restore_seconds": 0.184,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 2,
  "pruned": [],
  "finished_at": "2026-12-20T19:49:51.668229+00:00"
}
```

**The owner's computer collects `birka-20261220T194951Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-two-keys-failed-month-1220/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-two-keys-failed-month-1220/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
3 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**The watcher's next look (started again)** — ran (exit 0, 20.5 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-20T19:49:52.143707Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-20T19:49:53.755021Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-20T19:49:53.818004Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 0, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-7ae4cb42d943 Creating 
 Container birka-kept-check-backup-watch-run-7ae4cb42d943 Created 
{"state": "OK", "checked_at": "2026-12-20T19:50:14.075707+00:00", "latest": {"finished_at": "2026-12-20T19:49:51.668229+00:00", "ok": true, "archive": "birka-20261220T194951Z.dump.age", "problems": []}}
```

`birka-20261220T194951Z` with `birka-backup-key.txt`: `age` exits 0; SHA-256 as its manifest says

`birka-20261220T194951Z` with `administrators-key.txt`: `age` exits 0; SHA-256 as its manifest says

a space: {'held': True, 'recipients': ['age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrud4', 'age1dk8p4fcjzhx6tl9sz2lzrnljcsude6g02e7fncfc20ajs7nvpv6swv9xg8'], 'both open': True, 'night': 'birka-20261220T194951Z', 'code': 0, 'problems': [], 'state': 'OK', 'checked': 2}

- held: T1: with two keys in `.env`, by a comma and by a space, each night held (the watcher `OK`), its manifest names both, and each key opens it alone: a comma: night `birka-20261220T194926Z`, exit 0, recipients ['age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrud4', 'age1dk8p4fcjzhx6tl9sz2lzrnljcsude6g02e7fncfc20ajs7nvpv6swv9xg8'], both open True; a space: night `birka-20261220T194951Z`, exit 0, recipients ['age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrud4', 'age1dk8p4fcjzhx6tl9sz2lzrnljcsude6g02e7fncfc20ajs7nvpv6swv9xg8'], both open True

# Part 3 (T2). A month's first night failed at encryption, its clock moved back (staging)

**A night to be moved back: failed** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-97d3e08dbeb3 Creating 
 Container birka-kept-check-ops-run-97d3e08dbeb3 Created 
{"started_at": "2026-12-20T19:50:16.150677+00:00", "ok": false, "problems": [{"step": "encrypt", "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrudk\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"}], "archive": "birka-20261220T195016Z.dump", "bytes": 362545, "rows": 126, "drill": {"ok": true, "restore_seconds": 0.181, "failed": [], "dropped_leftovers": []}, "earlier_checked": 3, "pruned": [], "finished_at": "2026-12-20T19:50:16.596196+00:00"}
the night exited 1
{
  "started_at": "2026-12-20T19:50:16.150677+00:00",
  "ok": false,
  "problems": [
    {
      "step": "encrypt",
      "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrudk\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"
    }
  ],
  "archive": "birka-20261220T195016Z.dump",
  "bytes": 362545,
  "rows": 126,
  "drill": {
    "ok": true,
    "restore_seconds": 0.181,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 3,
  "pruned": [],
  "finished_at": "2026-12-20T19:50:16.596196+00:00"
}
```

`birka-20261220T195016Z` (failed): exit 1, problems ['encrypt']

**A night to be moved back: sealed** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-aa3dc795754d Creating 
 Container birka-kept-check-ops-run-aa3dc795754d Created 
{"started_at": "2026-12-20T19:50:18.358919+00:00", "ok": true, "problems": [], "archive": "birka-20261220T195018Z.dump.age", "bytes": 363104, "rows": 127, "drill": {"ok": true, "restore_seconds": 0.184, "failed": [], "dropped_leftovers": []}, "earlier_checked": 4, "pruned": [], "finished_at": "2026-12-20T19:50:18.813108+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T19:50:18.358919+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T195018Z.dump.age",
  "bytes": 363104,
  "rows": 127,
  "drill": {
    "ok": true,
    "restore_seconds": 0.184,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 4,
  "pruned": [],
  "finished_at": "2026-12-20T19:50:18.813108+00:00"
}
```

`birka-20261220T195018Z` (sealed): exit 0, problems []

**A night to be moved back: failed lately** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-8cc71be6e7a9 Creating 
 Container birka-kept-check-ops-run-8cc71be6e7a9 Created 
{"started_at": "2026-12-20T19:50:20.583645+00:00", "ok": false, "problems": [{"step": "encrypt", "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrudk\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"}], "archive": "birka-20261220T195020Z.dump", "bytes": 362887, "rows": 128, "drill": {"ok": true, "restore_seconds": 0.182, "failed": [], "dropped_leftovers": []}, "earlier_checked": 5, "pruned": [], "finished_at": "2026-12-20T19:50:21.031716+00:00"}
the night exited 1
{
  "started_at": "2026-12-20T19:50:20.583645+00:00",
  "ok": false,
  "problems": [
    {
      "step": "encrypt",
      "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age1dhph09g7d57j2n3n7tmsn7yqv85vg574504zxj4nfl3m8h4uwe0swhrudk\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"
    }
  ],
  "archive": "birka-20261220T195020Z.dump",
  "bytes": 362887,
  "rows": 128,
  "drill": {
    "ok": true,
    "restore_seconds": 0.182,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 5,
  "pruned": [],
  "finished_at": "2026-12-20T19:50:21.031716+00:00"
}
```

`birka-20261220T195020Z` (failed lately): exit 1, problems ['encrypt']

**The server's backups, the three nights moved back** — held (exit 0, 0.0 s)

```sh
ls -l backups/ | grep birka-
```

```
-rw-r--r--@ 1 <user>  staff    1434 Dec 20 21:50 birka-20261101T010000Z.drill.json
-rw-------@ 1 <user>  staff  362545 Dec 20 21:50 birka-20261101T010000Z.dump
-rw-r--r--@ 1 <user>  staff    7639 Dec 20 21:50 birka-20261101T010000Z.json
-rw-r--r--@ 1 <user>  staff    1434 Dec 20 21:50 birka-20261102T010000Z.drill.json
-rw-r--r--@ 1 <user>  staff  363104 Dec 20 21:50 birka-20261102T010000Z.dump.age
-rw-r--r--@ 1 <user>  staff    7908 Dec 20 21:50 birka-20261102T010000Z.json
-rw-r--r--@ 1 <user>  staff    1434 Dec 20 21:50 birka-20261217T195021Z.drill.json
-rw-------@ 1 <user>  staff  362887 Dec 20 21:50 birka-20261217T195021Z.dump
-rw-r--r--@ 1 <user>  staff    7639 Dec 20 21:50 birka-20261217T195021Z.json
-rw-r--r--  1 <user>  staff    1434 Dec 20 21:49 birka-20261220T194923Z.drill.json
-rw-r--r--  1 <user>  staff  362602 Dec 20 21:49 birka-20261220T194923Z.dump.age
-rw-r--r--  1 <user>  staff    7908 Dec 20 21:49 birka-20261220T194923Z.json
-rw-r--r--  1 <user>  staff    1434 Dec 20 21:49 birka-20261220T194926Z.drill.json
-rw-r--r--  1 <user>  staff  362814 Dec 20 21:49 birka-20261220T194926Z.dump.age
-rw-r--r--  1 <user>  staff    7978 Dec 20 21:49 birka-20261220T194926Z.json
-rw-r--r--  1 <user>  staff    1434 Dec 20 21:49 birka-20261220T194951Z.drill.json
-rw-r--r--  1 <user>  staff  362872 Dec 20 21:49 birka-20261220T194951Z.dump.age
-rw-r--r--  1 <user>  staff    7978 Dec 20 21:49 birka-20261220T194951Z.json
```

**The next night, the owner's key** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-cc9ea29e6c13 Creating 
 Container birka-kept-check-ops-run-cc9ea29e6c13 Created 
{"started_at": "2026-12-20T19:50:22.842418+00:00", "ok": true, "problems": [], "archive": "birka-20261220T195022Z.dump.age", "bytes": 363235, "rows": 129, "drill": {"ok": true, "restore_seconds": 0.193, "failed": [], "dropped_leftovers": []}, "earlier_checked": 6, "pruned": ["birka-20261101T010000Z.drill.json", "birka-20261101T010000Z.dump", "birka-20261101T010000Z.json"], "finished_at": "2026-12-20T19:50:23.319816+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T19:50:22.842418+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T195022Z.dump.age",
  "bytes": 363235,
  "rows": 129,
  "drill": {
    "ok": true,
    "restore_seconds": 0.193,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 6,
  "pruned": [
    "birka-20261101T010000Z.drill.json",
    "birka-20261101T010000Z.dump",
    "birka-20261101T010000Z.json"
  ],
  "finished_at": "2026-12-20T19:50:23.319816+00:00"
}
```

**The watcher's next look (started again)** — ran (exit 0, 20.5 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-20T19:50:23.669696Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-20T19:50:25.254127Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-20T19:50:25.316550Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 0, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-6ef5249208c1 Creating 
 Container birka-kept-check-backup-watch-run-6ef5249208c1 Created 
{"state": "OK", "checked_at": "2026-12-20T19:50:45.606186+00:00", "latest": {"finished_at": "2026-12-20T19:50:23.319816+00:00", "ok": true, "archive": "birka-20261220T195022Z.dump.age", "problems": []}}
```

**The server's backups after it** — held (exit 0, 0.0 s)

```sh
ls -l backups/ | grep birka-
```

```
-rw-r--r--@ 1 <user>  staff    1434 Dec 20 21:50 birka-20261102T010000Z.drill.json
-rw-r--r--@ 1 <user>  staff  363104 Dec 20 21:50 birka-20261102T010000Z.dump.age
-rw-r--r--@ 1 <user>  staff    7908 Dec 20 21:50 birka-20261102T010000Z.json
-rw-r--r--@ 1 <user>  staff    1434 Dec 20 21:50 birka-20261217T195021Z.drill.json
-rw-------@ 1 <user>  staff  362887 Dec 20 21:50 birka-20261217T195021Z.dump
-rw-r--r--@ 1 <user>  staff    7639 Dec 20 21:50 birka-20261217T195021Z.json
-rw-r--r--  1 <user>  staff    1434 Dec 20 21:49 birka-20261220T194923Z.drill.json
-rw-r--r--  1 <user>  staff  362602 Dec 20 21:49 birka-20261220T194923Z.dump.age
-rw-r--r--  1 <user>  staff    7908 Dec 20 21:49 birka-20261220T194923Z.json
-rw-r--r--  1 <user>  staff    1434 Dec 20 21:49 birka-20261220T194926Z.drill.json
-rw-r--r--  1 <user>  staff  362814 Dec 20 21:49 birka-20261220T194926Z.dump.age
-rw-r--r--  1 <user>  staff    7978 Dec 20 21:49 birka-20261220T194926Z.json
-rw-r--r--  1 <user>  staff    1434 Dec 20 21:49 birka-20261220T194951Z.drill.json
-rw-r--r--  1 <user>  staff  362872 Dec 20 21:49 birka-20261220T194951Z.dump.age
-rw-r--r--  1 <user>  staff    7978 Dec 20 21:49 birka-20261220T194951Z.json
-rw-r--r--  1 <user>  staff    1434 Dec 20 21:50 birka-20261220T195022Z.drill.json
-rw-r--r--  1 <user>  staff  363235 Dec 20 21:50 birka-20261220T195022Z.dump.age
-rw-r--r--  1 <user>  staff    7908 Dec 20 21:50 birka-20261220T195022Z.json
```

The night's `pruned`: ['birka-20261101T010000Z.drill.json', 'birka-20261101T010000Z.dump', 'birka-20261101T010000Z.json']

Left of the nights moved back: {'failed': [], 'sealed': ['birka-20261102T010000Z.drill.json', 'birka-20261102T010000Z.dump.age', 'birka-20261102T010000Z.json'], 'failed lately': ['birka-20261217T195021Z.drill.json', 'birka-20261217T195021Z.dump', 'birka-20261217T195021Z.json']}

- held: T2: the next good night (exit 0, the watcher `OK`) deleted the month before's first night, failed at encryption, `birka-20261101T010000Z` (['birka-20261101T010000Z.drill.json', 'birka-20261101T010000Z.dump', 'birka-20261101T010000Z.json']); kept its second, encrypted, as the month's (`birka-20261102T010000Z`); and kept the one failed at encryption 3 days ago (`birka-20261217T195021Z`, its plaintext with it) for its 7 days; it read 6 earlier nights again, problems []

**Removed** — ran (exit 0, 1.2 s)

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
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_outside Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_outside Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
