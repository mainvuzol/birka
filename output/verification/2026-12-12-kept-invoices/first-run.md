> **The first run, kept as it ran.** Its first two checks held. It then stopped on the script: it looked for «Накладні» in a manager's «Ще», and a manager reaches them from «Гроші» › «Ви винні постачальникам». The rerun goes there ([rehearsal.md](rehearsal.md)).

# Rehearsal: two suppliers' invoices kept on phones across going back whole, one on a supplier made since the night

One server at main, `1f6ef6f`; started 2026-12-12 13:23:02 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1f6ef6f`, and used; the supplier «Зоря»; a night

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

**Install step 3, the images, at `1f6ef6f`** — held (exit 0, 1.1 s)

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

**Install step 4 and 8's directory, at `1f6ef6f`** — held (exit 0, 10.3 s)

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
1f6ef6f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1f6ef6f`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.0 s)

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
2026-12-12 11:23:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=8241c857-7790-4227-98c1-06ef4c371105 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-c08d6e8d2989 Creating 
 Container birka-kept-check-api-run-c08d6e8d2989 Created 
2026-12-12 11:23:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=dae62bd7-8d40-40a5-b3e3-11b9691951cf role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-58e3c1c5e19a Creating 
 Container birka-kept-check-api-run-58e3c1c5e19a Created 
2026-12-12 11:23:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=083d1361-a593-4aaa-b6b2-5dab331401d9 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-d0f1276f1333 Creating 
 Container birka-kept-check-api-run-d0f1276f1333 Created 
2026-12-12 11:23:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=7e27f826-38f9-4f85-86dd-585cbcb269a4 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-1a4bd77031bf Creating 
 Container birka-kept-check-api-run-1a4bd77031bf Created 
2026-12-12 11:23:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=548bc855-b115-462e-851a-1bbb4be4b238 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-410e6b4ecb6e Creating 
 Container birka-kept-check-api-run-410e6b4ecb6e Created 
2026-12-12 11:23:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=e39f7b69-e0bc-42a5-9eb1-7e6deed3835f role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-6c5ad1ff4263 Creating 
 Container birka-kept-check-api-run-6c5ad1ff4263 Created 
2026-12-12 11:23:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=d5643257-8330-445a-b211-ae68b013ff03 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-9716bf8d3b74 Creating 
 Container birka-kept-check-api-run-9716bf8d3b74 Created 
2026-12-12 11:23:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=71d5e603-4431-4a26-a2ee-75e74e88127f role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
abb81c45-4142-4421-abc6-7e5c62c0c38d
```

Used through the API: three models; deliveries into «Спільний склад»; the owner adds «Зоря» to MAIN.

**The night (cron's command, by hand)** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-9e3e2df28d35 Creating 
 Container birka-kept-check-ops-run-9e3e2df28d35 Created 
{"started_at": "2026-12-12T11:23:26.058648+00:00", "ok": true, "problems": [], "archive": "birka-20261212T112326Z.dump.age", "bytes": 372489, "rows": 197, "drill": {"ok": true, "restore_seconds": 0.184, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T11:23:26.543195+00:00"}
{
  "started_at": "2026-12-12T11:23:26.058648+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T112326Z.dump.age",
  "bytes": 372489,
  "rows": 197,
  "drill": {
    "ok": true,
    "restore_seconds": 0.184,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T11:23:26.543195+00:00"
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
closes|0
suppliers|1
sales|0
```

**What the night holds: suppliers** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT name FROM supplier;
SQL
```

```
Зоря
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-invoices-1212c/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-invoices-1212c/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**The night's invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || coalesce(i.note, '') FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY i.amount;
SQL
```

```

```

- held: the owner's computer holds birka-20261212T112326Z: «Зоря», no «Фортуна», no invoice; suppliers ['Зоря']

# Part 2. After the night: the owner adds «Фортуна»; kept on the phones, never sent: Лариса's invoice of 4 000 on «Фортуна», Олена's of 3 000 on «Зоря»

> **Finding:** the rehearsal stopped: RuntimeError("larysa click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Ще', exact: true }).getByRole('button', { name: /^Накладні/ })\n")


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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError("larysa click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Ще', exact: true }).getByRole('button', { name: /^Накладні/ })\n")
