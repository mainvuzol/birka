# Rehearsal: an invoice's set-off and its write-off kept, each phone opened before going back whole

Main, `d9877b7`; started 2026-12-19 14:08:30 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets, the tests' fake bot token. The server's shell has a home of its own. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

# Part 1. Installed at main, `d9877b7`; «Зоря» and «Фортуна» added, two of «Лоран шоколад» L returned to «Зоря»; the backup taken before an update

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

**Install step 3, the images, at `d9877b7`** — held (exit 0, 4.2 s)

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

**Install step 4 and 8's directory, at `d9877b7`** — held (exit 0, 10.4 s)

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
d9877b7
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `d9877b7`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.7 s)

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
2026-12-19 12:08:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=d655948c-bf4b-4832-b2a7-ab6bee38247e role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-050d4829096e Creating 
 Container birka-kept-check-api-run-050d4829096e Created 
2026-12-19 12:08:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=d9e9181e-1ef1-47fc-a2f4-ce06d4d65e6c role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-d1608b4aabef Creating 
 Container birka-kept-check-api-run-d1608b4aabef Created 
2026-12-19 12:08:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=930d73db-5880-4f79-b8e5-fec3ba54cfdb role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-3b540f7986c5 Creating 
 Container birka-kept-check-api-run-3b540f7986c5 Created 
2026-12-19 12:08:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=9bd34709-1b2a-4d5c-b653-42bdb1251327 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-9ff4a6871f27 Creating 
 Container birka-kept-check-api-run-9ff4a6871f27 Created 
2026-12-19 12:08:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=b2b2b1a5-29ce-4660-9084-2a48db66856a role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e942baad9f1d Creating 
 Container birka-kept-check-api-run-e942baad9f1d Created 
2026-12-19 12:08:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=91a3fc64-3516-43ee-9439-72c68a3e4615 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-f28f79cc3ba5 Creating 
 Container birka-kept-check-api-run-f28f79cc3ba5 Created 
2026-12-19 12:08:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=e5b0f709-fe5e-4fd4-8cd5-cc8f6fe6e9f6 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-3eec285993e2 Creating 
 Container birka-kept-check-api-run-3eec285993e2 Created 
2026-12-19 12:08:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=870917b2-ac30-45f8-a11a-408f3a097d36 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
788abe8d-e0a0-4870-910b-952502cc5fda
```

**The update block's first line, as printed: the backup before the update** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-650a7d6876b4 Creating 
 Container birka-kept-check-ops-run-650a7d6876b4 Created 
{"started_at": "2026-12-19T12:08:59.084655+00:00", "ok": true, "problems": [], "archive": "birka-20261219T120859Z.dump.age", "bytes": 373335, "rows": 203, "drill": {"ok": true, "restore_seconds": 0.213, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T12:08:59.643725+00:00"}
```

**Its time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-19 12:09:00.052708+00
```

**What the backup holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'returns', count(*) FROM supplier_return
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'set-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'SET_OFF'
UNION ALL SELECT 'write-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'WRITE_OFF';
SQL
```

```
returns|1
invoices|0
set-offs|0
write-offs|0
```

**The owner's computer collects it** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-set-off-write-off-before-going-back-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-set-off-write-off-before-going-back-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the backup before the update, `birka-20261219T120859Z`, on the owner's computer: the return, no invoice: {'returns': 1, 'invoices': 0, 'set-offs': 0, 'write-offs': 0}

# Part 2. After the backup: the owner records «Зоря»'s invoice of 3 000 and «Фортуна»'s of 2 000; kept, never sent: Олена sets 1 000 of the return off against «Зоря»'s, the owner writes off «Фортуна»'s

**What the server being left holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'returns', count(*) FROM supplier_return
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'set-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'SET_OFF'
UNION ALL SELECT 'write-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'WRITE_OFF';
SQL
```

```
returns|1
invoices|2
set-offs|0
write-offs|0
```

- held: kept, never sent: Олена's set-off of 1 000 on «Зоря»'s invoice, the owner's write-off of «Фортуна»'s: [('Олена', ['supplier-invoice-pending']), ('Власниця', ['supplier-invoice-pending'])]; the server being left: {'returns': 1, 'invoices': 2, 'set-offs': 0, 'write-offs': 0}

# Part 3. Every phone opened before going back: each back on the network, the app opened again from the bot, on the server being left

Олена's app opened again: settled by itself False; it sent ['POST /api/v1/auth/telegram 200']; it says ['- heading "Накладні" [level=1]', '- heading "Залік ще не підтверджено" [level=3]']; keeps ['supplier-invoice-pending']

Олена: «Перевірити результат заліку» on the screen the app opened on, pressed: settled True; it sent ['POST /api/v1/supplier-invoices/f47fb561-0388-4f74-974c-76ab5b959484/set-offs 201']; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Залік записано один раз" [level=3]']; keeps []

Власниця's app opened again: settled by itself False; it sent ['POST /api/v1/auth/telegram 200']; it says ['- heading "Накладні" [level=1]', '- heading "Списання ще не підтверджено" [level=3]']; keeps ['supplier-invoice-pending']

Власниця: «Перевірити результат списання» on the screen the app opened on, pressed: settled True; it sent ['POST /api/v1/supplier-invoices/9835fecc-0b43-4ae7-a186-50ec8f43772e/write-off 200']; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Списання записано один раз" [level=3]']; keeps []

**What the server being left holds before going back** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'returns', count(*) FROM supplier_return
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'set-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'SET_OFF'
UNION ALL SELECT 'write-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'WRITE_OFF';
SQL
```

```
returns|1
invoices|2
set-offs|1
write-offs|1
```

- held: Олена's set-off is not sent by opening the app (G11); «Перевірити результат заліку», found on the screen the app opened on and pressed, sends it once and it is recorded: ['- heading "Накладні" [level=1]', '- status:', '- heading "Залік записано один раз" [level=3]']; {'returns': 1, 'invoices': 2, 'set-offs': 1, 'write-offs': 1}

- held: Власниця's write-off is not sent by opening the app (G11); «Перевірити результат списання», found on the screen the app opened on and pressed, sends it once and it is recorded: ['- heading "Накладні" [level=1]', '- status:', '- heading "Списання записано один раз" [level=3]']; {'returns': 1, 'invoices': 2, 'set-offs': 1, 'write-offs': 1}

# Part 4. Going back whole on the same server, from the backup taken before the update, by the server runbook's block

- held: restoring for real's steps 1-2: `birka-20261219T120859Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**The copy, from the owner's computer** — held (exit 0, 0.0 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-set-off-write-off-before-going-back-1219/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

**The block, to its first `# here`: the state being left kept; the code the backup was taken with; nothing writes** — held (exit 0, 4.2 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-set-off-write-off-before-going-back-1219/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-set-off-write-off-before-going-back-1219/server/srv/birka checkout d9877b7   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-set-off-write-off-before-going-back-1219/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-backup-watch-1 Stopping 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-api-1 Stopped
```

**At its first `# here`: step 7's first query** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-19 12:09:00.052708+00'
ORDER BY created_at;
SQL
```

```

```

**At its first `# here`: step 8's query** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-19 12:09:00.052708+00'
ORDER BY a.created_at;
SQL
```

```

```

**The block, to its second `# here`: the database removed, restored, its rights** — held (exit 0, 6.8 s)

```sh
docker compose rm -sf db && docker volume rm birka-kept-check_db_data   # the database, and every row since the backup
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
```

```
 Container birka-kept-check-db-1 Starting 
 Container birka-kept-check-db-1 Started 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-7d82689b3d1d Creating 
 Container birka-kept-check-ops-run-7d82689b3d1d Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**The block, its end: started** — held (exit 0, 2.8 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready
```

```
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**«Delete `birka.dump`, here»** — held (exit 0, 0.1 s)

```sh
rm ~/birka.dump
```

```

```

**What the server holds, gone back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'returns', count(*) FROM supplier_return
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'set-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'SET_OFF'
UNION ALL SELECT 'write-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'WRITE_OFF';
SQL
```

```
returns|1
invoices|0
set-offs|0
write-offs|0
```

- held: steps 7 and 8 list nothing since the backup; gone back, the server holds the backup's: {'returns': 1, 'invoices': 0, 'set-offs': 0, 'write-offs': 0}

# Part 5. Both phones opened again from the bot, on the server gone back

Олена: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/orders 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/closes 200', 'GET /api/v1/snapshots 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/stocktakes 200']; it says ['- heading "Сьогодні" [level=1]', '- status', '- heading "Сьогодні досі" [level=2]', '- heading "Вас нічого не чекає." [level=2]']; keeps []

Власниця: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/orders 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/stock-locations 200']; it says ['- heading "Сьогодні" [level=1]', '- status', '- heading "Сьогодні досі" [level=2]', '- heading "Магазин на Ринку" [level=3]', '- heading "Магазин у ТЦ" [level=3]']; keeps []

**The server, the phones opened** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'returns', count(*) FROM supplier_return
UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice
UNION ALL SELECT 'set-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'SET_OFF'
UNION ALL SELECT 'write-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'WRITE_OFF';
SQL
```

```
returns|1
invoices|0
set-offs|0
write-offs|0
```

- held: neither phone is held: each keeps nothing, sends nothing but its sign-in, gets no «not found»; the server holds the backup's

The pages' console errors: {'olena': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'owner': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
