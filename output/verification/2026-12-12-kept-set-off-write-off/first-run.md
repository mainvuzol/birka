> **First run, kept as it ran.** It stopped before anything was kept: the script tapped «Зарахувати повернення» while the actions sheet was still sliding in, and a sheet lets such a tap go (`shared/Sheet.tsx`, the carried tap), so the set-off sheet never opened. The rerun waits for the actions sheet to settle first. Nothing in the app was at fault.

# Rehearsal: a set-off and a write-off kept on phones across going back whole, each on an invoice made since the night

One server at main, `8ed6994`; started 2026-12-12 18:36:37 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `8ed6994`, and used; two of «Лоран шоколад» L returned to «Зоря»; a night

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

**Install step 3, the images, at `8ed6994`** — held (exit 0, 6.9 s)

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

**Install step 4 and 8's directory, at `8ed6994`** — held (exit 0, 10.5 s)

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
8ed6994
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `8ed6994`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.5 s)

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
2026-12-12 16:37:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=11fdba91-c696-4be4-baec-3ada92420b22 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-4b6f78d6f55b Creating 
 Container birka-kept-check-api-run-4b6f78d6f55b Created 
2026-12-12 16:37:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=7482656a-0e59-4a9a-b84a-45f51133ccf7 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-e1d17cf65c6f Creating 
 Container birka-kept-check-api-run-e1d17cf65c6f Created 
2026-12-12 16:37:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=dfc4fda5-9061-4b6e-a249-ae6175925a2a role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-fbcfdcb84ad0 Creating 
 Container birka-kept-check-api-run-fbcfdcb84ad0 Created 
2026-12-12 16:37:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=73bafb8c-953f-489f-afe7-0c0890ca5098 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-115edd77e523 Creating 
 Container birka-kept-check-api-run-115edd77e523 Created 
2026-12-12 16:37:03 [info     ] people.granted                 [app.modules.identity.people] membership_id=ad9abc8a-8125-4f4b-8011-96bf80d734c2 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-cb218c888e4b Creating 
 Container birka-kept-check-api-run-cb218c888e4b Created 
2026-12-12 16:37:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=45f86e28-b618-478f-9b6b-7e3aab6efaa8 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-a77e751b3692 Creating 
 Container birka-kept-check-api-run-a77e751b3692 Created 
2026-12-12 16:37:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=09cae62e-649c-46d8-86e0-f7285135d165 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-be56057e61ca Creating 
 Container birka-kept-check-api-run-be56057e61ca Created 
2026-12-12 16:37:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=8f5680d4-bd44-45a3-9361-8bdbda125ccd role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
4dce7d19-4288-44d7-b4ed-8f07e5b3d7c3
```

Used through the API: three models; deliveries into «Спільний склад»; the owner adds «Зоря» and «Фортуна» to MAIN, and returns two of «Лоран шоколад» L to «Зоря».

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-33deeedf6e0e Creating 
 Container birka-kept-check-ops-run-33deeedf6e0e Created 
{"started_at": "2026-12-12T16:37:08.421384+00:00", "ok": true, "problems": [], "archive": "birka-20261212T163708Z.dump.age", "bytes": 373345, "rows": 203, "drill": {"ok": true, "restore_seconds": 0.193, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-12T16:37:08.936623+00:00"}
{
  "started_at": "2026-12-12T16:37:08.421384+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261212T163708Z.dump.age",
  "bytes": 373345,
  "rows": 203,
  "drill": {
    "ok": true,
    "restore_seconds": 0.193,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-12T16:37:08.936623+00:00"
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
supplier_returns|1
dispatched|0
orders|0
closes|0
suppliers|2
sales|0
```

**What the night holds: returns to suppliers** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || sum(l.quantity) FROM supplier_return r JOIN supplier s ON s.id = r.supplier_id JOIN supplier_return_line l ON l.supplier_return_id = r.id GROUP BY s.name ORDER BY s.name;
SQL
```

```
Зоря 2
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-set-off-1212e/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-set-off-1212e/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**What the night holds: invoices** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.name || ' ' || i.amount || ' ' || i.status FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name;
SQL
```

```

```

- held: the owner's computer holds birka-20261212T163708Z: the return of two to «Зоря», no invoice; ['Зоря 2']

# Part 2. After the night: the owner records «Зоря»'s invoice of 3 000 and «Фортуна»'s of 2 000; kept on the phones, never sent: Олена sets 1 000 of the return off against «Зоря»'s, the owner writes off «Фортуна»'s

> **Finding:** the rehearsal stopped: RuntimeError("olena: ['role', 'dialog', {'name': 'Зарахувати повернення', 'exact': True}] never settled")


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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError("olena: ['role', 'dialog', {'name': 'Зарахувати повернення', 'exact': True}] never settled")
