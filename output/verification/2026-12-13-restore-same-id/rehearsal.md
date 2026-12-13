# Rehearsal (a reading for № 105 (b)): a person given a role after the night, made again under the same row

Main, `1a8a2bb`; started 2026-12-13 01:43:19 Kyiv. Compose project `birka-kept-check`, one server at a time, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 2.3 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.3 s)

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
2026-12-12 23:43:37 [info     ] people.granted                 [app.modules.identity.people] membership_id=7d2bbdc5-8887-4c8d-9cee-6e969756f4d6 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-cff376f35e7c Creating 
 Container birka-kept-check-api-run-cff376f35e7c Created 
2026-12-12 23:43:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=bdf640b2-a1b4-4099-8f4b-580f231e5adf role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-d7b0acf35669 Creating 
 Container birka-kept-check-api-run-d7b0acf35669 Created 
2026-12-12 23:43:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=838f886a-1e33-46e7-9c57-943c0f84dc86 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-af7d3eb3e1cf Creating 
 Container birka-kept-check-api-run-af7d3eb3e1cf Created 
2026-12-12 23:43:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=48e51ce7-4f0b-4cf3-9350-321328f0399f role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-ba2cdace76fa Creating 
 Container birka-kept-check-api-run-ba2cdace76fa Created 
2026-12-12 23:43:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=f7146bcd-2ec2-4d2d-93b8-749f06809017 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-f80ba4cb68cf Creating 
 Container birka-kept-check-api-run-f80ba4cb68cf Created 
2026-12-12 23:43:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=d5a2764d-24a5-40a7-9161-afa5bbd536f8 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-5a64c965e65c Creating 
 Container birka-kept-check-api-run-5a64c965e65c Created 
2026-12-12 23:43:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=1847c299-22f2-4187-8e69-475163d61fd5 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-f6dd2a193a1b Creating 
 Container birka-kept-check-api-run-f6dd2a193a1b Created 
2026-12-12 23:43:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=165db354-f8b6-441a-bad8-922d0cdc8406 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
d558bde2-ae7e-4d32-93e9-17b0dbbc1179
```

Used through the API: three models; two Лоран шоколад L into «Спільний склад».

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-caca73291a53 Creating 
 Container birka-kept-check-ops-run-caca73291a53 Created 
{"started_at": "2026-12-12T23:43:44.842550+00:00", "ok": true, "problems": [], "archive": "birka-20261212T234344Z.dump.age", "bytes": 372732, "rows": 199, "drill": {"ok": true, "restore_seconds": 0.188, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T23:43:45.328684+00:00"}
{
  "started_at": "2026-12-12T23:43:44.842550+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T234344Z.dump.age",
  "bytes": 372732,
  "rows": 199,
  "drill": {
    "ok": true,
    "restore_seconds": 0.188,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T23:43:45.328684+00:00"
}
```

**The night's time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-12 23:43:45.687933+00
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-same-id-1213/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-same-id-1213/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261212T234344Z

# Part 2. After the night: Ліна granted; Віра and Ліна open the app for the first time; Ліна's sale's answer lost

**Ліна, a seller of MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-ee59b16fc412 Creating 
 Container birka-kept-check-api-run-ee59b16fc412 Created 
2026-12-12 23:43:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=32bd7023-193f-4f83-b342-f5166a6f9346 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**The old server's sales after the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
1
```

Ліна's kept sales, by key: ['birka:sale-pending:ce8df12d-2595-4ff5-b50e-54842efd9a21:b8b0d9fe-e28f-4ff8-aba6-761a7ebcad3c:8a08a6cd-fb58-432b-8083-5af43ac061a0']

- held: 01:43:49 Ліна's sale recorded on the old server, its answer lost, kept: «Продаж ще не підтверджено»

# Part 3. On the old server's database: steps 7 and 8's lists, and the people whose row was made since the night

**7. Erasures on request since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-12 23:43:45.687933+00'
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
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-12 23:43:45.687933+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-12 23:43:46.428457+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000405}
```

**Beside 8: whose row was made since the night, and its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id || ' ' || id::text FROM app_user
WHERE created_at > '2026-12-12 23:43:45.687933+00'
ORDER BY created_at;
SQL
```

```
700000405 b8b0d9fe-e28f-4ff8-aba6-761a7ebcad3c
```

- held: Ліна's row alone was made since the night, its id the one her phone keeps the sale under; Віра's first sign-in made none (`700000405 b8b0d9fe-e28f-4ff8-aba6-761a7ebcad3c`)

# Part 4. The old server lost; restoring for real (backup runbook) on a new server, Ліна's row made again with the same id before step 8's grant and step 6

**The old server is lost, its volumes too** — held (exit 0, 1.1 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-caddy-1 Stopped 
 Container birka-kept-check-caddy-1 Removing 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-caddy-1 Removed 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-web-1 Stopping 
 Container birka-kept-check-web-1 Stopped 
 Container birka-kept-check-web-1 Removing 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

- held: restoring for real's steps 1-2: `birka-20261212T234344Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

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
Container birka-kept-check-ops-run-71b4dfebf5bc Creating 
 Container birka-kept-check-ops-run-71b4dfebf5bc Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-kept-check-ops-run-9eaf37a0c9af Creating 
 Container birka-kept-check-ops-run-9eaf37a0c9af Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Before 8: Ліна's row made again, the same id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
INSERT INTO app_user (id, telegram_user_id, display_name) VALUES ('b8b0d9fe-e28f-4ff8-aba6-761a7ebcad3c', 700000405, 'Ліна');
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
Container birka-kept-check-api-run-b4d82cf8b8b8 Creating 
 Container birka-kept-check-api-run-b4d82cf8b8b8 Created 
2026-12-12 23:44:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=cda63593-752b-4e88-9e5f-43867870279b role=SELLER
granted: 700000405 is SELLER in MAIN
```

**8, before step 6: `scripts.people list` read to the owner** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-kept-check-api-run-2a66b03d6d42 Creating 
 Container birka-kept-check-api-run-2a66b03d6d42 Created 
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

**The people's rows on the new server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) FROM app_user WHERE telegram_user_id IN (700000431, 700000405);
SQL
```

```
700000405 b8b0d9fe-e28f-4ff8-aba6-761a7ebcad3c, 700000431 d7f3dc7f-3c8a-4c27-ad4a-0892aea4de29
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

- held: the new server runs `1a8a2bb`, the night's sales (0); Ліна's row has the id it had (`700000405 b8b0d9fe-e28f-4ff8-aba6-761a7ebcad3c, 700000431 d7f3dc7f-3c8a-4c27-ad4a-0892aea4de29`)

# Part 5. Ліна's page back on the network

Ліна's page left open, back on the network: ['POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']; keeps []

**The new server's sales after Ліна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
1
```

- held: Ліна's sale sent once to the new server and recorded once (1 sale); her phone keeps nothing; no sign-in asked: sent ['POST /api/v1/sales 201']

The pages' console errors: {'vira': [], 'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
