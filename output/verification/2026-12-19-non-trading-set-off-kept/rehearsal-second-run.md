# Rehearsal: a set-off and a write-off kept on the owner's phone for a store that does not trade

One server at main, `6976f6b`; started 2026-12-19 16:27:23 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `6976f6b`; SECOND returns a coat to «Зоря» and owes «Зоря» and «Фортуна» an invoice each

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

**Install step 3, the images, at `6976f6b`** — held (exit 0, 1.2 s)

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

**Install step 4 and 8's directory, at `6976f6b`** — held (exit 0, 10.3 s)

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
2026-12-19 14:27:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=a3e96e6e-9931-4264-a789-338a0e4ff4ac role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-412fa2d21d9f Creating 
 Container birka-kept-check-api-run-412fa2d21d9f Created 
2026-12-19 14:27:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=9a2cec9c-d2a9-48d5-a198-498615fb3353 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-197a4670623b Creating 
 Container birka-kept-check-api-run-197a4670623b Created 
2026-12-19 14:27:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=b883e045-9f4e-4e5d-bd39-2f60a9e5f9f3 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-d1b15bff01b3 Creating 
 Container birka-kept-check-api-run-d1b15bff01b3 Created 
2026-12-19 14:27:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=bdd66f3a-6b53-4e91-a13d-e674fe403207 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-f70d58567710 Creating 
 Container birka-kept-check-api-run-f70d58567710 Created 
2026-12-19 14:27:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=cba64bf0-2f84-4a81-bcba-c73697ecfc1e role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e16bc85d820c Creating 
 Container birka-kept-check-api-run-e16bc85d820c Created 
2026-12-19 14:27:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=b2c4ea32-1371-48ca-a012-aa09eb9426a2 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-05f2c83ddde4 Creating 
 Container birka-kept-check-api-run-05f2c83ddde4 Created 
2026-12-19 14:27:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=f783a7af-e6b5-4a34-9d93-2d27a6493125 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-348a414b4925 Creating 
 Container birka-kept-check-api-run-348a414b4925 Created 
2026-12-19 14:27:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=8c37bd85-21c6-4a5d-90d9-5512c436c3a7 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-f9e1bf75d4e9 Creating 
 Container birka-kept-check-api-run-f9e1bf75d4e9 Created 
2026-12-19 14:27:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=71376765-e303-415b-abbf-973058c4c2c9 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
94dd59a8-a98d-46c8-bd47-9e513811f3c0
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
6976f6b
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `6976f6b`; SECOND received a coat into its own warehouse and returned it to «Зоря»; it owes «Зоря» 3 000 and «Фортуна» 2 000

# Part 2 (N1). The owner's set-off on SECOND's invoice to «Зоря», kept; SECOND archived

> **Finding:** the rehearsal stopped: RuntimeError("owner click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('article', { name: 'Ви винні постачальникам', exact: true }).getByRole('button', { name: /^Накладні магазину «Магазин у ТЦ»/ })\n")


**Removed** — ran (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError("owner click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('article', { name: 'Ви винні постачальникам', exact: true }).getByRole('button', { name: /^Накладні магазину «Магазин у ТЦ»/ })\n")
