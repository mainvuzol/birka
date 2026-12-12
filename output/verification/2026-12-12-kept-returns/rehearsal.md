# Rehearsal: «Прийняти повернення» kept on phones, across going back whole

One server at main, `8f92bf3`; started 2026-12-12 01:23:33 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `8f92bf3`, and used; a night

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

**Install step 3, the images, at `8f92bf3`** — held (exit 0, 1.1 s)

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

**Install step 4 and 8's directory, at `8f92bf3`** — held (exit 0, 10.3 s)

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
8f92bf3
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `8f92bf3`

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
2026-12-11 23:23:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=42f296ec-e238-4636-a903-6ec917c4aeda role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-2fc6006c0ec2 Creating 
 Container birka-kept-check-api-run-2fc6006c0ec2 Created 
2026-12-11 23:23:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=1795a856-36ad-447e-8ead-7773a3f6a8a1 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-8586766a1264 Creating 
 Container birka-kept-check-api-run-8586766a1264 Created 
2026-12-11 23:23:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=f9020145-b681-4f89-bd2c-14dbfceb110e role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-6a16e52b4235 Creating 
 Container birka-kept-check-api-run-6a16e52b4235 Created 
2026-12-11 23:23:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=f69b5297-fa28-4c18-98c4-78131f2dec54 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-37c6c5290f7d Creating 
 Container birka-kept-check-api-run-37c6c5290f7d Created 
2026-12-11 23:23:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=056e5a6a-b667-4559-bf7d-84e72b88024e role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-a805d61958e2 Creating 
 Container birka-kept-check-api-run-a805d61958e2 Created 
2026-12-11 23:23:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=d3a5c761-685d-40fd-a11b-60cb37c33acf role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-110373ef8640 Creating 
 Container birka-kept-check-api-run-110373ef8640 Created 
2026-12-11 23:23:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=3bfe8ce7-1b9c-4d1f-bea6-b9161e083118 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-44c1b833bc43 Creating 
 Container birka-kept-check-api-run-44c1b833bc43 Created 
2026-12-11 23:23:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=0afe635b-b14a-449a-8c92-5267391326dd role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
00b2c3a6-c8df-47c5-9d03-a93bf0d9b277
```

Used through the API: three models; deliveries into «Спільний склад»; two orders of MAIN by «Нова пошта»: B, Марсель 48, DISPATCHED; C, Лоран бежевий XL, ARRIVED.

**The night (cron's command, by hand)** — held (exit 0, 2.5 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-d2602bc95e17 Creating 
 Container birka-kept-check-ops-run-d2602bc95e17 Created 
{"started_at": "2026-12-11T23:23:58.520150+00:00", "ok": true, "problems": [], "archive": "birka-20261211T232358Z.dump.age", "bytes": 375688, "rows": 215, "drill": {"ok": true, "restore_seconds": 0.196, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-11T23:23:59.031199+00:00"}
{
  "started_at": "2026-12-11T23:23:58.520150+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261211T232358Z.dump.age",
  "bytes": 375688,
  "rows": 215,
  "drill": {
    "ok": true,
    "restore_seconds": 0.196,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-11T23:23:59.031199+00:00"
}
```

**What the night holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|9
adjustments|0
supplier_returns|0
dispatched|2
orders|2
closes|0
suppliers|0
sales|0
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-returns-1212/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-returns-1212/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261211T232358Z: order B sent, order C arrived; in «Спільний склад» Марсель 48 3, Лоран бежевий XL 11

# Part 2. Kept on the phones, never sent: Ніна's return of order B, on its way; Оксана's of order C, at the post office

- held: 01:24:06 kept: «Операцію «Прийняти повернення» ще не підтверджено» on both pages: [('Ніна', ['pending']), ('Оксана', ['pending'])]

**What the server holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|9
adjustments|0
supplier_returns|0
dispatched|2
orders|2
closes|0
suppliers|0
sales|0
```

- held: the server holds neither: as the night left it

# Part 3. Going back whole on the same server to the night birka-20261211T232358Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261211T232358Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing to list at its `# here` lines)** — held (exit 0, 13.8 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-kept-returns-1212/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-returns-1212/server/srv/birka checkout 8f92bf3   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-returns-1212/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
# here, while the database can still be read: restoring for real's step 7, its first query, and step 8's
docker compose rm -sf db && docker volume rm birka-kept-check_db_data   # the database, and every row since the backup
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
# here, before the API starts: step 8's people, the sign-out first (restoring for real's step 6)
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready

```

```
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
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
8f92bf3
0041_first_days_mark.py
0041_first_days_mark
```

**What the server holds restored** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|9
adjustments|0
supplier_returns|0
dispatched|2
orders|2
closes|0
suppliers|0
sales|0
```

- held: the API runs `8f92bf3`; the night's state

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Case A. Ніна's page back on the network

Ніна's page left open, back on the network: ['POST /api/v1/orders/257259aa-4036-4f84-8ae5-837e4aa22338/return 200']; it says ['- heading "Марсель чорний чорний · 48" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

**What the server holds after Ніна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|9
adjustments|0
supplier_returns|0
dispatched|2
orders|2
closes|0
suppliers|0
sales|0
```

**The return's reason, as the server keeps it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT after->>'reason' FROM audit_log WHERE action = 'order.return' AND entity_id = '257259aa-4036-4f84-8ae5-837e4aa22338';
SQL
```

```
Клієнт відмовився на пошті: не підійшов розмір
```

The reason kept: «Клієнт відмовився на пошті: не підійшов розмір»; Марсель 48 in «Спільний склад»: 4

- held: her return sent once and recorded: order B RETURNED; Марсель 48 back in «Спільний склад» (3 → 4); her reason kept as she wrote it; her phone keeps nothing; no order, sale or close added or lost

# Case B. Оксана's page back on the network

Оксана's page left open, back on the network: ['POST /api/v1/orders/1df19858-3901-4fce-a0c6-896aee6060f5/return 200']; it says ['- heading "Лоран бежевий бежевий · XL" [level=1]', '- status:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps []

**What the server holds after Оксана's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'receipts', count(*) FROM goods_receipt
UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment
UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return
UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'
UNION ALL SELECT 'orders', count(*) FROM customer_order
UNION ALL SELECT 'closes', count(*) FROM cash_close
UNION ALL SELECT 'suppliers', count(*) FROM supplier
UNION ALL SELECT 'sales', count(*) FROM sale;
SQL
```

```
receipts|9
adjustments|0
supplier_returns|0
dispatched|2
orders|2
closes|0
suppliers|0
sales|0
```

**The return's reason, as the server keeps it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT after->>'reason' FROM audit_log WHERE action = 'order.return' AND entity_id = '1df19858-3901-4fce-a0c6-896aee6060f5';
SQL
```

```
Не забрали з відділення за сім днів
```

The reason kept: «Не забрали з відділення за сім днів»; Лоран бежевий XL in «Спільний склад»: 12

- held: her return sent once and recorded: order C RETURNED; Лоран бежевий XL back in «Спільний склад» (11 → 12); her reason kept as she wrote it; her phone keeps nothing; no order, sale or close added or lost

The pages' console errors: {'nina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'oksana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

**Removed** — ran (exit 0, 1.1 s)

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
