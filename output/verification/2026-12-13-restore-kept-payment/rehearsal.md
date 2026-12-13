# Rehearsal: restoring for real while two people given a role after the night keep a debt's payment

Main, `1a8a2bb`; started 2026-12-13 01:52:41 Kyiv. Compose project `birka-kept-check`, one server at a time, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

# Part 1. Installed at main, `1a8a2bb`; Ганна Платна's debt; the night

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
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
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
2026-12-12 23:52:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=eac2aa3e-7cb2-4125-93a0-b9815cdab00e role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-ba39ce07261f Creating 
 Container birka-kept-check-api-run-ba39ce07261f Created 
2026-12-12 23:52:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=ecb12d5b-814b-459d-aa6b-2bafbf72817e role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-12ec5f79d33a Creating 
 Container birka-kept-check-api-run-12ec5f79d33a Created 
2026-12-12 23:53:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=83aa4e99-ad7b-4a52-8324-b2d319c3ffcb role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-b709a3b3b56d Creating 
 Container birka-kept-check-api-run-b709a3b3b56d Created 
2026-12-12 23:53:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=6609da31-7f10-4015-80a3-30672b0ef674 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-c3ad01ac7a48 Creating 
 Container birka-kept-check-api-run-c3ad01ac7a48 Created 
2026-12-12 23:53:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=b9a58da6-9c3e-4074-b466-4cb7e9a8b115 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e8b92f957ff0 Creating 
 Container birka-kept-check-api-run-e8b92f957ff0 Created 
2026-12-12 23:53:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=a271440c-7125-47e9-b5d8-d0f40c4728f3 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-857b0024a1c5 Creating 
 Container birka-kept-check-api-run-857b0024a1c5 Created 
2026-12-12 23:53:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=95c61216-3cb2-44c2-8651-01a9cbc3db17 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-81e681470871 Creating 
 Container birka-kept-check-api-run-81e681470871 Created 
2026-12-12 23:53:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=411dc5e6-2279-4b28-8c39-83ca6aedfac5 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
e14f6972-78f5-4402-944f-6d68ca94d4b4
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
 Container birka-kept-check-ops-run-255c18b5b760 Creating 
 Container birka-kept-check-ops-run-255c18b5b760 Created 
{"started_at": "2026-12-12T23:53:06.183017+00:00", "ok": true, "problems": [], "archive": "birka-20261212T235306Z.dump.age", "bytes": 375098, "rows": 206, "drill": {"ok": true, "restore_seconds": 0.194, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T23:53:06.679265+00:00"}
{
  "started_at": "2026-12-12T23:53:06.183017+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T235306Z.dump.age",
  "bytes": 375098,
  "rows": 206,
  "drill": {
    "ok": true,
    "restore_seconds": 0.194,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T23:53:06.679265+00:00"
}
```

**The night's time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-12 23:53:07.046819+00
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-kept-payment-1213/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-kept-payment-1213/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261212T235306Z: Ганна Платна owes 1 500

# Part 2. After the night: Ліна and Соня granted; each opens the app and takes a payment with no network

**Ліна, a seller of MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-892263da06a3 Creating 
 Container birka-kept-check-api-run-892263da06a3 Created 
2026-12-12 23:53:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=c829e35f-f1aa-4ddf-b883-94bb26d1c933 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**Соня, a seller of MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000499 --store MAIN --role SELLER --name "Соня"
```

```
Container birka-kept-check-api-run-8bec2972d893 Creating 
 Container birka-kept-check-api-run-8bec2972d893 Created 
2026-12-12 23:53:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=283f6747-69ff-4ed5-a4f4-5438f741e206 role=SELLER
granted: 700000499 is SELLER in MAIN
```

The phones' kept payments, by key: {'lina': ['birka:credit-pending:bce81681-3a61-46b3-a8cc-9ea92824afb0:dc1b5c0b-5996-4878-9242-30a96aa20e2e:dd1b8953-74e4-4443-9daf-3641970ef2dd'], 'sonia': ['birka:credit-pending:bce81681-3a61-46b3-a8cc-9ea92824afb0:0679edc6-c809-4d3e-b44a-a940d6981cb1:dd1b8953-74e4-4443-9daf-3641970ef2dd']}

- held: 01:53:11 each payment kept, never sent: «Внесок ще не підтверджено»; Ганна Платна owes 1500.00

# Part 3. On the old database: step 8's list and whose row was made since the night; the old server lost; restoring for real on a new server, Соня's row made again with the same id

**7. Erasures on request since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-12 23:53:07.046819+00'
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
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-12 23:53:07.046819+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-12 23:53:07.818438+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000405}
2026-12-12 23:53:08.599859+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000499}
```

**Beside 8: whose row was made since the night, and its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id || ' ' || id::text FROM app_user
WHERE created_at > '2026-12-12 23:53:07.046819+00'
ORDER BY created_at;
SQL
```

```
700000405 dc1b5c0b-5996-4878-9242-30a96aa20e2e
700000499 0679edc6-c809-4d3e-b44a-a940d6981cb1
```

- held: 8 lists both grants; both rows made since the night, each the id its phone keeps the payment under (`700000405 dc1b5c0b-5996-4878-9242-30a96aa20e2e / 700000499 0679edc6-c809-4d3e-b44a-a940d6981cb1`)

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
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

- held: restoring for real's steps 1-2: `birka-20261212T235306Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

The new server: a fresh clone at the same commit, the old `.env` (from the password manager), `birka.dump` copied into `infra/backups/`; built as the install's step 3 builds.

**3. The build** — held (exit 0, 1.4 s)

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
Container birka-kept-check-ops-run-104377a03bdf Creating 
 Container birka-kept-check-ops-run-104377a03bdf Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-kept-check-ops-run-c47d8970b1bf Creating 
 Container birka-kept-check-ops-run-c47d8970b1bf Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Before 8: Соня's row made again, the same id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
INSERT INTO app_user (id, telegram_user_id, display_name) VALUES ('0679edc6-c809-4d3e-b44a-a940d6981cb1', 700000499, 'Соня');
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
Container birka-kept-check-api-run-962b8ae6a187 Creating 
 Container birka-kept-check-api-run-962b8ae6a187 Created 
2026-12-12 23:53:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=916db1f9-faa4-4f95-a1f4-4cff73e03b50 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**8, before step 6: Соня's grant made again, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000499 --store MAIN --role SELLER --name "Соня"
```

```
Container birka-kept-check-api-run-0fb118d81832 Creating 
 Container birka-kept-check-api-run-0fb118d81832 Created 
2026-12-12 23:53:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=1a9eb5da-6789-42b0-add4-b3148fb7a0ba role=SELLER
granted: 700000499 is SELLER in MAIN
```

**6. Start** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Network birka-kept-check_edge Creating 
 Volume birka-kept-check_caddy_data Creating 
 Volume birka-kept-check_caddy_config Creating 
 Container birka-kept-check-api-1 Creating 
 Volume birka-kept-check_web_dist Creating 
 Container birka-kept-check-backup-watch-1 Creating 
 Volume birka-kept-check_caddy_config Created 
 Volume birka-kept-check_web_dist Created 
 Container birka-kept-check-web-1 Creating 
 Volume birka-kept-check_caddy_data Created 
 Network birka-kept-check_edge Created 
 Container birka-kept-check-api-1 Created 
 Container birka-kept-check-web-1 Created 
 Container birka-kept-check-caddy-1 Creating 
 Container birka-kept-check-backup-watch-1 Created 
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
700000405 c1376e1b-74f2-4e97-830c-9f7677496cd2, 700000499 0679edc6-c809-4d3e-b44a-a940d6981cb1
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

- held: the new server runs `1a8a2bb`, Ганна Платна owes 1 500 as the night left her; Соня's row has the id it had, Ліна's a new one (`700000405 c1376e1b-74f2-4e97-830c-9f7677496cd2, 700000499 0679edc6-c809-4d3e-b44a-a940d6981cb1`)

# Part 4. Ліна's page back on the network; then the app opened again from the bot

Ліна's page back on the network: it asked ['GET /api/v1/ready 200', 'POST /api/v1/credits/218281c5-b12e-405f-b55d-554ffd2bdde3/payments 401', 'GET /api/v1/cash/drawer 401', 'GET /api/v1/credits/customers 401']; it says `Бірка Вхід через Telegram Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.`.

Opened again: it asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/catalog/stock-options 200']; it says `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Ліна Продати Повернути Внесок Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S 6 M 8 L 6 XL 12 Лоран шоколад шоколад M 12 L 21 Марсель чорний чорний 48 4 50 4 52 4 Кошик порожній — знайдіть модель угорі.`; keeps ['birka:credit-pending:bce81681-3a61-46b3-a8cc-9ea92824afb0:dc1b5c0b-5996-4878-9242-30a96aa20e2e:dd1b8953-74e4-4443-9daf-3641970ef2dd']; Ганна Платна owes 1500.00

- held: Ліна's token refused (401), «Незавершене збережено.»; opened again, signed in anew, her payment neither shown nor sent, still kept under the old row; Ганна Платна owes 1500.00

# Part 5. Соня's page back on the network

Соня's page left open, back on the network: ['POST /api/v1/credits/218281c5-b12e-405f-b55d-554ffd2bdde3/payments 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Внесок записано один раз" [level=3]']; keeps []

- held: Соня's payment sent once to the new server and recorded once: Ганна Платна owes 1300.00; her phone keeps nothing; no sign-in asked: sent ['POST /api/v1/credits/218281c5-b12e-405f-b55d-554ffd2bdde3/payments 201']

The pages' console errors: {'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()'], 'sonia': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
