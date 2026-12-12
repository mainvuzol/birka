> **The first run, kept as it ran.** Its first three checks held. It then stopped on the script: the second close was given to Лариса, a manager, whose bar has «Гроші» rather than «Каса». The rerun gives it to Віра, a seller of MAIN ([rehearsal.md](rehearsal.md)).

# Rehearsal: an expense and a day's close, each kept after a close the night does not hold, across going back whole

One server at main, `1f6ef6f`; started 2026-12-12 13:14:38 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1f6ef6f`, and used; MAIN's first count, a day back; a night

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

**Install step 3, the images, at `1f6ef6f`** — held (exit 0, 7.6 s)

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

**Install step 4 and 8's directory, at `1f6ef6f`** — held (exit 0, 10.6 s)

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
1f6ef6f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1f6ef6f`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.6 s)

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
2026-12-12 11:15:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=050b6505-b554-44e4-b6d4-b01f348039d9 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-5b96eb5bb7f7 Creating 
 Container birka-kept-check-api-run-5b96eb5bb7f7 Created 
2026-12-12 11:15:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=00fe7f1f-7321-491d-a47b-3b4dfc145a18 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-4b1d89a9bba3 Creating 
 Container birka-kept-check-api-run-4b1d89a9bba3 Created 
2026-12-12 11:15:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=9d4b0a3c-df10-4227-864d-d8b34a443d84 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-e73accbbbe7d Creating 
 Container birka-kept-check-api-run-e73accbbbe7d Created 
2026-12-12 11:15:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=7b9d122f-e42c-4f28-8726-0c4a38369e04 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-d598b5319d80 Creating 
 Container birka-kept-check-api-run-d598b5319d80 Created 
2026-12-12 11:15:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=03b6ee7d-e524-46b7-b8e1-ccb67ca032b0 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-66cc1a3986cb Creating 
 Container birka-kept-check-api-run-66cc1a3986cb Created 
2026-12-12 11:15:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=3e0fc90e-9ccc-4e52-a14f-35494da172b1 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-038544f11225 Creating 
 Container birka-kept-check-api-run-038544f11225 Created 
2026-12-12 11:15:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=56468596-7f17-4238-bab5-bc867778f592 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-a46894f05a3d Creating 
 Container birka-kept-check-api-run-a46894f05a3d Created 
2026-12-12 11:15:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=6e393b00-b237-49db-a812-0ef853399a8c role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
66fee27d-3a48-4a28-b0b6-12f851fc1a2f
```

Used through the API: three models; deliveries into «Спільний склад».

- held: 13:15 MAIN's first count: 300, by Оксана

**Staged: the first count moved one business day back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT number || ' ' || business_day || ' ' || is_opening || ' ' || counted FROM cash_close ORDER BY number;
SQL
```

```
SET
UPDATE 1
1 2026-12-11 true 300.00
```

MAIN's closes now: `SET
UPDATE 1
1 2026-12-11 true 300.00`

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-2b59c3708a2e Creating 
 Container birka-kept-check-ops-run-2b59c3708a2e Created 
{"started_at": "2026-12-12T11:15:14.206648+00:00", "ok": true, "problems": [], "archive": "birka-20261212T111514Z.dump.age", "bytes": 372778, "rows": 197, "drill": {"ok": true, "restore_seconds": 0.195, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T11:15:14.713901+00:00"}
{
  "started_at": "2026-12-12T11:15:14.206648+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T111514Z.dump.age",
  "bytes": 372778,
  "rows": 197,
  "drill": {
    "ok": true,
    "restore_seconds": 0.195,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T11:15:14.713901+00:00"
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
dispatched|0
orders|0
closes|1
suppliers|0
sales|0
```

**What the night holds: the drawer** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT 'movements', count(*) FROM cash_movement
UNION ALL SELECT 'closes', count(*) FROM cash_close;
SQL
```

```
movements|0
closes|1
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-expense-close-1212c/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-expense-close-1212c/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261212T111514Z: MAIN's first count, no movement of the drawer

# Part 2. After the night: Лариса closes MAIN, 300; a day back; kept on the phones, never sent: Ніна's 150 for «Витрати», Оксана's close, 300

> **Finding:** the rehearsal stopped: RuntimeError("larysa click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Розділи', exact: true }).getByRole('button', { name: 'Каса', exact: true })\n")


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
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError("larysa click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Розділи', exact: true }).getByRole('button', { name: 'Каса', exact: true })\n")
