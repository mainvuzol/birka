# Rehearsal: restoring for real while two people given a role after the night keep a return and the drawer's first count

Main, `1a8a2bb`; started 2026-12-13 02:25:41 Kyiv. Compose project `birka-kept-check`, one server at a time, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

# Part 1. Installed at main, `1a8a2bb`; a sale to return; the night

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.2 s)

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

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.3 s)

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
2026-12-13 00:25:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=63c47153-9013-4cb3-aea5-0c3f7aa089bd role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-aa1b8fff3e2c Creating 
 Container birka-kept-check-api-run-aa1b8fff3e2c Created 
2026-12-13 00:25:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=a0fa43e7-42fa-4475-a2e3-1ed9c7a7d32a role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-0b6c6b22253f Creating 
 Container birka-kept-check-api-run-0b6c6b22253f Created 
2026-12-13 00:25:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=a55ea48d-837b-4f4a-9b17-a19b1d1baace role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-5150122f0f29 Creating 
 Container birka-kept-check-api-run-5150122f0f29 Created 
2026-12-13 00:26:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=72f25dd5-d3c4-4501-a29c-52632eb3bc7d role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-2535740ca871 Creating 
 Container birka-kept-check-api-run-2535740ca871 Created 
2026-12-13 00:26:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=ce53f9af-ada1-434f-bb63-aed72c11f366 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-5aedbeedce96 Creating 
 Container birka-kept-check-api-run-5aedbeedce96 Created 
2026-12-13 00:26:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=9814e66b-c863-43e2-8e25-f73c64664bc6 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-c1a2dfecade9 Creating 
 Container birka-kept-check-api-run-c1a2dfecade9 Created 
2026-12-13 00:26:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=7de4b2fb-b88e-4f78-b4e5-39d7b70af735 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-22dfbc2fdde5 Creating 
 Container birka-kept-check-api-run-22dfbc2fdde5 Created 
2026-12-13 00:26:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=cfc45ba3-34f6-4035-a0a0-3145d391234a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
15847820-5792-4782-aadb-3d4aeac595bb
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
 Container birka-kept-check-ops-run-2b3dbe6729f7 Creating 
 Container birka-kept-check-ops-run-2b3dbe6729f7 Created 
{"started_at": "2026-12-13T00:26:05.455453+00:00", "ok": true, "problems": [], "archive": "birka-20261213T002605Z.dump.age", "bytes": 373841, "rows": 199, "drill": {"ok": true, "restore_seconds": 0.205, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-13T00:26:05.981057+00:00"}
{
  "started_at": "2026-12-13T00:26:05.455453+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261213T002605Z.dump.age",
  "bytes": 373841,
  "rows": 199,
  "drill": {
    "ok": true,
    "restore_seconds": 0.205,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-13T00:26:05.981057+00:00"
}
```

**The night's time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-13 00:26:06.342368+00
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-kept-return-count-1213/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-kept-return-count-1213/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**Returns and counts at the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM refund) || ' returns, ' || (SELECT count(*) FROM cash_close) || ' counts';
SQL
```

```
0 returns, 0 counts
```

- held: the owner's computer holds birka-20261213T002605Z: the sale, no return, no count

# Part 2. After the night: Ліна and Соня granted; each opens the app for the first time; with no network, Ліна returns the coat and Соня makes the drawer's first count

**Ліна, a seller of MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-be08d72902a0 Creating 
 Container birka-kept-check-api-run-be08d72902a0 Created 
2026-12-13 00:26:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=122574f4-0cb2-4f66-b909-f4585e67a9a0 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**Соня, a seller of MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000499 --store MAIN --role SELLER --name "Соня"
```

```
Container birka-kept-check-api-run-b9dfad73d31a Creating 
 Container birka-kept-check-api-run-b9dfad73d31a Created 
2026-12-13 00:26:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=383bf0a8-a6ec-423a-a1cf-11faee4b5144 role=SELLER
granted: 700000499 is SELLER in MAIN
```

The phones' kept work, by key: {'lina': ['birka:return-pending:c83a098a-94ff-4a81-9b03-05b9e4ce50be:8c745d74-ba06-4313-a5f2-7eb4fb3a2e5c:cd0ba8d1-46bb-46fc-accb-77e8af27691a'], 'sonia': ['birka:cash-pending:c83a098a-94ff-4a81-9b03-05b9e4ce50be:227ff44f-34c1-429b-83d0-46f28ed1784f:cd0ba8d1-46bb-46fc-accb-77e8af27691a']}

**Returns and counts with both kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM refund) || ' returns, ' || (SELECT count(*) FROM cash_close) || ' counts';
SQL
```

```
0 returns, 0 counts
```

- held: 02:26:11 each kept, never sent: «Повернення ще не підтверджено» on Ліна's page, «Підрахунок ще не підтверджено» on Соня's

# Part 3. On the old database: step 8's list and whose row was made since the night; the old server lost; restoring for real on a new server, step 8 as written

**7. Erasures on request since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-13 00:26:06.342368+00'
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
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-13 00:26:06.342368+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-13 00:26:07.204079+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000405}
2026-12-13 00:26:07.998451+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000499}
```

**Beside 8: whose row was made since the night, and its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id || ' ' || id::text FROM app_user
WHERE created_at > '2026-12-13 00:26:06.342368+00'
ORDER BY created_at;
SQL
```

```
700000405 8c745d74-ba06-4313-a5f2-7eb4fb3a2e5c
700000499 227ff44f-34c1-429b-83d0-46f28ed1784f
```

- held: 8 lists both grants; both rows made since the night, each the id its phone keeps its work under (`700000405 8c745d74-ba06-4313-a5f2-7eb4fb3a2e5c / 700000499 227ff44f-34c1-429b-83d0-46f28ed1784f`)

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

- held: restoring for real's steps 1-2: `birka-20261213T002605Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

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

**5. The schema (nothing to do: the code is the night's) and the app's role** — held (exit 0, 1.3 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
Container birka-kept-check-ops-run-fd36b36ef969 Creating 
 Container birka-kept-check-ops-run-fd36b36ef969 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-kept-check-ops-run-dec915d76406 Creating 
 Container birka-kept-check-ops-run-dec915d76406 Created 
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
Container birka-kept-check-api-run-869049762690 Creating 
 Container birka-kept-check-api-run-869049762690 Created 
2026-12-13 00:26:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=b81d94e2-fdb7-493e-b9bc-604c8f0ccd20 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**8, before step 6: Соня's grant made again, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000499 --store MAIN --role SELLER --name "Соня"
```

```
Container birka-kept-check-api-run-50451c636bb2 Creating 
 Container birka-kept-check-api-run-50451c636bb2 Created 
2026-12-13 00:26:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=cb86e186-47ef-4ee2-8e19-ab16609e2f9e role=SELLER
granted: 700000499 is SELLER in MAIN
```

**6. Start** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Network birka-kept-check_edge Creating 
 Volume birka-kept-check_web_dist Creating 
 Container birka-kept-check-api-1 Creating 
 Volume birka-kept-check_caddy_data Creating 
 Volume birka-kept-check_caddy_config Creating 
 Container birka-kept-check-backup-watch-1 Creating 
 Volume birka-kept-check_caddy_config Created 
 Volume birka-kept-check_web_dist Created 
 Container birka-kept-check-web-1 Creating 
 Volume birka-kept-check_caddy_data Created 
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

**6. The plaintext dump deleted once the shop runs** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

**Their rows on the new server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) FROM app_user WHERE telegram_user_id IN (700000405, 700000499);
SQL
```

```
700000405 ed0fa439-4176-4580-8c35-249f1e34c19c, 700000499 2250f4b1-74a6-487c-ba36-bb8a3443b3b8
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

**Returns and counts on the new server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM refund) || ' returns, ' || (SELECT count(*) FROM cash_close) || ' counts';
SQL
```

```
0 returns, 0 counts
```

- held: the new server runs `1a8a2bb` as the night left it; Ліна's and Соня's rows made anew, each with a new id (`700000405 ed0fa439-4176-4580-8c35-249f1e34c19c, 700000499 2250f4b1-74a6-487c-ba36-bb8a3443b3b8`)

# Part 4. Each page back on the network; then the app opened again from the bot

Ліна's page back on the network: it asked ['GET /api/v1/ready 200', 'GET /api/v1/cash/sales/1df42014-96ac-4e1a-8275-04c750a68ac2/method 401', 'GET /api/v1/cash/drawer 401', 'GET /api/v1/sales 401', 'POST /api/v1/sales/1df42014-96ac-4e1a-8275-04c750a68ac2/refunds 401']; it says `Бірка Вхід через Telegram Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.`.

Opened again: it asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/catalog/stock-options 200']; it says `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Ліна Продати Повернути Внесок Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S 6 M 7 L 6 XL 12 Лоран шоколад шоколад M 12 L 20 Марсель чорний чорний 48 4 50 4 52 4 Кошик порожній — знайдіть модель угорі.`; keeps ['birka:return-pending:c83a098a-94ff-4a81-9b03-05b9e4ce50be:8c745d74-ba06-4313-a5f2-7eb4fb3a2e5c:cd0ba8d1-46bb-46fc-accb-77e8af27691a']

Соня's page back on the network: it asked ['GET /api/v1/cash/drawer 401', 'GET /api/v1/ready 200', 'POST /api/v1/cash/closes 401']; it says `Бірка Вхід через Telegram Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.`.

Opened again: it asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/catalog/stock-options 200']; it says `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Соня Продати Повернути Внесок Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S 6 M 7 L 6 XL 12 Лоран шоколад шоколад M 12 L 20 Марсель чорний чорний 48 4 50 4 52 4 Кошик порожній — знайдіть модель угорі.`; keeps ['birka:cash-pending:c83a098a-94ff-4a81-9b03-05b9e4ce50be:227ff44f-34c1-429b-83d0-46f28ed1784f:cd0ba8d1-46bb-46fc-accb-77e8af27691a']

**Returns and counts after both pages** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM refund) || ' returns, ' || (SELECT count(*) FROM cash_close) || ' counts';
SQL
```

```
0 returns, 0 counts
```

- held: Ліна's return: the token refused (401), «Незавершене збережено.»; opened again, signed in anew, the return neither sent nor sent again, still kept under the old row

- held: Соня's count: the token refused (401), «Незавершене збережено.»; opened again, signed in anew, the count neither sent nor sent again, still kept under the old row

- held: the new server: nothing recorded (`0 returns, 0 counts`)

The pages' console errors: {'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()'], 'sonia': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()']}

**Removed** — ran (exit 0, 1.2 s)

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
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
