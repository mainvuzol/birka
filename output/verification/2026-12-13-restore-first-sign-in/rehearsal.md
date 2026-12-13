# Rehearsal: restoring for real while two phones keep a sale, each first signed in after the night

Main, `1a8a2bb`; started 2026-12-13 01:41:29 Kyiv. Compose project `birka-kept-check`, one server at a time, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

# Part 1. Installed at main, `1a8a2bb`; the night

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.1 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.4 s)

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
1a8a2bb
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1a8a2bb`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.1 s)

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
2026-12-12 23:41:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=ab08ae15-d86a-412c-9770-5bb22bc04d04 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-6d1c5d4c7c12 Creating 
 Container birka-kept-check-api-run-6d1c5d4c7c12 Created 
2026-12-12 23:41:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=0841083e-03e3-4c0f-8bd5-161f1778408f role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-87b195015d8e Creating 
 Container birka-kept-check-api-run-87b195015d8e Created 
2026-12-12 23:41:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=a1f0f86f-40b5-49be-b5e6-55a43ae663c2 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-9e8d11801cbd Creating 
 Container birka-kept-check-api-run-9e8d11801cbd Created 
2026-12-12 23:41:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=1d7ce173-8b7e-4989-857e-31ce97c3d7e2 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-1b67e491921c Creating 
 Container birka-kept-check-api-run-1b67e491921c Created 
2026-12-12 23:41:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=b4d5853c-0b8e-4fe3-bc87-d5d06c3c8fcf role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-30a1d899dee7 Creating 
 Container birka-kept-check-api-run-30a1d899dee7 Created 
2026-12-12 23:41:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=a53e0e21-ea0b-4183-b6f7-ca48f8fae998 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-5a6681615fb7 Creating 
 Container birka-kept-check-api-run-5a6681615fb7 Created 
2026-12-12 23:41:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=5109529d-5f99-46e4-9e2c-5883d8b70921 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-5bf21e7e361b Creating 
 Container birka-kept-check-api-run-5bf21e7e361b Created 
2026-12-12 23:41:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=073a3491-689f-4c57-b75f-e4ea0f237ae3 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
0b2b0e7c-de50-4c8d-979f-31ea80166e23
```

Used through the API: three models; three Лоран бежевий M and two Лоран шоколад L into «Спільний склад».

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-4a6656da88a2 Creating 
 Container birka-kept-check-ops-run-4a6656da88a2 Created 
{"started_at": "2026-12-12T23:41:53.227209+00:00", "ok": true, "problems": [], "archive": "birka-20261212T234153Z.dump.age", "bytes": 373259, "rows": 203, "drill": {"ok": true, "restore_seconds": 0.189, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T23:41:53.722621+00:00"}
{
  "started_at": "2026-12-12T23:41:53.227209+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T234153Z.dump.age",
  "bytes": 373259,
  "rows": 203,
  "drill": {
    "ok": true,
    "restore_seconds": 0.189,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T23:41:53.722621+00:00"
}
```

**The night's time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-12 23:41:54.086081+00
```

**The night's sales** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
0
```

**The people's rows at the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) FROM app_user WHERE telegram_user_id IN (700000431, 700000405);
SQL
```

```
700000431 c152d4a0-8a86-435d-948e-1ce6694a8f2b
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-first-sign-in-1213/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-first-sign-in-1213/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261212T234153Z: no sale; Віра has her row, Ліна none (`700000431 c152d4a0-8a86-435d-948e-1ce6694a8f2b`)

# Part 2. After the night: Ліна granted; Віра and Ліна open the app for the first time; each sale's answer lost

**Ліна, a seller of MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-0d111c903685 Creating 
 Container birka-kept-check-api-run-0d111c903685 Created 
2026-12-12 23:41:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=31dc5594-364e-45c9-a718-3d612e2c4383 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**The people's rows on the old server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) FROM app_user WHERE telegram_user_id IN (700000431, 700000405);
SQL
```

```
700000405 1691ee17-46f6-43c5-97d8-21af558be09d, 700000431 c152d4a0-8a86-435d-948e-1ce6694a8f2b
```

**The old server's sales after the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
2
```

The phones' kept sales, by key: {'vira': ['birka:sale-pending:e9e2e4dd-e5ec-443b-bedd-fdacc2373261:c152d4a0-8a86-435d-948e-1ce6694a8f2b:23a8293f-59c2-4e81-b778-4ae9df05eb8b'], 'lina': ['birka:sale-pending:e9e2e4dd-e5ec-443b-bedd-fdacc2373261:1691ee17-46f6-43c5-97d8-21af558be09d:23a8293f-59c2-4e81-b778-4ae9df05eb8b']}

- held: 01:41:59 Віра's and Ліна's sales recorded on the old server, each answer lost, each kept: «Продаж ще не підтверджено»; the old server holds 2 sales

# Part 3. Steps 7 and 8's lists on the old server's database; the old server lost; restoring for real (backup runbook) on a new server, step 8's grant made again before step 6

**7. Erasures on request since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-12 23:41:54.086081+00'
ORDER BY created_at;
SQL
```

```

```

**8. Access changed since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-12 23:41:54.086081+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-12 23:41:55.019902+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000405}
```

- held: 7: nobody erased; 8: Ліна's grant alone, Віра's first sign-in no line

**The old server is lost, its volumes too** — held (exit 0, 1.1 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-caddy-1 Stopped 
 Container birka-kept-check-caddy-1 Removing 
 Container birka-kept-check-caddy-1 Removed 
 Container birka-kept-check-web-1 Stopping 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-web-1 Stopped 
 Container birka-kept-check-web-1 Removing 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

- held: restoring for real's steps 1-2: `birka-20261212T234153Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

The new server: a fresh clone at the same commit, the old `.env` (from the password manager), `birka.dump` copied into `infra/backups/`; built as the install's step 3 builds.

**3. The build** — held (exit 0, 1.2 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

**3. The database alone** — held (exit 0, 5.7 s)

```sh
docker compose up -d --wait db
```

```
Network birka-kept-check_default Creating 
 Volume birka-kept-check_db_data Creating 
 Volume birka-kept-check_db_data Created 
 Network birka-kept-check_default Created 
 Container birka-kept-check-db-1 Creating 
 Container birka-kept-check-db-1 Created 
 Container birka-kept-check-db-1 Starting 
 Container birka-kept-check-db-1 Started 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy
```

**4. The restore, through the database's own container** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
```

```

```

**5. The schema (nothing to do: the code is the night's) and the app's role** — held (exit 0, 1.4 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
Container birka-kept-check-ops-run-0915fb91b7d0 Creating 
 Container birka-kept-check-ops-run-0915fb91b7d0 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-kept-check-ops-run-c997298c627e Creating 
 Container birka-kept-check-ops-run-c997298c627e Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**8, before step 6: Ліна's grant made again, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-4ce21db067a6 Creating 
 Container birka-kept-check-api-run-4ce21db067a6 Created 
2026-12-12 23:42:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=e92290af-9082-4a8f-a6b5-bafa8672e083 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**8, before step 6: `scripts.people list` read to the owner** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-kept-check-api-run-ee03ac06df40 Creating 
 Container birka-kept-check-api-run-ee03ac06df40 Created 
700000436  Богдана  [Репетиція]
    MANAGER  MAIN
700000431  Віра  [Репетиція]
    SELLER   MAIN
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN
700000437  Зоряна  [Репетиція]
    SELLER   SECOND
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000405  Ліна  [Репетиція]
    SELLER   MAIN
700000434  Марко  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000407  Ніна  [Репетиція]
    SELLER   MAIN
700000402  Оксана  [Репетиція]
    SELLER   MAIN
700000435  Олена  [Репетиція]
    MANAGER  MAIN
700000433  Тетяна  [Репетиція]
    SELLER   SECOND
```

**6. Start** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Network birka-kept-check_edge Creating 
 Volume birka-kept-check_web_dist Creating 
 Container birka-kept-check-backup-watch-1 Creating 
 Volume birka-kept-check_caddy_config Creating 
 Container birka-kept-check-api-1 Creating 
 Volume birka-kept-check_caddy_data Creating 
 Volume birka-kept-check_web_dist Created 
 Container birka-kept-check-web-1 Creating 
 Volume birka-kept-check_caddy_data Created 
 Volume birka-kept-check_caddy_config Created 
 Network birka-kept-check_edge Created 
 Container birka-kept-check-web-1 Created 
 Container birka-kept-check-api-1 Created 
 Container birka-kept-check-caddy-1 Creating 
 Container birka-kept-check-backup-watch-1 Created 
 Container birka-kept-check-caddy-1 Created 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-web-1 Starting 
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

**6. The plaintext dump deleted once the shop runs** — held (exit 0, 0.1 s)

```sh
rm backups/birka.dump
```

```

```

**The people's rows on the new server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) FROM app_user WHERE telegram_user_id IN (700000431, 700000405);
SQL
```

```
700000405 a1cf86eb-e930-4998-9f62-d265d178b6c8, 700000431 c152d4a0-8a86-435d-948e-1ce6694a8f2b
```

**The new server's sales** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
0
```

The people's rows: old `700000405 1691ee17-46f6-43c5-97d8-21af558be09d, 700000431 c152d4a0-8a86-435d-948e-1ce6694a8f2b`; new `700000405 a1cf86eb-e930-4998-9f62-d265d178b6c8, 700000431 c152d4a0-8a86-435d-948e-1ce6694a8f2b`

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
1a8a2bb
0041_first_days_mark.py
0041_first_days_mark
```

- held: the new server runs `1a8a2bb`, the night's sales (0); Віра's row as before; Ліна's made again with a new id

# Part 4. Віра's page back on the network

Віра's page left open, back on the network: ['POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']; keeps []

**The new server's sales after Віра's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
1
```

- held: Віра's sale sent once to the new server and recorded once (1 sale); her phone keeps nothing; no sign-in asked: sent ['POST /api/v1/sales 201']

# Part 5. Ліна's page back on the network; then the app opened again from the bot

Ліна's page back on the network: it asked ['GET /api/v1/ready 200', 'GET /api/v1/cash/drawer 401', 'GET /api/v1/catalog/stock-options 401', 'GET /api/v1/stock-locations 401', 'POST /api/v1/sales 401']; it says `Бірка Вхід через Telegram Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.`; keeps ['birka:sale-pending:e9e2e4dd-e5ec-443b-bedd-fdacc2373261:1691ee17-46f6-43c5-97d8-21af558be09d:23a8293f-59c2-4e81-b778-4ae9df05eb8b']

- held: Ліна's token refused (401): «Сесію завершено…», «Незавершене збережено.»

**The new server's sales after Ліна's page opened again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
1
```

**Ліна's sales on the new server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale s JOIN app_user u ON u.id = s.seller_user_id WHERE u.telegram_user_id = 700000405;
SQL
```

```
0
```

Ліна's page opened again: it asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/catalog/stock-options 200']; it says `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Ліна Продати Повернути Внесок Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S 6 M 10 L 6 XL 12 Лоран шоколад шоколад M 12 L 22 Марсель чорний чорний 48 4 50 4 52 4 Кошик порожній — знайдіть модель угорі.`; keeps ['birka:sale-pending:e9e2e4dd-e5ec-443b-bedd-fdacc2373261:1691ee17-46f6-43c5-97d8-21af558be09d:23a8293f-59c2-4e81-b778-4ae9df05eb8b']; the new server holds 1 sales, Ліна's: `0`

- held: opened again from the bot, Ліна is signed in

- DID NOT HOLD: Ліна's kept sale sent once to the new server and recorded once (1 sales); her phone keeps nothing (keeps ['birka:sale-pending:e9e2e4dd-e5ec-443b-bedd-fdacc2373261:1691ee17-46f6-43c5-97d8-21af558be09d:23a8293f-59c2-4e81-b778-4ae9df05eb8b'])

> **Finding:** Ліна's kept sale sent once to the new server and recorded once (1 sales); her phone keeps nothing (keeps ['birka:sale-pending:e9e2e4dd-e5ec-443b-bedd-fdacc2373261:1691ee17-46f6-43c5-97d8-21af558be09d:23a8293f-59c2-4e81-b778-4ae9df05eb8b'])


The pages' console errors: {'vira': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()']}

**Removed** — ran (exit 0, 1.2 s)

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- Ліна's kept sale sent once to the new server and recorded once (1 sales); her phone keeps nothing (keeps ['birka:sale-pending:e9e2e4dd-e5ec-443b-bedd-fdacc2373261:1691ee17-46f6-43c5-97d8-21af558be09d:23a8293f-59c2-4e81-b778-4ae9df05eb8b'])
