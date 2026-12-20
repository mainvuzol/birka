# Rehearsal: mistakes with the owner's key — the public key mistyped or someone else's on the server, the key file copied wrong

Main, `6976f6b`; started 2026-12-19 16:05:31 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. The owner's computer is a folder on this Mac; `age` runs in the ops image. Public keys are logged (not secret); no private key is.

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
2026-12-19 14:05:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=eb6b440d-073f-49c2-abe7-1e209b3ef07e role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-6a6a3b874cad Creating 
 Container birka-kept-check-api-run-6a6a3b874cad Created 
2026-12-19 14:05:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=2d1c5dfe-b9f8-4721-a23b-fb4c79c1f422 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-4eeb18a45514 Creating 
 Container birka-kept-check-api-run-4eeb18a45514 Created 
2026-12-19 14:05:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=fb2809de-cadd-43d0-a8f6-9e65cccd6a9c role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-12df53eb2c33 Creating 
 Container birka-kept-check-api-run-12df53eb2c33 Created 
2026-12-19 14:05:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=f9294644-32b3-4cdf-9e5f-65c06edc8ccf role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-14eabe68a23e Creating 
 Container birka-kept-check-api-run-14eabe68a23e Created 
2026-12-19 14:05:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=4075bc9f-7816-4a4e-b6c2-94840da00401 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-353b0d8bc59f Creating 
 Container birka-kept-check-api-run-353b0d8bc59f Created 
2026-12-19 14:05:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=93bdb56c-7d8d-4a37-a1e1-a74dde14601a role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-8409e844e3c0 Creating 
 Container birka-kept-check-api-run-8409e844e3c0 Created 
2026-12-19 14:05:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=3addcf13-6a94-42df-adf9-dbdb351338b8 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-d90a2982941e Creating 
 Container birka-kept-check-api-run-d90a2982941e Created 
2026-12-19 14:05:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=d151acf4-92c1-4290-ba89-a1c85031d13d role=SELLER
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
 Container birka-kept-check-ops-run-71540da9882b Creating 
 Container birka-kept-check-ops-run-71540da9882b Created 
{"started_at": "2026-12-19T14:05:56.258395+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140556Z.dump.age", "bytes": 362602, "rows": 123, "drill": {"ok": true, "restore_seconds": 0.189, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:05:56.750429+00:00"}
the night exited 0
{
  "started_at": "2026-12-19T14:05:56.258395+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140556Z.dump.age",
  "bytes": 362602,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.189,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:05:56.750429+00:00"
}
```

**The owner's computer collects `birka-20261219T140556Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's steps 1-2: `birka-20261219T140556Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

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

- held: the API runs `6976f6b`; `birka-20261219T140556Z` held and opens with the owner's key (`age142z0wj56…`)

# Part 2 (K1). The public key mistyped in `.env`: first a character short, then a character changed

`.env`: `BIRKA_BACKUP_AGE_RECIPIENTS=age142z0wj566czc3ml66yk7ch0dk9g3ea0hcp4gq85tg45cupc2jvqscmurz` (a character short).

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
 Container birka-kept-check-ops-run-c8fdaf59951e Creating 
 Container birka-kept-check-ops-run-c8fdaf59951e Created 
Not an age public key: age142z0wj56…
the night exited 2
{
  "started_at": "2026-12-19T14:05:56.258395+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140556Z.dump.age",
  "bytes": 362602,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.189,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:05:56.750429+00:00"
}
```

**The watcher's next look (started again)** — ran (exit 0, 20.5 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-19T14:05:59.242197Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-19T14:06:00.861791Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-19T14:06:00.925504Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 0, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-43e15d6b0503 Creating 
 Container birka-kept-check-backup-watch-run-43e15d6b0503 Created 
{"state": "OK", "checked_at": "2026-12-19T14:06:21.185194+00:00", "latest": {"finished_at": "2026-12-19T14:05:56.750429+00:00", "ok": true, "archive": "birka-20261219T140556Z.dump.age", "problems": []}}
```

**The owner's backup messages** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT kind || ' | ' || status || ' | ' || replace(text, E'\n', ' / ') FROM backup_alert ORDER BY kind, key;
SQL
```

```

```

- held: the night refuses the key before it starts (exit 2): nothing written, `last-run.json` still the night before's; the watcher says `OK` and the owner is told nothing

**Staging: the next day — the last night recorded moved 27 hours back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
UPDATE backup_run SET started_at = started_at - interval '27 hours', finished_at = finished_at - interval '27 hours' WHERE finished_at = (SELECT max(finished_at) FROM backup_run);
SELECT finished_at FROM backup_run ORDER BY finished_at DESC LIMIT 1;
SQL
```

```
UPDATE 1
2026-12-18 11:05:56.750429+00
```

**The next night, the key still a character short** — held (exit 0, 1.7 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-b0edf10cae9c Creating 
 Container birka-kept-check-ops-run-b0edf10cae9c Created 
Not an age public key: age142z0wj56…
the night exited 2
{
  "started_at": "2026-12-19T14:05:56.258395+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140556Z.dump.age",
  "bytes": 362602,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.189,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:05:56.750429+00:00"
}
```

**The watcher's next look (started again)** — ran (exit 0, 20.5 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-19T14:06:23.465686Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-19T14:06:25.046882Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-19T14:06:25.109875Z"}
backup-watch-1  | {"logger": "__main__", "queued": 1, "sent": 0, "event": "backup_watch.told", "level": "info", "timestamp": "2026-12-19T14:06:25.395171Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 1, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-191a4fcfa1e2 Creating 
 Container birka-kept-check-backup-watch-run-191a4fcfa1e2 Created 
{"state": "OVERDUE", "checked_at": "2026-12-19T14:06:45.394535+00:00", "latest": {"finished_at": "2026-12-18T11:05:56.750429+00:00", "ok": true, "archive": "birka-20261219T140556Z.dump.age", "problems": []}}
```

**The owner's backup messages** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT kind || ' | ' || status || ' | ' || replace(text, E'\n', ' / ') FROM backup_alert ORDER BY kind, key;
SQL
```

```
OVERDUE | PENDING | ⚠️ Резервна копія не робилася вже 27 год. Ймовірно, на сервері зупинився нічний розклад. Подробиці — у застосунку, розділ «Резервні копії».
```

- held: only when the last night recorded is 26 hours old does the watcher say `OVERDUE`; the owner is told: ['OVERDUE | PENDING | ⚠️ Резервна копія не робилася вже 27 год. Ймовірно, на сервері зупинився нічний розклад. Подробиці — у застосунку, розділ «Резервні копії».']

`.env`: `BIRKA_BACKUP_AGE_RECIPIENTS=age142z0wj566czc3ml66yk7ch0dk9g3ea0hcp4gq85tg45cupc2jvqscmurz0` (its last character changed: a key's shape, not its checksum).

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
 Container birka-kept-check-ops-run-9ff82ddd9027 Creating 
 Container birka-kept-check-ops-run-9ff82ddd9027 Created 
{"started_at": "2026-12-19T14:06:47.266073+00:00", "ok": false, "problems": [{"step": "encrypt", "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age142z0wj566czc3ml66yk7ch0dk9g3ea0hcp4gq85tg45cupc2jvqscmurz0\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"}], "archive": "birka-20261219T140647Z.dump", "bytes": 362889, "rows": 125, "drill": {"ok": true, "restore_seconds": 0.185, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:06:47.711292+00:00"}
the night exited 1
{
  "started_at": "2026-12-19T14:06:47.266073+00:00",
  "ok": false,
  "problems": [
    {
      "step": "encrypt",
      "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age142z0wj566czc3ml66yk7ch0dk9g3ea0hcp4gq85tg45cupc2jvqscmurz0\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"
    }
  ],
  "archive": "birka-20261219T140647Z.dump",
  "bytes": 362889,
  "rows": 125,
  "drill": {
    "ok": true,
    "restore_seconds": 0.185,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:06:47.711292+00:00"
}
```

**What it left on the server's disk** — held (exit 0, 0.0 s)

```sh
ls -l backups/birka-20261219T140647Z*
```

```
-rw-r--r--  1 <user>  staff    1434 Dec 19 16:06 backups/birka-20261219T140647Z.drill.json
-rw-------@ 1 <user>  staff  362889 Dec 19 16:06 backups/birka-20261219T140647Z.dump
-rw-r--r--  1 <user>  staff    7639 Dec 19 16:06 backups/birka-20261219T140647Z.json
```

**The owner's computer runs its collector** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**The watcher's next look (started again)** — ran (exit 0, 20.6 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-19T14:06:48.169582Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-19T14:06:49.749808Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-19T14:06:49.812671Z"}
backup-watch-1  | {"logger": "__main__", "queued": 1, "sent": 0, "event": "backup_watch.told", "level": "info", "timestamp": "2026-12-19T14:06:50.353302Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 1, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-02b59cb0612c Creating 
 Container birka-kept-check-backup-watch-run-02b59cb0612c Created 
{"state": "FAILED", "checked_at": "2026-12-19T14:07:10.169413+00:00", "latest": {"finished_at": "2026-12-19T14:06:47.711292+00:00", "ok": false, "archive": "birka-20261219T140647Z.dump", "problems": [{"step": "encrypt", "detail": "encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient \"age142z0wj566czc3ml66yk7ch0dk9g3ea0hcp4gq85tg45cupc2jvqscmurz0\": invalid checksum\nage: report unexpected or unhelpful errors at https://filippo.io/age/report"}]}}
```

**The owner's backup messages** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT kind || ' | ' || status || ' | ' || replace(text, E'\n', ' / ') FROM backup_alert ORDER BY kind, key;
SQL
```

```
FAILED | PENDING | ⚠️ Нічна резервна копія не вдалася. / Копію не вдалося зашифрувати, і вона лишилася на сервері незашифрованою. / Попередні копії не видалено. Подробиці — у застосунку, розділ «Резервні копії».
OVERDUE | PENDING | ⚠️ Резервна копія не робилася вже 27 год. Ймовірно, на сервері зупинився нічний розклад. Подробиці — у застосунку, розділ «Резервні копії».
```

- held: the night is made and drilled, then fails at `age` (exit 1): «encryption failed, the plaintext is kept: age exited with 1: age: error: malformed recipient "age142z0wj566czc3ml66yk7ch0dk9g3ea0hcp4gq85tg45cupc2jvqscmurz0": invalid checksum
age: report unexpected or unhelpful errors a»; its plaintext copy stays on the server, `-rw-------`, beside no encrypted one; the watcher says `FAILED`, and the owner is told: ['FAILED | PENDING | ⚠️ Нічна резервна копія не вдалася. / Копію не вдалося зашифрувати, і вона лишилася на сервері незашифрованою. / Попередні копії не видалено. Подробиці — у застосунку, розділ «Резервні копії».']

On the owner's computer, of `birka-20261219T140647Z`: ['birka-20261219T140647Z.drill.json', 'birka-20261219T140647Z.json']. Restoring for real, step 1, as printed, picks `birka-20261219T140647Z`.

- held: the collector brings its manifest and drill report and says nothing (exit 0); step 1, as printed, picks `birka-20261219T140647Z`, its drill `"ok": true`, whose archive was never made

**The owner's key back; the night by hand** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-e2d7a6d93e57 Creating 
 Container birka-kept-check-ops-run-e2d7a6d93e57 Created 
{"started_at": "2026-12-19T14:07:12.063360+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140712Z.dump.age", "bytes": 363623, "rows": 127, "drill": {"ok": true, "restore_seconds": 0.184, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:07:12.519877+00:00"}
the night exited 0
{
  "started_at": "2026-12-19T14:07:12.063360+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140712Z.dump.age",
  "bytes": 363623,
  "rows": 127,
  "drill": {
    "ok": true,
    "restore_seconds": 0.184,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:07:12.519877+00:00"
}
```

**`birka-20261219T140647Z`'s plaintext after a good night** — ran (exit 0, 0.0 s)

```sh
ls -l backups/birka-20261219T140647Z* || true
```

```
-rw-r--r--  1 <user>  staff    1434 Dec 19 16:06 backups/birka-20261219T140647Z.drill.json
-rw-------@ 1 <user>  staff  362889 Dec 19 16:06 backups/birka-20261219T140647Z.dump
-rw-r--r--  1 <user>  staff    7639 Dec 19 16:06 backups/birka-20261219T140647Z.json
```

After a good night `birka-20261219T140647Z`'s plaintext is still there: True (the night's files are kept as every night's are: 7 days).

**The owner's computer collects `birka-20261219T140712Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's steps 1-2: `birka-20261219T140712Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

# Part 3 (K2). Someone else's public key in `.env` (staging: a second key, «the administrator's»)

`.env`: `BIRKA_BACKUP_AGE_RECIPIENTS=age1dmxtd42ftun2jdje8r5zh047mhnemz3tlc0tnkx8hy5224hgyehslw9xey`.

**The night, someone else's key** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-8177838d14c7 Creating 
 Container birka-kept-check-ops-run-8177838d14c7 Created 
{"started_at": "2026-12-19T14:07:14.654850+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140714Z.dump.age", "bytes": 363687, "rows": 128, "drill": {"ok": true, "restore_seconds": 0.192, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:07:15.116017+00:00"}
the night exited 0
{
  "started_at": "2026-12-19T14:07:14.654850+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140714Z.dump.age",
  "bytes": 363687,
  "rows": 128,
  "drill": {
    "ok": true,
    "restore_seconds": 0.192,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:07:15.116017+00:00"
}
```

**The owner's computer collects `birka-20261219T140714Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
3 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 0, 1.9 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-166d4050e254 Creating 
 Container birka-kept-check-backup-watch-run-166d4050e254 Created 
{"state": "OK", "checked_at": "2026-12-19T14:07:17.067304+00:00", "latest": {"finished_at": "2026-12-19T14:07:15.116017+00:00", "ok": true, "archive": "birka-20261219T140714Z.dump.age", "problems": []}}
```

Restoring for real, step 2, on `birka-20261219T140714Z` with the owner's key: `age` exits 1: `age: error: no identity matched any of the recipients
age: report unexpected or unhelpful errors at https://filippo.io/age/report`

- held: every check holds — the night, its drill, the collector, the watcher (`OK`) — and only the owner's key, opening it, says «no identity matched any of the recipients»

**The owner's key back; the first night under it by hand** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-3a05ac3424f3 Creating 
 Container birka-kept-check-ops-run-3a05ac3424f3 Created 
{"started_at": "2026-12-19T14:07:19.091763+00:00", "ok": true, "problems": [], "archive": "birka-20261219T140719Z.dump.age", "bytes": 363742, "rows": 129, "drill": {"ok": true, "restore_seconds": 0.185, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T14:07:19.543918+00:00"}
the night exited 0
{
  "started_at": "2026-12-19T14:07:19.091763+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T140719Z.dump.age",
  "bytes": 363742,
  "rows": 129,
  "drill": {
    "ok": true,
    "restore_seconds": 0.185,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T14:07:19.543918+00:00"
}
```

**The owner's computer collects `birka-20261219T140719Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-key-mistakes-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
4 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's steps 1-2: `birka-20261219T140719Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

- held: with the owner's key back, `birka-20261219T140719Z` opens on the owner's computer: the check that tells the key is the owner's

# Part 4 (K3). The owner's key file copied wrong

The key file, a character changed: `age` exits 1: `age: error: reading "/owner/birka-backup-key.txt": failed to read "/owner/birka-backup-key.txt": error at line 3: malformed secret key: invalid checksum
age: report unexpected or unhelpful errors at https://filippo.io/age/report`

The key file, its key line missing: `age` exits 1: `age: error: reading "/owner/birka-backup-key.txt": failed to read "/owner/birka-backup-key.txt": no secret keys found
age: report unexpected or unhelpful errors at https://filippo.io/age/report`

- held: restoring for real's steps 1-2: `birka-20261219T140719Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

- held: a key file copied wrong is refused in words of its own, not a damaged copy's nor a lost key's: a character changed: «age: error: reading "/owner/birka-backup-key.txt": failed to read "/owner/birka-backup-key.txt": error at line 3: malformed secret key: invalid checksum»; its key line missing: «age: error: reading "/owner/birka-backup-key.txt": failed to read "/owner/birka-backup-key.txt": no secret keys found»; the right copy opens it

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
