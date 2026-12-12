> **The third run, kept as it ran.** Case R's two checks held: Ліна's count, kept, was refused once she was a seller, nothing recorded, «Підрахунок не записано: у вас більше немає права проводити інвентаризацію. Зверніться до власника.», nothing kept. It then stopped on the script: it looked for «Розділи» on the stocktake's own screen, which has none, only «← Інвентаризація» (as the 2026-12-10 stale count's first run). The rerun goes back first ([rehearsal.md](rehearsal.md)).

# Rehearsal: a person's place in SECOND changed while their phone keeps an operation there

One server at main, `80c8430`; started 2026-12-12 11:22:39 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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
80c8430
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `80c8430`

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
2026-12-12 09:22:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=0e236781-711b-42a6-9623-bb3354c3d3ee role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-0600771010ec Creating 
 Container birka-kept-check-api-run-0600771010ec Created 
2026-12-12 09:22:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=11c0589d-7d34-4a99-bb95-138253d0167d role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-625b26e1edf2 Creating 
 Container birka-kept-check-api-run-625b26e1edf2 Created 
2026-12-12 09:22:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=33c39bc1-4180-4e3a-8b14-dad1d6b03684 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-55a19d6cec60 Creating 
 Container birka-kept-check-api-run-55a19d6cec60 Created 
2026-12-12 09:22:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=ab7abd74-209a-433d-8e89-7e35b8d0d122 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-32341b3d2dc8 Creating 
 Container birka-kept-check-api-run-32341b3d2dc8 Created 
2026-12-12 09:22:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=6e836fcc-55ac-4f98-9c0e-5a9717431a0b role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-0f68797789c0 Creating 
 Container birka-kept-check-api-run-0f68797789c0 Created 
2026-12-12 09:23:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=3060b7f2-6de0-47da-a5bb-a727dae68c3f role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-3990c4824664 Creating 
 Container birka-kept-check-api-run-3990c4824664 Created 
2026-12-12 09:23:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=d1448d14-b077-46d4-aa37-ab14a1e01bc2 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-375f2622a0b1 Creating 
 Container birka-kept-check-api-run-375f2622a0b1 Created 
2026-12-12 09:23:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=4576587c-e82b-4b51-9db5-5283983d9cd1 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна" --approved-by 700000401
```

```
Container birka-kept-check-api-run-132d73e10ae9 Creating 
 Container birka-kept-check-api-run-132d73e10ae9 Created 
2026-12-12 09:23:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=68ef86d6-29d4-4516-8fd6-36bc462b10d5 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
2def5217-1a73-4fb5-b50a-a25be19d38f3
```

**The order's status** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = 'fe6a0e20-18da-4d13-942b-5e7ac73eb02a';
SQL
```

```
READY_TO_DISPATCH
```

- held: Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «Власний склад другого магазину»; an order of SECOND from it, one Марсель 52, 2 600, by «Нова пошта»: READY_TO_DISPATCH

# Case R. Ліна begins a stocktake of SECOND's own warehouse and counts Марсель 50 with no network; the owner makes her a seller of SECOND

**The stocktake's counts on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
0
```

- held: 11:23:07 the stocktake begun on her page; her count of Марсель 50 (2 of 3) kept: «Підрахунок ще не підтверджено», ['stocktake-count-pending']; the server holds no count

**The owner's word: Ліна a seller of SECOND (a grant takes the old role away)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role SELLER --approved-by 700000401
```

```
Container birka-kept-check-api-run-4f33a7534eaf Creating 
 Container birka-kept-check-api-run-4f33a7534eaf Created 
2026-12-12 09:23:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=68ef86d6-29d4-4516-8fd6-36bc462b10d5 role=SELLER
granted: 700000405 is SELLER in SECOND
```

Ліна's page left open, back on the network: ['POST /api/v1/stocktakes/4c03acb4-cb8a-4db4-b64f-3d5b70ff2777/counts 403']; it says ['- alert: "Підрахунок не записано: у вас більше немає права проводити інвентаризацію. Зверніться до власника."', '- heading "Інвентаризація · «Власний склад другого магазину»" [level=1]']; keeps []

Ліна's page: `Підрахунок не записано: у вас більше немає права проводити інвентаризацію. Зверніться до власника. ← Інвентаризація Інвентаризація · «Власний склад другого магазину» Завершити Почато о 11:23 · Ліна Не пораховані 2 Пораховані 0 Марсель чорний чорний 50 в обліку 3 52 в обліку 2 1 Знайшли товар, якого немає в списку`

**The stocktake's counts on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
0
```

- held: her count sent once and refused: nothing recorded; her phone says «Підрахунок не записано: …» in the words for a right lost, and keeps nothing

> **Finding:** the rehearsal stopped: RuntimeError("lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Розділи', exact: true }).getByRole('button', { name: 'Продаж', exact: true })\n")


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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError("lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Розділи', exact: true }).getByRole('button', { name: 'Продаж', exact: true })\n")
