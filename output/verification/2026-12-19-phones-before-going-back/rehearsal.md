# Rehearsal: every phone opened before going back whole; the old database gone with a sale kept by a person given a role after the night

Main, `e70f298`; started 2026-12-19 11:38:49 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets, the tests' fake bot token. The server's shell has a home of its own. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage logged by its keys alone.

# Part 1. Installed at main, `e70f298`; the backup taken before an update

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

**Install step 3, the images, at `e70f298`** — held (exit 0, 11.0 s)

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

**Install step 4 and 8's directory, at `e70f298`** — held (exit 0, 10.8 s)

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
e70f298
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `e70f298`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.5 s)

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
2026-12-19 09:39:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=5454c216-f73a-401e-8b59-132a91cc1ea6 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-99fd7c74e3cb Creating 
 Container birka-kept-check-api-run-99fd7c74e3cb Created 
2026-12-19 09:39:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=747e46e3-26c3-41fa-9caa-dcbe4786364a role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-b737691892b2 Creating 
 Container birka-kept-check-api-run-b737691892b2 Created 
2026-12-19 09:39:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=ad1899a0-f0de-45e8-8ec0-437e1c627b05 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-54f32bbda762 Creating 
 Container birka-kept-check-api-run-54f32bbda762 Created 
2026-12-19 09:39:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=eddfd74a-95c4-45d3-8a6f-a52bfb3328e0 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-6f9c8840dc9c Creating 
 Container birka-kept-check-api-run-6f9c8840dc9c Created 
2026-12-19 09:39:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=331bd6c7-075d-47c4-a5c1-6e275f6ba636 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-aefe22d74faf Creating 
 Container birka-kept-check-api-run-aefe22d74faf Created 
2026-12-19 09:39:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=581f11bb-3c75-41dd-a03c-c8c47d26bcdc role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-24741a5da9f3 Creating 
 Container birka-kept-check-api-run-24741a5da9f3 Created 
2026-12-19 09:39:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=963d568d-7f54-4baf-9fec-925b3d57d440 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-945525746276 Creating 
 Container birka-kept-check-api-run-945525746276 Created 
2026-12-19 09:39:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=2b0f2667-4a6f-4ecb-b68c-6c364c1bfe68 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
9507f3c6-c507-4d71-855d-d21007d01fea
```

**The update block's first line, as printed: the backup before the update** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-5812e19bae08 Creating 
 Container birka-kept-check-ops-run-5812e19bae08 Created 
{"started_at": "2026-12-19T09:39:26.343976+00:00", "ok": true, "problems": [], "archive": "birka-20261219T093926Z.dump.age", "bytes": 372258, "rows": 195, "drill": {"ok": true, "restore_seconds": 0.196, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T09:39:26.883916+00:00"}
```

**Its time, for steps 7 and 8** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT now();
SQL
```

```
2026-12-19 09:39:27.258507+00
```

**What the backup holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund
UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry WHERE kind = 'PAYMENT'
UNION ALL SELECT 'stocktakes', count(*) FROM stocktake UNION ALL SELECT 'counts', count(*) FROM stocktake_count;
SQL
```

```
sales|0
refunds|0
credits|0
payments|0
stocktakes|0
counts|0
```

**The owner's computer collects it** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the backup before the update, `birka-20261219T093926Z`, on the owner's computer: {'sales': 0, 'refunds': 0, 'credits': 0, 'payments': 0, 'stocktakes': 0, 'counts': 0}

# Part 2 (B1). After the backup: Ніна sells, Марта buys on credit, Лариса begins a stocktake; then work on each kept on a phone

**What the server being left holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund
UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry WHERE kind = 'PAYMENT'
UNION ALL SELECT 'stocktakes', count(*) FROM stocktake UNION ALL SELECT 'counts', count(*) FROM stocktake_count;
SQL
```

```
sales|2
refunds|0
credits|1
payments|2
stocktakes|1
counts|1
```

- held: kept: Ніна's return of the Лоран бежевий S she sold after the backup, never sent; Віра's 500 on Марта Пізня's debt of after the backup (2 100, 600 paid then), recorded, its answer lost; Лариса's count of Лоран бежевий M, 7, in the stocktake begun after the backup, recorded, its answer lost: [('Ніна', ['return-pending']), ('Віра', ['credit-pending']), ('Лариса', ['stocktake-count-pending'])]; the server being left: {'sales': 2, 'refunds': 0, 'credits': 1, 'payments': 2, 'stocktakes': 1, 'counts': 1}, owed 1000.00

# Part 3 (B1). Every phone opened before going back: each back on the network, the app opened again from the bot, on the server being left

Ніна's app opened again: settled True; it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales/61811332-e91d-4807-b5bc-3eb73c1abe8e/refunds 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Повернення записано один раз" [level=3]', '- heading "Сьогодні" [level=3]']; keeps []

Віра's app opened again: settled True; it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/credits/a60ffece-8a9d-43bb-b945-2e098dbce577/payments 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Внесок записано один раз" [level=3]']; keeps []

Лариса's app opened again: settled True; it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/stocktakes/a95da1bd-08aa-4bec-8d6e-bcedbc6df004/counts 201']; it says ['- heading "Інвентаризація" [level=1]', '- status:', '- heading "Підрахунок записано один раз" [level=3]', '- heading "Триває з 11:39 · Лариса" [level=2]']; keeps []

**What the server being left holds once every phone was opened** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund
UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry WHERE kind = 'PAYMENT'
UNION ALL SELECT 'stocktakes', count(*) FROM stocktake UNION ALL SELECT 'counts', count(*) FROM stocktake_count;
SQL
```

```
sales|2
refunds|1
credits|1
payments|2
stocktakes|1
counts|1
```

- held: each phone settles on the server being left and keeps nothing: Ніна's return recorded; Віра's payment and Лариса's count answered as recorded, not again: {'sales': 2, 'refunds': 1, 'credits': 1, 'payments': 2, 'stocktakes': 1, 'counts': 1}, owed 1000.00

# Part 4 (B1). Going back whole on the same server, from the backup taken before the update, by the server runbook's block

- held: restoring for real's steps 1-2: `birka-20261219T093926Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**The copy, from the owner's computer** — held (exit 0, 0.0 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

**The block, to its first `# here`: the state being left kept; the code the backup was taken with; nothing writes** — held (exit 0, 4.3 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/server/srv/birka checkout e70f298   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/server/srv/birka rev-parse --short HEAD)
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
  AND created_at > '2026-12-19 09:39:27.258507+00'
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
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-19 09:39:27.258507+00'
ORDER BY a.created_at;
SQL
```

```

```

**The block, to its second `# here`: the database removed, restored, its rights** — held (exit 0, 6.9 s)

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
 Container birka-kept-check-ops-run-914474babf34 Creating 
 Container birka-kept-check-ops-run-914474babf34 Created 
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
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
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
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund
UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry WHERE kind = 'PAYMENT'
UNION ALL SELECT 'stocktakes', count(*) FROM stocktake UNION ALL SELECT 'counts', count(*) FROM stocktake_count;
SQL
```

```
sales|0
refunds|0
credits|0
payments|0
stocktakes|0
counts|0
```

- held: steps 7 and 8 list nothing since the backup; gone back, the server holds the backup's: {'sales': 0, 'refunds': 0, 'credits': 0, 'payments': 0, 'stocktakes': 0, 'counts': 0}

# Part 5 (B1). The three phones opened again from the bot, on the server gone back

Ніна: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/catalog/stock-options 200']; it says ['- heading "Продаж" [level=1]']; keeps []

Віра: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/catalog/stock-options 200']; it says ['- heading "Продаж" [level=1]']; keeps []

Лариса: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/damaged-units 200', 'GET /api/v1/orders 200', 'GET /api/v1/credits/summary 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/closes 200', 'GET /api/v1/reports/sales 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/snapshots 200']; it says ['- heading "Сьогодні" [level=1]', '- status', '- heading "Сьогодні досі" [level=2]', '- heading "Вас нічого не чекає." [level=2]']; keeps []

Ніна's till: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Ніна Продати Повернути Внесок Знайти модель Вношу продаж з паперу Лоран бежевий бежевий S 6 M 8 L 6 XL 12 Лоран шоколад шоколад M 12 L 20 Марсель чорний чорний 48 4 50 4 52 4 Кошик порожній — знайдіть модель угорі.`

- held: none of the three phones is held: each keeps nothing, sends nothing but its sign-in, gets no «not found»; Ніна's till opens

# Part 6 (B2). The first night here; then Ліна made a seller of MAIN; Віра and Ліна each sell, the answer lost

**The night (cron's command, by hand)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-86809d503746 Creating 
 Container birka-kept-check-ops-run-86809d503746 Created 
{"started_at": "2026-12-19T09:40:18.792862+00:00", "ok": true, "problems": [], "archive": "birka-20261219T094018Z.dump.age", "bytes": 373186, "rows": 196, "drill": {"ok": true, "restore_seconds": 0.191, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-19T09:40:19.300493+00:00"}
{
  "started_at": "2026-12-19T09:40:18.792862+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261219T094018Z.dump.age",
  "bytes": 373186,
  "rows": 196,
  "drill": {
    "ok": true,
    "restore_seconds": 0.191,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-19T09:40:19.300493+00:00"
}
```

**What the night holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund
UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry WHERE kind = 'PAYMENT'
UNION ALL SELECT 'stocktakes', count(*) FROM stocktake UNION ALL SELECT 'counts', count(*) FROM stocktake_count;
SQL
```

```
sales|0
refunds|0
credits|0
payments|0
stocktakes|0
counts|0
```

**The people's rows at the night** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) FROM app_user WHERE telegram_user_id IN (700000431, 700000405);
SQL
```

```
700000431 e9d653d9-0931-482e-965a-bf9dba26e7e9
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
3 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261219T094018Z: Віра has her row, Ліна none (`700000431 e9d653d9-0931-482e-965a-bf9dba26e7e9`)

**Ліна, a seller of MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-b4b916067607 Creating 
 Container birka-kept-check-api-run-b4b916067607 Created 
2026-12-19 09:40:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=c58c318d-7d03-476d-920f-dad4f1046e06 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**The people's rows before the disk fails** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) FROM app_user WHERE telegram_user_id IN (700000431, 700000405);
SQL
```

```
700000405 66748449-32ca-466d-9a15-abab23e6ef30, 700000431 e9d653d9-0931-482e-965a-bf9dba26e7e9
```

**What the server holds with the two kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund
UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry WHERE kind = 'PAYMENT'
UNION ALL SELECT 'stocktakes', count(*) FROM stocktake UNION ALL SELECT 'counts', count(*) FROM stocktake_count;
SQL
```

```
sales|2
refunds|0
credits|0
payments|0
stocktakes|0
counts|0
```

The phones' kept sales, by key: {'Віра': ['birka:sale-pending:f5d74703-6918-459d-9029-604430721818:e9d653d9-0931-482e-965a-bf9dba26e7e9:eceb6ee3-0d15-4870-9063-7f44d8cb5626'], 'Ліна': ['birka:sale-pending:f5d74703-6918-459d-9029-604430721818:66748449-32ca-466d-9a15-abab23e6ef30:eceb6ee3-0d15-4870-9063-7f44d8cb5626']}

- held: Віра's and Ліна's sales recorded, each answer lost, each kept: «Продаж ще не підтверджено»

# Part 7 (B2). The disk fails; the same server goes back whole from the owner's newest night, by the block's «database lost» variant

**The database's image** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q db)
```

```
postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24
```

**The database stopped, as the server's reboot stops it** — held (exit 0, 0.2 s)

```sh
docker compose stop db
```

```
Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped
```

**The failed disk: `global/pg_control` of the data directory overwritten with zeros** — held (exit 0, 0.1 s)

```sh
docker run --rm --network none -v birka-kept-check_db_data:/data --entrypoint sh postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24 -c 'dd if=/dev/zero of=/data/global/pg_control bs=8192 count=1 conv=notrunc 2>&1'
```

```
1+0 records in
1+0 records out
8192 bytes (8.0KB) copied, 0.000017 seconds, 459.6MB/s
```

**The database started, as the server's start starts it** — ran (exit 0, 0.1 s)

```sh
docker compose start db
```

```
Container birka-kept-check-db-1 Starting 
 Container birka-kept-check-db-1 Started
```

**`docker compose ps db`, readiness** — ran (exit 0, 0.2 s)

```sh
docker compose ps db
curl -ksS https://localhost:58643/api/v1/ready; echo
```

```
NAME                    IMAGE                                                                                        COMMAND                  SERVICE   CREATED              STATUS                          PORTS
birka-kept-check-db-1   postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24   "docker-entrypoint.s…"   db        About a minute ago   Restarting (1) 18 seconds ago   
{"status":"not_ready","reason":"database"}
```

- held: the database restarting over broken files; readiness says `database`

- held: restoring for real's steps 1-2: `birka-20261219T094018Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**The copy, from the owner's computer** — held (exit 0, 0.0 s)

```sh
umask 077 && cat > ~/birka.dump < ~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/owners-computer/birka.dump
```

```

```

- held: `~/birka.dump` is -rw-------, the owner's file byte for byte: True; other plaintext copies on the server: none

**The block to its first `# here`, its first line left out** — held (exit 0, 1.9 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/server/srv/birka/infra
git -C ~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/server/srv/birka checkout e70f298   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-phones-before-going-back-1219/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built 
 Container birka-kept-check-backup-watch-1 Stopping 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-api-1 Stopped
```

**At its first `# here`: can the database still be read?** — ran (exit 1, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT 1"'
```

```
Error response from daemon: Container 6147aefac8828a1f7562bd1d2b6ab292333c0b4c82f712bb0c274a54a6b7ecff is restarting, wait until the container is running
```

Nothing to list from: the owner repeats what they remember — Ліна was made a seller of MAIN after the night.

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
 Container birka-kept-check-ops-run-5927ab829ba5 Creating 
 Container birka-kept-check-ops-run-5927ab829ba5 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**At its second `# here`, before the API starts: what the owner remembers, Ліна's grant made again** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role SELLER --name "Ліна"
```

```
Container birka-kept-check-api-run-a75ccdff2667 Creating 
 Container birka-kept-check-api-run-a75ccdff2667 Created 
2026-12-19 09:41:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=84c4a134-6e19-4845-af4b-500bbba168c1 role=SELLER
granted: 700000405 is SELLER in MAIN
```

**And the people's list, read to the owner** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-kept-check-api-run-979f283b6140 Creating 
 Container birka-kept-check-api-run-979f283b6140 Created 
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

**The people's rows, gone back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) FROM app_user WHERE telegram_user_id IN (700000431, 700000405);
SQL
```

```
700000405 f8d6648b-e541-4c34-8a9f-61d4d7bf921c, 700000431 e9d653d9-0931-482e-965a-bf9dba26e7e9
```

**What the server holds, gone back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund
UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry WHERE kind = 'PAYMENT'
UNION ALL SELECT 'stocktakes', count(*) FROM stocktake UNION ALL SELECT 'counts', count(*) FROM stocktake_count;
SQL
```

```
sales|0
refunds|0
credits|0
payments|0
stocktakes|0
counts|0
```

The people's rows: before `700000405 66748449-32ca-466d-9a15-abab23e6ef30, 700000431 e9d653d9-0931-482e-965a-bf9dba26e7e9`; gone back `700000405 f8d6648b-e541-4c34-8a9f-61d4d7bf921c, 700000431 e9d653d9-0931-482e-965a-bf9dba26e7e9`

- held: from the newest night, `birka-20261219T094018Z`; the old database unread at the first `# here`; gone back to the night's {'sales': 0, 'refunds': 0, 'credits': 0, 'payments': 0, 'stocktakes': 0, 'counts': 0}; Віра's row as before, Ліна's made again under a new id

# Part 8 (B2). Віра's page back on the network; Ліна's back on the network, then opened again from the bot

Віра's page left open, back on the network: ['POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']; keeps []

**What the server holds after Віра's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund
UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry WHERE kind = 'PAYMENT'
UNION ALL SELECT 'stocktakes', count(*) FROM stocktake UNION ALL SELECT 'counts', count(*) FROM stocktake_count;
SQL
```

```
sales|1
refunds|0
credits|0
payments|0
stocktakes|0
counts|0
```

- held: Віра's kept sale sent once and recorded once; her phone keeps nothing: sent ['POST /api/v1/sales 201']

**What the server holds after Ліна's page opened again** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund
UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry WHERE kind = 'PAYMENT'
UNION ALL SELECT 'stocktakes', count(*) FROM stocktake UNION ALL SELECT 'counts', count(*) FROM stocktake_count;
SQL
```

```
sales|1
refunds|0
credits|0
payments|0
stocktakes|0
counts|0
```

**Ліна's sales on the server gone back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale s JOIN app_user u ON u.id = s.seller_user_id WHERE u.telegram_user_id = 700000405;
SQL
```

```
0
```

Ліна's page back on the network: asked ['GET /api/v1/catalog/stock-options 401', 'GET /api/v1/stock-locations 401', 'GET /api/v1/ready 200', 'GET /api/v1/cash/drawer 401', 'POST /api/v1/sales 401']; says `Бірка Вхід через Telegram Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.`. Opened again: asked ['POST /api/v1/auth/telegram 200', 'GET /api/v1/me 200', 'GET /api/v1/stock-locations 200', 'GET /api/v1/cash/drawer 200', 'GET /api/v1/catalog/stock-options 200']; keeps ['birka:sale-pending:f5d74703-6918-459d-9029-604430721818:66748449-32ca-466d-9a15-abab23e6ef30:eceb6ee3-0d15-4870-9063-7f44d8cb5626']; the server's sales 1, Ліна's `0`

- held: Ліна's token refused (401): «Сесію завершено…», «Незавершене збережено.»; opened again, she signs in

- held: as on 2026-12-13 (owner pack № 105): her phone keeps the sale under her old row, neither shown nor sent; the server holds none of hers

The pages' console errors: {'nina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'vira': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'larysa': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()']}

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
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
