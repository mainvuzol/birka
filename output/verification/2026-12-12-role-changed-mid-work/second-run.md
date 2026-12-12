> **The second run, kept as it ran.** It stopped before either case, on the script: SECOND reaches two warehouses, and the script looked for the «Склад» chips while «Інвентаризація» was still reading them, so no warehouse was chosen and «Почати інвентаризацію» never showed. The rerun waits for the chips ([rehearsal.md](rehearsal.md)).

# Rehearsal: a person's place in SECOND changed while their phone keeps an operation there

One server at main, `80c8430`; started 2026-12-12 11:21:33 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `80c8430`; SECOND's goods in its own warehouse, and an order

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

**Install step 3, the images, at `80c8430`** — held (exit 0, 1.1 s)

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

**Install step 4 and 8's directory, at `80c8430`** — held (exit 0, 10.3 s)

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
80c8430
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `80c8430`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.3 s)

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
2026-12-12 09:21:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=90d8362d-2b71-494c-94b8-01d5d333884b role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b4f5a99decee Creating 
 Container birka-kept-check-api-run-b4f5a99decee Created 
2026-12-12 09:21:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=a74b390b-6543-44bf-811c-cd2570ae13b7 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-cacaafc5784a Creating 
 Container birka-kept-check-api-run-cacaafc5784a Created 
2026-12-12 09:21:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=335b72e9-3f0c-435b-bb38-a77df43d9450 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-ed93d0731904 Creating 
 Container birka-kept-check-api-run-ed93d0731904 Created 
2026-12-12 09:21:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=afdc926d-3872-442c-a6fd-60e6051ea016 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-24d7ad2e1ca4 Creating 
 Container birka-kept-check-api-run-24d7ad2e1ca4 Created 
2026-12-12 09:21:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=57379e34-5cec-435e-9fbd-0751aaddeae5 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-94184b92a390 Creating 
 Container birka-kept-check-api-run-94184b92a390 Created 
2026-12-12 09:21:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=d2cfe675-4b94-4b66-bb1b-339206fb0da2 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-8dbbca321531 Creating 
 Container birka-kept-check-api-run-8dbbca321531 Created 
2026-12-12 09:21:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=fff079fc-4afe-478c-b9b9-37f3510a7360 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-87899c30970e Creating 
 Container birka-kept-check-api-run-87899c30970e Created 
2026-12-12 09:21:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=77fcec09-33cd-44ea-b78e-de82d007fa0f role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна" --approved-by 700000401
```

```
Container birka-kept-check-api-run-e208e11a9005 Creating 
 Container birka-kept-check-api-run-e208e11a9005 Created 
2026-12-12 09:21:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=c4686592-082c-405d-80b4-e961d3b2476d role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
dd3966a5-d333-44c3-8fb9-916a8d77fd4c
```

**The order's status** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '129ee0dd-ee25-4a41-8ed9-44a93bd203d8';
SQL
```

```
READY_TO_DISPATCH
```

- held: Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «Власний склад другого магазину»; an order of SECOND from it, one Марсель 52, 2 600, by «Нова пошта»: READY_TO_DISPATCH

# Case R. Ліна begins a stocktake of SECOND's own warehouse and counts Марсель 50 with no network; the owner makes her a seller of SECOND

> **Finding:** the rehearsal stopped: RuntimeError("lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('button', { name: 'Почати інвентаризацію', exact: true })\n")


**Removed** — ran (exit 0, 1.2 s)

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
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError("lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('button', { name: 'Почати інвентаризацію', exact: true })\n")
