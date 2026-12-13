> **First run, kept as it was.** One miss of the script, not of the app: it expected «Розділи» on the payment's screen while the payment waited, but the sections bar is out of the way while a payment's form stands at the till, by design (`App.tsx`, `TabBar away={taskScreen}`; spec S21), so the tabs read empty. The payment was kept, sent once by itself and recorded once; the sections were free after. The second run reads the screen's «← До боргів» while it waits, held by the code while a payment is kept (`credits/Debt.tsx`, `working = busy || pending !== null`), and is `rehearsal.md`.

# Rehearsal: a debt's payment kept at the till on a seller's phone: the till and the drawer while it waits

One server at main, `1a8a2bb`; started 2026-12-13 02:52:12 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Ірина Боржник's debt at MAIN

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `1a8a2bb`** — held (exit 0, 10.3 s)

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
1a8a2bb
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1a8a2bb`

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
2026-12-13 00:52:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=f635a334-1503-40ae-99f2-ba1786dbe717 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-11746613ab26 Creating 
 Container birka-kept-check-api-run-11746613ab26 Created 
2026-12-13 00:52:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=56b00ac7-853e-4381-811e-c07185d977fa role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-e74e22577422 Creating 
 Container birka-kept-check-api-run-e74e22577422 Created 
2026-12-13 00:52:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=4cee6f19-36ad-4ce3-b72c-42362514d8dc role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-38ba44efa8dd Creating 
 Container birka-kept-check-api-run-38ba44efa8dd Created 
2026-12-13 00:52:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=c4144850-a9a5-4837-ae1f-d957881f36b2 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-ec5e80954fc6 Creating 
 Container birka-kept-check-api-run-ec5e80954fc6 Created 
2026-12-13 00:52:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=ab285423-2d61-494a-9104-dcc2d9b7823c role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-1858438dbe0b Creating 
 Container birka-kept-check-api-run-1858438dbe0b Created 
2026-12-13 00:52:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=39bd0b78-b831-45f4-a4ef-fa7adbd680e2 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-c5698ffdfba3 Creating 
 Container birka-kept-check-api-run-c5698ffdfba3 Created 
2026-12-13 00:52:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=7c52d7e2-f205-4be8-a264-83f277b97371 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-7e0824b7c0b0 Creating 
 Container birka-kept-check-api-run-7e0824b7c0b0 Created 
2026-12-13 00:52:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=483453e5-3ac6-4fd6-98b4-8d23143c604c role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
7f0fc39d-18c4-4c67-883b-afdcd855b8dd
```

**Her debt's payments, as made** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(sum(amount)::text, '0') FROM credit_entry WHERE credit_id = '5045a570-ac5b-49e6-b699-af6a9c456d33' AND kind = 'PAYMENT';
SQL
```

```
1 500.00
```

- held: Ірина Боржник owes 1 500: one payment of 500 at the sale (`1 500.00`)

# Part 2. Оксана: the till's «Внесок», Ірина Боржник's debt, 300 in cash with no network

**Her debt's payments while it waits** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(sum(amount)::text, '0') FROM credit_entry WHERE credit_id = '5045a570-ac5b-49e6-b699-af6a9c456d33' AND kind = 'PAYMENT';
SQL
```

```
1 500.00
```

Оксана's sections before: ['Продаж', 'Замовлення', 'Каса', 'Ще']

While it waits: []

Her page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. ← До боргів Лоран шоколад шоколад × 1 Ірина Боржник · «Магазин на Ринку» · з 13.12 Ще не підтверджено Внесок ще не підтверджено Внесок 300,00 грн готівкою за «Лоран шоколад шоколад × 1» — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 02:52. Запишіть цю операцію на папері з позначкою «у телефоні — Оксана» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевіряємо кожні 20 с Перевірити результат внеску Винні 1 500,00 грн Сплачено`

The debt's payments on the server: 1 500.00

- held: kept, never sent: «Внесок ще не підтверджено» on her page; nothing recorded

- DID NOT HOLD: while it waits, «Продаж», «Замовлення» and «Каса» are unavailable on her phone, as the code reads: []

> **Finding:** while it waits, «Продаж», «Замовлення» and «Каса» are unavailable on her phone, as the code reads: []


# Part 3. Оксана's page back on the network

Оксана's page left open, back on the network: ['POST /api/v1/credits/5045a570-ac5b-49e6-b699-af6a9c456d33/payments 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Внесок записано один раз" [level=3]']; keeps []

**Her debt's payments after her page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(sum(amount)::text, '0') FROM credit_entry WHERE credit_id = '5045a570-ac5b-49e6-b699-af6a9c456d33' AND kind = 'PAYMENT';
SQL
```

```
2 800.00
```

Оксана's sections after: ['Продаж', 'Замовлення', 'Каса', 'Ще']

- held: the payment sent once by itself, recorded once (`2 800.00`); her phone keeps nothing of it: ['POST /api/v1/credits/5045a570-ac5b-49e6-b699-af6a9c456d33/payments 201']

- held: her sections free again: ['Продаж', 'Замовлення', 'Каса', 'Ще']

The pages' console errors: {'oksana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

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
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- while it waits, «Продаж», «Замовлення» and «Каса» are unavailable on her phone, as the code reads: []
