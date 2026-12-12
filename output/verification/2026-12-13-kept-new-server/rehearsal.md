# Rehearsal: kept work on the phones while the night goes onto a new server

Main, `f1bcbd5`; started 2026-12-13 00:20:44 Kyiv. Compose project `birka-kept-check`, one server at a time, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `f1bcbd5`; Ірина's debt; the night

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

**Install step 3, the images, at `f1bcbd5`** — held (exit 0, 1.2 s)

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

**Install step 4 and 8's directory, at `f1bcbd5`** — held (exit 0, 10.3 s)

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
f1bcbd5
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `f1bcbd5`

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
2026-12-12 22:21:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=4d3d5ae0-cc44-45c5-bd35-1a270899f45b role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-995913dc7135 Creating 
 Container birka-kept-check-api-run-995913dc7135 Created 
2026-12-12 22:21:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=ef5776ac-19ee-4e88-aa9b-0373a385356e role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-3581784b58cd Creating 
 Container birka-kept-check-api-run-3581784b58cd Created 
2026-12-12 22:21:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=57be6224-a050-4d7e-9f11-240503ce5825 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-3bcca88f1410 Creating 
 Container birka-kept-check-api-run-3bcca88f1410 Created 
2026-12-12 22:21:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=cde21857-6bf3-48e3-9a8f-a03b67ba57b6 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-037827a21ddd Creating 
 Container birka-kept-check-api-run-037827a21ddd Created 
2026-12-12 22:21:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=4e3987b5-81ac-4489-9be3-14a6398c253c role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-6db6ec266343 Creating 
 Container birka-kept-check-api-run-6db6ec266343 Created 
2026-12-12 22:21:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=d789d4ec-d4f2-4d18-b056-6568eca8f2b5 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-31c3c3eadfef Creating 
 Container birka-kept-check-api-run-31c3c3eadfef Created 
2026-12-12 22:21:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=936c0ba3-ff6d-4ea7-a94b-65cb2411e75d role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-1fb5826e9494 Creating 
 Container birka-kept-check-api-run-1fb5826e9494 Created 
2026-12-12 22:21:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=c5750ede-d6c0-49cd-bc75-d4c107fa8c86 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
87e2ef1e-d3eb-4be0-b6b9-964e9254bb06
```

Used through the API: three models; three Лоран бежевий M and two Лоран шоколад L into «Спільний склад»; Ірина Винна buys Лоран шоколад L, 2 000, 500 paid now.

Оксана and Дарина, sellers of MAIN, open the app: signed in on the old server.

**The night (cron's command, by hand)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-40bf42f5695d Creating 
 Container birka-kept-check-ops-run-40bf42f5695d Created 
{"started_at": "2026-12-12T22:21:09.440653+00:00", "ok": true, "problems": [], "archive": "birka-20261212T222109Z.dump.age", "bytes": 375562, "rows": 210, "drill": {"ok": true, "restore_seconds": 0.192, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T22:21:09.945752+00:00"}
{
  "started_at": "2026-12-12T22:21:09.440653+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T222109Z.dump.age",
  "bytes": 375562,
  "rows": 210,
  "drill": {
    "ok": true,
    "restore_seconds": 0.192,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T22:21:09.945752+00:00"
}
```

**The night's time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-12 22:21:10.303832+00
```

**The night's sales** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
1
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-new-server-1212g/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-new-server-1212g/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261212T222109Z: one sale, Ірина Винна owes 1 500

# Part 2. After the night: Оксана's sale, its answer lost; Дарина's 300 from Ірина with no network

**The old server's sales after the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
2
```

- held: 00:21:11 Оксана's sale recorded on the old server, its answer lost (201), kept: «Продаж ще не підтверджено»; Дарина's payment kept, never sent: «Внесок ще не підтверджено»; the old server holds 2 sales, Ірина Винна owes 1500.00

# Part 3. Steps 7 and 8's lists on the old server's database; the old server lost; restoring for real (backup runbook), steps 1-6, on a new server

**7. Erasures on request since the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-12 22:21:10.303832+00'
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
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-12 22:21:10.303832+00'
ORDER BY a.created_at;
SQL
```

```

```

- held: 7 and 8: nobody erased on request, no access changed since the night: nothing to make again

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
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

- held: restoring for real's steps 1-2: `birka-20261212T222109Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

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
Container birka-kept-check-ops-run-f6d885963b79 Creating 
 Container birka-kept-check-ops-run-f6d885963b79 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-kept-check-ops-run-5fbbd765b9e2 Creating 
 Container birka-kept-check-ops-run-5fbbd765b9e2 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**8, before step 6: `scripts.people list` read to the owner, as the night left them** — held (exit 0, 0.7 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-kept-check-api-run-e85abb801ef9 Creating 
 Container birka-kept-check-api-run-e85abb801ef9 Created 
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
 Volume birka-kept-check_caddy_config Creating 
 Container birka-kept-check-backup-watch-1 Creating 
 Volume birka-kept-check_caddy_data Creating 
 Container birka-kept-check-api-1 Creating 
 Volume birka-kept-check_caddy_data Created 
 Volume birka-kept-check_web_dist Created 
 Container birka-kept-check-web-1 Creating 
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
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

**6. The plaintext dump deleted once the shop runs** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

**The new server's sales** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
1
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
f1bcbd5
0041_first_days_mark.py
0041_first_days_mark
```

- held: the new server runs `f1bcbd5`: the night's sale, not Оксана's; Ірина Винна owes 1500.00

# Part 4. Each page back on the network, its sign-in as it was

Оксана's page left open, back on the network: ['POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']; keeps []

**The new server's sales after Оксана's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
2
```

- held: Оксана's sale sent once to the new server and recorded once (2 sales); her phone keeps nothing; no sign-in asked: sent ['POST /api/v1/sales 201']

Дарина's page left open, back on the network: ['POST /api/v1/credits/282a821e-5fda-4040-b1ba-9a32648031ef/payments 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Внесок записано один раз" [level=3]']; keeps []

- held: Дарина's payment sent once to the new server and recorded once: Ірина Винна owes 1200.00; her phone keeps nothing; no sign-in asked: sent ['POST /api/v1/credits/282a821e-5fda-4040-b1ba-9a32648031ef/payments 201']

Оксана's page: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продаж записано один раз Разом 2 000,00 грн готівкою. Зрозуміло Продати Повернути Внесок Сервер знову відповідає: продажі з паперу можна вносити. Внесіть їх до закриття каси. Вношу продаж з паперу Пізніше Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S 6 M 10 L 6 XL 12 Лоран шоколад шоколад M 12 L 21 Марсель чорний чорний 48 4 50 4 52 4 Кошик порожній — знайдіть модель угорі.`

Дарина's page: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Дарина Внесок записано один раз Готівка 300,00 грн Внесок 300,00 грн готівкою. Ірина Винна: залишок боргу 1 200,00 грн. Зрозуміло Продати Повернути Внесок Ім’я або телефон ІВ Ірина Винна 0671110003 · Лоран шоколад шоколад × 1 1 200,00 грн`

The pages' console errors: {'oksana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'daryna': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
