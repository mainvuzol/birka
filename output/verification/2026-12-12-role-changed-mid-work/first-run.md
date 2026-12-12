> **The first run, kept as it ran.** It stopped before either case, on the script: it read SECOND's order as the network's owner, and an order from SECOND's own warehouse is private to SECOND (403 `PRIVATE_WAREHOUSE`, as on 2026-12-03). The rerun reads the order's status from the database ([rehearsal.md](rehearsal.md)).

# Rehearsal: a person's place in SECOND changed while their phone keeps an operation there

One server at main, `80c8430`; started 2026-12-12 11:20:36 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 3, the images, at `80c8430`** — held (exit 0, 1.2 s)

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

**Install step 4 and 8's directory, at `80c8430`** — held (exit 0, 10.4 s)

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
80c8430
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `80c8430`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.2 s)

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
2026-12-12 09:20:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=40315860-9aa5-46bb-8248-446194f1a079 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-54130e4bd6ff Creating 
 Container birka-kept-check-api-run-54130e4bd6ff Created 
2026-12-12 09:20:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=ce2b1242-0eb2-410d-b99c-596630bd53c1 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-d284364b9653 Creating 
 Container birka-kept-check-api-run-d284364b9653 Created 
2026-12-12 09:20:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=8602c0dd-97e0-4901-b1d0-a2221f3c6d6b role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-f9d31d6d203f Creating 
 Container birka-kept-check-api-run-f9d31d6d203f Created 
2026-12-12 09:20:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=70612b5d-3ce6-41ac-bcf3-ac3056509afa role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-b22c2d9c9a7c Creating 
 Container birka-kept-check-api-run-b22c2d9c9a7c Created 
2026-12-12 09:20:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=7b6103c8-807e-49aa-99dc-6e063b439361 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-937d310a7ab5 Creating 
 Container birka-kept-check-api-run-937d310a7ab5 Created 
2026-12-12 09:20:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=d22a5ea1-1472-421a-8458-b4a462de25aa role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-e371f1879f87 Creating 
 Container birka-kept-check-api-run-e371f1879f87 Created 
2026-12-12 09:20:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=0f384439-d985-4d68-a584-baa587739104 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-4198ac41274c Creating 
 Container birka-kept-check-api-run-4198ac41274c Created 
2026-12-12 09:20:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=d374f61b-160c-4872-a8f9-2c2213dc77da role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна" --approved-by 700000401
```

```
Container birka-kept-check-api-run-2093163d09d2 Creating 
 Container birka-kept-check-api-run-2093163d09d2 Created 
2026-12-12 09:20:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=4d3b25a8-2fbf-428c-afa1-7174c05a5b37 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
902915a3-9b5a-4b36-b866-bedfb98fd09e
```

> **Finding:** the rehearsal stopped: RuntimeError('GET /api/v1/orders/b875915f-3439-4d1d-bd4a-264533408905?store_id=dbd13814-f5c4-4a73-ab07-f3bfb4aa2f85: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"sale:view","store_id":"dbd13814-f5c4-4a73-ab07-f3bfb4aa2f85","reason":"PRIVATE_WAREHOUSE"}}')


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
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('GET /api/v1/orders/b875915f-3439-4d1d-bd4a-264533408905?store_id=dbd13814-f5c4-4a73-ab07-f3bfb4aa2f85: 403 {"code":"PERMISSION_DENIED","message":"Private stock location requires a direct managing-store permission","details":{"permission":"sale:view","store_id":"dbd13814-f5c4-4a73-ab07-f3bfb4aa2f85","reason":"PRIVATE_WAREHOUSE"}}')
