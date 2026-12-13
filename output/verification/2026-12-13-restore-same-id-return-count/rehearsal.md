# Rehearsal: restoring for real while two people given a role after the night keep a return and the drawer's first count, each made again under the old row

Main, `1a8a2bb`; started 2026-12-13 02:36:40 Kyiv. Compose project `birka-kept-check`, one server at a time, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.2 s)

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
2026-12-13 00:36:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=e781d287-49e2-48ac-9199-f6ac861099a2 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-67c93014ef8a Creating 
 Container birka-kept-check-api-run-67c93014ef8a Created 
2026-12-13 00:36:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=e5efd1bc-9d38-4d04-84c4-0b868c920b37 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-3f001d8282e6 Creating 
 Container birka-kept-check-api-run-3f001d8282e6 Created 
2026-12-13 00:36:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=ad9c24d0-b627-4261-9ca4-55ceee3216bf role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-3e9fbd3dc61a Creating 
 Container birka-kept-check-api-run-3e9fbd3dc61a Created 
2026-12-13 00:36:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=56d42765-c247-4809-8049-37c1a4d5cdd2 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-493aee2400d0 Creating 
 Container birka-kept-check-api-run-493aee2400d0 Created 
2026-12-13 00:36:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=e9834e55-9480-4eb0-9891-97ba6f37c201 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-b69edd4dd192 Creating 
 Container birka-kept-check-api-run-b69edd4dd192 Created 
2026-12-13 00:37:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=8fce0e40-f2c5-4349-94b2-660d0e33e14c role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-d15f457b045d Creating 
 Container birka-kept-check-api-run-d15f457b045d Created 
2026-12-13 00:37:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=5c9a3976-6e7e-4946-9e62-cacad0d226be role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-90000f309d5a Creating 
 Container birka-kept-check-api-run-90000f309d5a Created 
2026-12-13 00:37:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=bf7838f2-eb24-45fb-aca8-edfd1bae9b80 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
3f14ccab-5787-4764-bf38-1631b6f15aad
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
 Container birka-kept-check-ops-run-98f57d51b49a Creating 
 Container birka-kept-check-ops-run-98f57d51b49a Created 
{"started_at": "2026-12-13T00:37:04.268614+00:00", "ok": true, "problems": [], "archive": "birka-20261213T003704Z.dump.age", "bytes": 373856, "rows": 199, "drill": {"ok": true, "restore_seconds": 0.202, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-13T00:37:04.774752+00:00"}
{
  "started_at": "2026-12-13T00:37:04.268614+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261213T003704Z.dump.age",
  "bytes": 373856,
  "rows": 199,
  "drill": {
    "ok": true,
    "restore_seconds": 0.202,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-13T00:37:04.774752+00:00"
}
```

**The night's time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-13 00:37:05.130071+00
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-same-id-return-count-1213/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-same-id-return-count-1213/owners-computer/birka-backups sh infra/pull-backups.sh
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

- held: the owner's computer holds birka-20261213T003704Z: the sale, no return, no count

# Part 2. After the night: Ліна and Соня granted; each opens the app for the first time; with no network, Ліна returns the coat and Соня makes the drawer's first count

**Ліна, a seller of MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-2ae2c0813b28 Creating 
 Container birka-kept-check-api-run-2ae2c0813b28 Created 
2026-12-13 00:37:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=79049d17-5639-4942-8d22-a1bcdfa61793 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**Соня, a seller of MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000499 --store MAIN --role SELLER --name "Соня"
```

```
Container birka-kept-check-api-run-206386fbe6c6 Creating 
 Container birka-kept-check-api-run-206386fbe6c6 Created 
2026-12-13 00:37:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=d36f805e-7961-4877-8619-07ae0ba06020 role=SELLER
granted: 700000499 is SELLER in MAIN
```

The phones' kept work, by key: {'lina': ['birka:return-pending:62976f1f-d1fe-477d-bd06-01bfd5363643:60cd6ab5-c43f-4fd9-b1c5-2ec18b6288a2:77108f92-9b36-4b41-8dbc-7d5a8067e63e'], 'sonia': ['birka:cash-pending:62976f1f-d1fe-477d-bd06-01bfd5363643:cf74b6fd-5951-4be2-9e94-d7ebda9cf0b2:77108f92-9b36-4b41-8dbc-7d5a8067e63e']}

**Returns and counts with both kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM refund) || ' returns, ' || (SELECT count(*) FROM cash_close) || ' counts';
SQL
```

```
0 returns, 0 counts
```

- held: 02:37:09 each kept, never sent: «Повернення ще не підтверджено» on Ліна's page, «Підрахунок ще не підтверджено» on Соня's

# Part 3. On the old database: step 8's list and whose row was made since the night; the old server lost; restoring for real on a new server, both rows made again with the same ids

**7. Erasures on request since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-13 00:37:05.130071+00'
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
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-13 00:37:05.130071+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-13 00:37:05.997447+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000405}
2026-12-13 00:37:06.795924+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000499}
```

**Beside 8: whose row was made since the night, and its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id || ' ' || id::text FROM app_user
WHERE created_at > '2026-12-13 00:37:05.130071+00'
ORDER BY created_at;
SQL
```

```
700000405 60cd6ab5-c43f-4fd9-b1c5-2ec18b6288a2
700000499 cf74b6fd-5951-4be2-9e94-d7ebda9cf0b2
```

- held: 8 lists both grants; both rows made since the night, each the id its phone keeps its work under (`700000405 60cd6ab5-c43f-4fd9-b1c5-2ec18b6288a2 / 700000499 cf74b6fd-5951-4be2-9e94-d7ebda9cf0b2`)

**The old server is lost, its volumes too** — held (exit 0, 1.1 s)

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
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

- held: restoring for real's steps 1-2: `birka-20261213T003704Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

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
Container birka-kept-check-ops-run-af76995d3a95 Creating 
 Container birka-kept-check-ops-run-af76995d3a95 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-kept-check-ops-run-ac8af9727df0 Creating 
 Container birka-kept-check-ops-run-ac8af9727df0 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Before 8: Ліна's row made again, the same id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
INSERT INTO app_user (id, telegram_user_id, display_name) VALUES ('60cd6ab5-c43f-4fd9-b1c5-2ec18b6288a2', 700000405, 'Ліна');
SQL
```

```
INSERT 0 1
```

**Before 8: Соня's row made again, the same id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
INSERT INTO app_user (id, telegram_user_id, display_name) VALUES ('cf74b6fd-5951-4be2-9e94-d7ebda9cf0b2', 700000499, 'Соня');
SQL
```

```
INSERT 0 1
```

**8, before step 6: Ліна's grant made again, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-43f8a7ae8e65 Creating 
 Container birka-kept-check-api-run-43f8a7ae8e65 Created 
2026-12-13 00:37:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=d7a503b7-a611-4ced-bb45-0a932af13310 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**8, before step 6: Соня's grant made again, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000499 --store MAIN --role SELLER --name "Соня"
```

```
Container birka-kept-check-api-run-7c708bcaa689 Creating 
 Container birka-kept-check-api-run-7c708bcaa689 Created 
2026-12-13 00:37:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=7e6a0c5e-eb6d-4dc9-9b88-d541f3b61521 role=SELLER
granted: 700000499 is SELLER in MAIN
```

**6. Start** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Container birka-kept-check-api-1 Creating 
 Volume birka-kept-check_web_dist Creating 
 Container birka-kept-check-backup-watch-1 Creating 
 Volume birka-kept-check_caddy_config Creating 
 Volume birka-kept-check_caddy_data Creating 
 Network birka-kept-check_edge Creating 
 Volume birka-kept-check_web_dist Created 
 Container birka-kept-check-web-1 Creating 
 Volume birka-kept-check_caddy_config Created 
 Volume birka-kept-check_caddy_data Created 
 Network birka-kept-check_edge Created 
 Container birka-kept-check-web-1 Created 
 Container birka-kept-check-backup-watch-1 Created 
 Container birka-kept-check-api-1 Created 
 Container birka-kept-check-caddy-1 Creating 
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
700000405 60cd6ab5-c43f-4fd9-b1c5-2ec18b6288a2, 700000499 cf74b6fd-5951-4be2-9e94-d7ebda9cf0b2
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

- held: the new server runs `1a8a2bb` as the night left it; Ліна's and Соня's rows have the ids they had (`700000405 60cd6ab5-c43f-4fd9-b1c5-2ec18b6288a2, 700000499 cf74b6fd-5951-4be2-9e94-d7ebda9cf0b2`)

# Part 4. Each page back on the network

Ліна's page left open, back on the network: ['POST /api/v1/sales/4c93e4b0-7356-4747-987a-19f342a79ce0/refunds 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Повернення записано один раз" [level=3]', '- heading "Сьогодні" [level=3]']; keeps []

- held: Ліна's return sent once to the new server and recorded once, no sign-in asked; her phone keeps nothing of it: sent ['POST /api/v1/sales/4c93e4b0-7356-4747-987a-19f342a79ce0/refunds 201']

Соня's page left open, back on the network: ['POST /api/v1/cash/closes 201']; it says ['- heading "Перший підрахунок записано" [level=1]', '- status: Підрахунок записано один раз.']; keeps []

- held: Соня's count sent once to the new server and recorded once, no sign-in asked; her phone keeps nothing of it: sent ['POST /api/v1/cash/closes 201']

**Returns and counts after both pages** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM refund) || ' returns, ' || (SELECT count(*) FROM cash_close) || ' counts';
SQL
```

```
1 returns, 1 counts
```

- held: the new server: one return, one count (`1 returns, 1 counts`)

The pages' console errors: {'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'sonia': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

**Removed** — ran (exit 0, 1.1 s)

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
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
