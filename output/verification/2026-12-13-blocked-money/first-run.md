> **The first run, kept as it ran.** It stopped on two slips of the script, before anything was kept: it counted no payment of Олена's debt yet, and the sale's 600 paid now is one; and it gave the expense to Ліна, whose sections, as a manager's, have «Гроші» and no «Каса». The second run starts from one payment and gives the expense to Тетяна, a seller of SECOND, as a seller gave it out on 2026-12-12: [rehearsal.md](rehearsal.md).

# Rehearsal: a blocked store, an expense and a buyer's payment kept there

One server at main, `f1bcbd5`; started 2026-12-13 00:20:00 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `f1bcbd5`; Олена's debt at SECOND; SECOND's first count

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

**Install step 3, the images, at `f1bcbd5`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `f1bcbd5`** — held (exit 0, 10.3 s)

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
f1bcbd5
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `f1bcbd5`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 8.9 s)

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
2026-12-12 22:20:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=79322dbf-efd8-4405-ab6e-385afd7a0eaf role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-006442957b14 Creating 
 Container birka-kept-check-api-run-006442957b14 Created 
2026-12-12 22:20:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=695b5eac-b012-4247-891a-c6296eb37b98 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-1fb786211071 Creating 
 Container birka-kept-check-api-run-1fb786211071 Created 
2026-12-12 22:20:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=fd74b1f2-8044-40a9-ad1c-e2e21d5ba1d2 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-6e2cffce80ed Creating 
 Container birka-kept-check-api-run-6e2cffce80ed Created 
2026-12-12 22:20:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=1b0b015b-44d2-4dc7-a852-c840a99000c1 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-1422ec18758f Creating 
 Container birka-kept-check-api-run-1422ec18758f Created 
2026-12-12 22:20:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=cd2aca85-65c4-4a90-b2ae-de03aaf1d6dd role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-34128d25b85e Creating 
 Container birka-kept-check-api-run-34128d25b85e Created 
2026-12-12 22:20:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=85131e7d-e5d5-401a-a0e4-1f414b5d5ed0 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-76d68626befe Creating 
 Container birka-kept-check-api-run-76d68626befe Created 
2026-12-12 22:20:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=d3179b9f-5cfb-4bbc-b0a4-bbce5c2b7b6a role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-c7e29615158b Creating 
 Container birka-kept-check-api-run-c7e29615158b Created 
2026-12-12 22:20:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=1e2006c2-46bb-4c61-b87f-ce0baf8af632 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
bffa72fc-1aaa-4af2-8dda-96dcfa7835ce
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-d0e6d795431c Creating 
 Container birka-kept-check-api-run-d0e6d795431c Created 
2026-12-12 22:20:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=0b132624-049e-4688-82d7-85b6bac3fd33 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 into «Власний склад другого магазину» and sells one on credit to Олена Винна, 2 600, 600 paid now.

- held: Олена Винна owes SECOND 2000.00

**SECOND's money** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM cash_movement WHERE store_id = '92b987f4-ac43-401f-bce5-6584b9dfc14d') || ' ' || (SELECT count(*) FROM credit_entry WHERE kind = 'PAYMENT');
SQL
```

```
0 1
```

- DID NOT HOLD: 00:20 SECOND's first count: 500, by Зоряна, on her page; no movement, no payment

> **Finding:** 00:20 SECOND's first count: 500, by Зоряна, on her page; no movement, no payment


# Part 2. With no network: Ліна's 150 for «Витрати», Зоряна's 300 from Олена Винна; the owner blocks SECOND

> **Finding:** the rehearsal stopped: RuntimeError("lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Розділи', exact: true }).getByRole('button', { name: 'Каса', exact: true })\n")


**Removed** — ran (exit 0, 1.4 s)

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- 00:20 SECOND's first count: 500, by Зоряна, on her page; no movement, no payment
- the rehearsal stopped: RuntimeError("lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('navigation', { name: 'Розділи', exact: true }).getByRole('button', { name: 'Каса', exact: true })\n")
