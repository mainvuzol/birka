# Rehearsal: «Клієнт забрав» in cash and in parts kept on phones, across going back whole

One server at main, `8f92bf3`; started 2026-12-12 01:19:46 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `8f92bf3`, and used; MAIN's first count; a night

**Install step 2: .env from the example** — held (exit 0, 0.0 s)

```sh
cp .env.example .env && chmod 600 .env
```

```

```

**POSTGRES_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.1 s)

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

**Install step 3, the images, at `8f92bf3`** — held (exit 0, 8.4 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `8f92bf3`** — held (exit 0, 11.2 s)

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
8f92bf3
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `8f92bf3`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.4 s)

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
2026-12-11 23:20:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=78bd0e55-473e-4cca-820c-2d65d41d4a42 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-bce65c563763 Creating 
 Container birka-kept-check-api-run-bce65c563763 Created 
2026-12-11 23:20:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=fde495fd-b2e3-4837-abd8-d95e0761d74e role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-1e1dedf6edb6 Creating 
 Container birka-kept-check-api-run-1e1dedf6edb6 Created 
2026-12-11 23:20:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=b8ed440d-d9a6-4e80-b2ad-a769381a41b3 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-c6ed8a2a980a Creating 
 Container birka-kept-check-api-run-c6ed8a2a980a Created 
2026-12-11 23:20:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=d7a8685a-66c3-4164-9113-28f67c0ee018 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-159c93f9882c Creating 
 Container birka-kept-check-api-run-159c93f9882c Created 
2026-12-11 23:20:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=4f6808ab-9e65-4a4f-ac50-dc1e6048cf46 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-5be1e7055a8b Creating 
 Container birka-kept-check-api-run-5be1e7055a8b Created 
2026-12-11 23:20:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=3c4c49b6-349a-42ab-bb3a-449cc0bef6c9 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-e58d72655640 Creating 
 Container birka-kept-check-api-run-e58d72655640 Created 
2026-12-11 23:20:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=f1ed8602-5e40-40d4-978e-b9b27975f5df role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-f801bf89aff0 Creating 
 Container birka-kept-check-api-run-f801bf89aff0 Created 
2026-12-11 23:20:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=36df4763-2a62-4961-ae1e-ad3f5f837fc6 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
1e512ddd-8569-4ed9-a9ca-88678c8a8124
```

Used through the API: three models; deliveries into «Спільний склад»; two orders of MAIN by «Нова пошта», both sent and arrived: B, Марсель 48, 2 300, ARRIVED; C, Лоран бежевий XL, 1 900, ARRIVED.

- held: 01:20 MAIN's first count: 300, by Оксана

**Staged: the first count moved one business day back (the one thing staged)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT business_day || ' ' || is_opening || ' ' || counted FROM cash_close;
SQL
```

```
SET
UPDATE 1
2026-12-10 true 300.00
```

MAIN's first count now: `SET
UPDATE 1
2026-12-10 true 300.00`

**The night (cron's command, by hand)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-1e7d6a79cf4b Creating 
 Container birka-kept-check-ops-run-1e7d6a79cf4b Created 
{"started_at": "2026-12-11T23:20:24.344239+00:00", "ok": true, "problems": [], "archive": "birka-20261211T232024Z.dump.age", "bytes": 376336, "rows": 219, "drill": {"ok": true, "restore_seconds": 0.193, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-11T23:20:24.861824+00:00"}
{
  "started_at": "2026-12-11T23:20:24.344239+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261211T232024Z.dump.age",
  "bytes": 376336,
  "rows": 219,
  "drill": {
    "ok": true,
    "restore_seconds": 0.193,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-11T23:20:24.861824+00:00"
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
closes|1
suppliers|0
sales|0
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-collect-paid-1212/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-collect-paid-1212/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261211T232024Z: MAIN's first count, a day back; orders B and C arrived

# Part 2. Kept on the phones, never sent: Ніна's «Клієнт забрав», «Готівка», of order B; Оксана's «Клієнт забрав» of order C in parts — Галина, 1 000 now, «Готівка»

- held: 01:20:31 kept: «Операцію «Клієнт забрав» ще не підтверджено» on both pages: [('Ніна', ['pending']), ('Оксана', ['pending'])]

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
closes|1
suppliers|0
sales|0
```

- held: the server holds neither: as the night left it

# Part 3. Going back whole on the same server to the night birka-20261211T232024Z, at main's code, the block as printed

- held: restoring for real's steps 1-2: `birka-20261211T232024Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**Going back whole, the block (nothing to list at its `# here` lines)** — held (exit 0, 14.6 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-kept-collect-paid-1212/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-collect-paid-1212/server/srv/birka checkout 8f92bf3   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-collect-paid-1212/server/srv/birka rev-parse --short HEAD)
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
closes|1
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

Ніна's page left open, back on the network: ['POST /api/v1/orders/98bb4df0-b4d2-41b7-a8d5-074647697e5d/collect 200']; it says ['- heading "Марсель чорний чорний · 48" [level=1]', '- heading "У посилці" [level=3]', '- heading "Продаж записано один раз" [level=3]', '- heading "Доставка" [level=3]']; keeps []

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
closes|1
suppliers|0
sales|1
```

**The newest sale on the server: order B's** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT payment_method || '|' || total FROM sale ORDER BY sold_at DESC LIMIT 1;
SQL
```

```
CASH|2300.00
```

The newest sale: `CASH|2300.00`

- held: her «Клієнт забрав» sent once and recorded: order B COLLECTED, its sale once, 2 300 in cash; her phone keeps nothing

# Case B. Оксана's page back on the network

Оксана's page left open, back on the network: ['POST /api/v1/orders/1caff0e3-40d7-4dd1-8fe6-048f3ec23ac4/collect 200']; it says ['- heading "Лоран бежевий бежевий · XL" [level=1]', '- heading "У посилці" [level=3]', '- heading "Продаж записано один раз" [level=3]', '- heading "Доставка" [level=3]']; keeps []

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
closes|1
suppliers|0
sales|2
```

**The newest sale on the server: order C's** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT payment_method || '|' || total FROM sale ORDER BY sold_at DESC LIMIT 1;
SQL
```

```
CASH|1900.00
```

The newest sale: `CASH|1900.00`

«Покупці» of MAIN, as the owner reads them: [('Галина', '900.00', 1)]

- held: her «Клієнт забрав» in parts sent once and recorded: order C COLLECTED, its sale once, 1 900; «Покупці»: Галина owes 900, one debt; her phone keeps nothing

# The drawer. Оксана closes MAIN's: 300 + 2 300 + 1 000 = 3 600 counted

Оксана's page: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 11.12 Мало бути 3 600,00 грн Порахували 3 600,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

MAIN's closes: [('2026-12-11', False, '3600.00', '3600.00', '0.00')]

- held: MAIN's close: 3 600 expected — the first count's 300, Ніна's 2 300 and the 1 000 Галина paid now — 3 600 counted, nothing short or over, no reason asked

The pages' console errors: {'nina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'oksana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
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
