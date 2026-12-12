> **The first run, kept as it ran.** Its first two checks held. It then stopped on the script: after Ліна's count of Марсель 50, the count's sheet goes on to the next position by itself (Stocktake.tsx, `count`), and the script tapped 52's cell under it. The rerun counts 52 in the sheet ([rehearsal.md](rehearsal.md)).

# Rehearsal: «Завершити» pressed by a seller on a stocktake left open, and a delivery kept while its person is taken out of SECOND

One server at main, `1f6ef6f`; started 2026-12-12 13:30:25 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1f6ef6f`; SECOND's goods in its own warehouse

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.1 s)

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
2026-12-12 11:30:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=03e3eac6-d60f-43dc-b79f-6ee74adc5dde role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b9ff54fa7f9d Creating 
 Container birka-kept-check-api-run-b9ff54fa7f9d Created 
2026-12-12 11:30:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=3281f048-bebd-452e-8668-160972db8eb2 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-2a696c14944f Creating 
 Container birka-kept-check-api-run-2a696c14944f Created 
2026-12-12 11:30:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=b7c30601-988f-4717-b15a-f8ed420c4cb8 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-f95e3d465038 Creating 
 Container birka-kept-check-api-run-f95e3d465038 Created 
2026-12-12 11:30:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=bf21f2bb-1e03-4ff9-8016-7a06b8b57e8a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-ac4783b71ff9 Creating 
 Container birka-kept-check-api-run-ac4783b71ff9 Created 
2026-12-12 11:30:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=635b760d-4043-4a1b-b562-9d00acaf7764 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-216c095be5a5 Creating 
 Container birka-kept-check-api-run-216c095be5a5 Created 
2026-12-12 11:30:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=37ad3a14-ca9a-468f-8c29-40a9eccfaded role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-eedd18f5adb3 Creating 
 Container birka-kept-check-api-run-eedd18f5adb3 Created 
2026-12-12 11:30:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=1de7496c-ca10-4e7f-a454-78535ba19536 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-c196b30665de Creating 
 Container birka-kept-check-api-run-c196b30665de Created 
2026-12-12 11:30:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=7a651bbc-c542-4ff5-8729-5b2a9069f409 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна" --approved-by 700000401
```

```
Container birka-kept-check-api-run-0ee60a1a193c Creating 
 Container birka-kept-check-api-run-0ee60a1a193c Created 
2026-12-12 11:30:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=64ec2833-c070-49b1-a03a-a96bea524a43 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
447c36d3-c015-4a5d-a5bb-ff5b95cac59b
```

**SECOND's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT sz.code || ':' || sum(b.quantity) FROM inventory b JOIN size sz ON sz.id = b.size_id JOIN stock_location l ON l.id = b.location_id WHERE l.code = 'BOOTSTRAP-CHILD' GROUP BY sz.code ORDER BY sz.code;
SQL
```

```
50:3
52:2
```

- held: Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «Власний склад другого магазину»: 50:3 52:2

# Case F. Ліна begins a stocktake of SECOND's own warehouse and counts both positions; the owner makes her a seller; she presses «Завершити» on the page left open

> **Finding:** the rehearsal stopped: RuntimeError('lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole(\'region\', { name: \'Інвентаризація\', exact: true }).getByRole(\'group\', { name: \'Марсель чорний чорний\', exact: true }).getByRole(\'button\', { name: /^52, в обліку/ })\n    - locator resolved to <button type="button" aria-haspopup="dialog" aria-label="52, в обліку 2" class="size-cell count-cell" data-position="ccdf37a0-177c-40f3-b177-2fdef2aeea88:d3fed32b-dd80-4197-9471-7acad1d332b9">…</button>\n  - attempting click action\n    2 × waiting for element to be visible, enabled and stable\n      - element is visible, enabled and')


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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('lina click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole(\'region\', { name: \'Інвентаризація\', exact: true }).getByRole(\'group\', { name: \'Марсель чорний чорний\', exact: true }).getByRole(\'button\', { name: /^52, в обліку/ })\n    - locator resolved to <button type="button" aria-haspopup="dialog" aria-label="52, в обліку 2" class="size-cell count-cell" data-position="ccdf37a0-177c-40f3-b177-2fdef2aeea88:d3fed32b-dd80-4197-9471-7acad1d332b9">…</button>\n  - attempting click action\n    2 × waiting for element to be visible, enabled and stable\n      - element is visible, enabled and')
