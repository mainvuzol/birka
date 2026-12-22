# The Ukrainian page, followed — copy

Started 2026-12-22 23:27:14 EET. Test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

# The shop, installed and used on `5a07375`

**Install step 2** — held (exit 0, 0.0 s)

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

**Install steps 3, 4 and 8's directory** — held (exit 0, 11.9 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

**Install steps 6 and 7** — held (exit 0, 1.6 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER
```

```
 Container birka-edge-check-api-run-0a0c3af228dd Created 
seed complete for organization dfe86175-4950-47cc-bf4c-da9a9a3ec936
 Container birka-edge-check-api-run-a775065dab54 Creating 
 Container birka-edge-check-api-run-a775065dab54 Created 
2026-12-22 21:27:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=eb06d863-b1b8-4578-b323-a32454a85080 role=SELLER
granted: 700000402 is SELLER in MAIN
```

- held: a sale before anything moves (201)

**The night** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops
```

```
 Container birka-edge-check-ops-run-08fbe2ef4c61 Creating 
 Container birka-edge-check-ops-run-08fbe2ef4c61 Created 
{"started_at": "2026-12-22T21:27:30.879497+00:00", "ok": true, "problems": [], "archive": "birka-20261222T212730Z.dump.age", "bytes": 373483, "rows": 179, "drill": {"ok": true, "restore_seconds": 0.212, "failed": [], "dropped_leftovers": []}, "earlier_checked": 0, "pruned": [], "finished_at": "2026-12-22T21:27:31.387705+00:00"}
```

# Після копії: продаж, загублений телефон, нова людина, стерта покупчиня

- held: a sale after the copy (201)

**The seller's lost phone** — held (exit 0, 1.0 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
```

```
Container birka-edge-check-api-run-1b4e7935b726 Creating 
 Container birka-edge-check-api-run-1b4e7935b726 Created 
2026-12-22 21:27:32 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=30749252 user_id=2800aa6c-0a01-479a-a78f-4ceadcf0e7b0
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**A person given a role** — held (exit 0, 1.0 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000403 --store MAIN --role SELLER
```

```
2026-12-22 21:27:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=f1dd31dd-69be-4536-8b0b-7d3090fc52f1 role=SELLER
granted: 700000403 is SELLER in MAIN
```

- held: the lost phone is refused, before going back

# 3. Відкрити копію, на комп’ютері власника

```sh
age --decrypt -i birka-backup-key.txt -o birka.dump birka-20261222T212730Z.dump.age
shasum -a 256 birka.dump        # те саме, що "archive_sha256" у birka-20261222T212730Z.json
ssh <ви>@<сервер> 'umask 077 && cat > ~/birka.dump' < birka.dump
```


- held: opened by the owner's key, its sum the drilled one's; the server's copy is whole, `600`

# 3б. На цьому самому сервері

**Крок 1** — held (exit 0, 5.5 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka/infra
docker compose --profile ops run --rm ops       # те, що залишаєте
git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka checkout 5a07375
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # не вдалося — зупиніться: далі база зникає
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # ніхто не пише
```

```
#16 exporting layers done
#16 exporting manifest sha256:27f5a1e574f9d39b9acde58913dbecd8021114c06c056d1f7ef2dc4f3b4fd2d0 done
#16 exporting config sha256:33305733204513105dda2d6ac985b3dce440fd447eee77db52f3a90edf651f63 done
#16 exporting attestation manifest sha256:b69fc6f0e1beb82bbdc7d3c56acbe49b126b25ef04cbd5f61e8ee7c0dba97634 done
#16 exporting manifest list sha256:7aa103d27dc276e33b85f87f6b20ec2e16a3ab36a0dfbeeb580433042bdb3f70 done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 unpacking to docker.io/library/birka-edge-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Container birka-edge-check-backup-watch-1 Stopping 
 Container birka-edge-check-api-1 Stopping 
 Container birka-edge-check-backup-watch-1 Stopped 
 Container birka-edge-check-api-1 Stopped
```

**Крок 2: зміни доступу** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-22 21:27:31+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-22 21:27:32.458133+00|people.signed_out||{"session_epoch": 30749252, "telegram_user_id": 700000402}
2026-12-22 21:27:33.518748+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000403}
```

**Крок 2: стерті** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-22 21:27:31+00'
ORDER BY created_at;
SQL
```

```
f76d1834-dd76-445e-bfd9-39509937999a|2026-12-22 21:27:31.693166+00
```

- held: step 2's two lists name the sign-out, the new role and the erased customer

**Крок 3** — held (exit 0, 6.9 s)

```sh
docker compose rm -sf db && docker volume rm birka-edge-check_db_data   # база й усе, що після копії
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # у копії прав немає
```

```
 Container birka-edge-check-db-1 Removed 
birka-edge-check_db_data
 Volume birka-edge-check_db_data Creating 
 Volume birka-edge-check_db_data Created 
 Container birka-edge-check-db-1 Creating 
 Container birka-edge-check-db-1 Created 
 Container birka-edge-check-db-1 Starting 
 Container birka-edge-check-db-1 Started 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-ops-run-50fa2ec615f2 Creating 
 Container birka-edge-check-ops-run-50fa2ec615f2 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Крок 4: загублений телефон** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
```

```
Container birka-edge-check-api-run-307149213931 Creating 
 Container birka-edge-check-api-run-307149213931 Created 
2026-12-22 21:27:47 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=30749267 user_id=2800aa6c-0a01-479a-a78f-4ceadcf0e7b0
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Крок 4: список людей** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-edge-check-api-run-10ce8129ce87 Creating 
 Container birka-edge-check-api-run-10ce8129ce87 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

- held: the list is the night's: the new person is not in it

**Крок 5** — held (exit 0, 2.8 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready
```

```
Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

- held: the lost phone is refused from the first answer

- held: stock, sales and the debt are the night's; the sale after it is gone

**Стерті: імена** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id, customer_name FROM customer_credit WHERE id IN ('f76d1834-dd76-445e-bfd9-39509937999a');
SQL
```

```
f76d1834-dd76-445e-bfd9-39509937999a|Марія Пізня
```

- held: the erased name is back

**Стерті: ще раз** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id, customer_name FROM customer_credit WHERE id IN ('f76d1834-dd76-445e-bfd9-39509937999a');
SQL
```

```
f76d1834-dd76-445e-bfd9-39509937999a|
```

- held: and erased again by the owner

- held: a sale on the restored server (201)

# 3а. На новому сервері

**The old server is gone** — held (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

```sh
age --decrypt -i birka-backup-key.txt -o birka.dump birka-20261222T212730Z.dump.age
shasum -a 256 birka.dump        # те саме, що "archive_sha256" у birka-20261222T212730Z.json
ssh <ви>@<сервер> 'umask 077 && cat > ~/birka.dump' < birka.dump
```


- held: the same copy, on the new server

**Крок 2** — held (exit 0, 7.1 s)

```sh
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-guide-1222/new-server/srv/birka rev-parse --short HEAD)
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
```

```
#16 unpacking to docker.io/library/birka-edge-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Network birka-edge-check_data Creating 
 Volume birka-edge-check_db_data Creating 
 Volume birka-edge-check_db_data Created 
 Network birka-edge-check_data Created 
 Container birka-edge-check-db-1 Creating 
 Container birka-edge-check-db-1 Created 
 Container birka-edge-check-db-1 Starting 
 Container birka-edge-check-db-1 Started 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy
```

**Крок 3** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
```

```

```

- held: no line in the answer: it held, as the page says

**Крок 4** — held (exit 0, 1.7 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
Container birka-edge-check-ops-run-2d60d29d4dbd Creating 
 Container birka-edge-check-ops-run-2d60d29d4dbd Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-edge-check-ops-run-6cf93a53fc47 Creating 
 Container birka-edge-check-ops-run-6cf93a53fc47 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Крок 5: загублений телефон** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
```

```
Network birka-edge-check_edge Creating 
 Network birka-edge-check_edge Created 
 Container birka-edge-check-api-run-87d1ff8c0bdf Creating 
 Container birka-edge-check-api-run-87d1ff8c0bdf Created 
2026-12-22 21:28:04 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=30749284 user_id=2800aa6c-0a01-479a-a78f-4ceadcf0e7b0
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Крок 6** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready
```

```
 Container birka-edge-check-caddy-1 Creating 
 Container birka-edge-check-caddy-1 Created 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

- held: the lost phone is refused here too

- held: stock, sales and the debt are the night's

- held: a sale on the new server (201)

**Крок 8** — held (exit 0, 3.9 s)

```sh
mkdir -p backups
docker compose --profile ops run --rm ops         # перша ніч нового сервера
docker compose run --rm backup-watch python -m scripts.backup_watch --status   # "OK", код 0
```

```
Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-ops-run-d1539515961a Creating 
 Container birka-edge-check-ops-run-d1539515961a Created 
{"started_at": "2026-12-22T21:28:09.060111+00:00", "ok": true, "problems": [], "archive": "birka-20261222T212809Z.dump.age", "bytes": 374953, "rows": 185, "drill": {"ok": true, "restore_seconds": 0.217, "failed": [], "dropped_leftovers": []}, "earlier_checked": 0, "pruned": [], "finished_at": "2026-12-22T21:28:09.571987+00:00"}
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-run-574a55573067 Creating 
 Container birka-edge-check-backup-watch-run-574a55573067 Created 
{"state": "OK", "checked_at": "2026-12-22T21:28:11.258381+00:00", "latest": {"finished_at": "2026-12-22T21:28:09.571987+00:00", "ok": true, "archive": "birka-20261222T212809Z.dump.age", "problems": []}}
```

- held: the first night here: `OK`

**Removed** — ran (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Network birka-edge-check_outside Removed 
 Network birka-edge-check_data Removed 
 Network birka-edge-check_edge Removed
```

## Findings

None.
