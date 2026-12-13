# Rehearsal: a debt's payment kept at the till on a seller's phone: the till and the drawer while it waits

One server at main, `1a8a2bb`; started 2026-12-13 02:53:49 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.2 s)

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
1a8a2bb
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1a8a2bb`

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
2026-12-13 00:54:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=9703be98-892d-4fa8-94c9-cb721a2dd892 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-a7a6bccf5d44 Creating 
 Container birka-kept-check-api-run-a7a6bccf5d44 Created 
2026-12-13 00:54:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=f58cd518-830d-4db8-9bec-7cd96800b2d2 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-46bf488b4e29 Creating 
 Container birka-kept-check-api-run-46bf488b4e29 Created 
2026-12-13 00:54:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=006ee68d-60e1-4ad8-99f0-9ce5650fb4ed role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-1ee87649937c Creating 
 Container birka-kept-check-api-run-1ee87649937c Created 
2026-12-13 00:54:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=a1dfb13e-9303-4818-b68f-be6cfe7523f6 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-4905069efe80 Creating 
 Container birka-kept-check-api-run-4905069efe80 Created 
2026-12-13 00:54:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=6cc4e907-2f48-40f7-ba8e-362a0ac7ad89 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-8ce2f1998cfd Creating 
 Container birka-kept-check-api-run-8ce2f1998cfd Created 
2026-12-13 00:54:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=2feb0ffa-6be1-43cd-be68-cbbc2d724413 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-3721b23b93b9 Creating 
 Container birka-kept-check-api-run-3721b23b93b9 Created 
2026-12-13 00:54:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=26cfda83-8580-48a7-8b8e-cfa1ee5d9dd6 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-039206e5f5a8 Creating 
 Container birka-kept-check-api-run-039206e5f5a8 Created 
2026-12-13 00:54:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=bde356f4-bd86-4b65-8424-4cde76796458 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
0667f544-bf15-4eec-845c-189fc334a90a
```

**Her debt's payments, as made** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(sum(amount)::text, '0') FROM credit_entry WHERE credit_id = '85a490b7-fe25-44f3-9c72-18a3d81d9079' AND kind = 'PAYMENT';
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
SELECT count(*) || ' ' || coalesce(sum(amount)::text, '0') FROM credit_entry WHERE credit_id = '85a490b7-fe25-44f3-9c72-18a3d81d9079' AND kind = 'PAYMENT';
SQL
```

```
1 500.00
```

Оксана's sections before: ['Продаж', 'Замовлення', 'Каса', 'Ще']

While it waits: []; «← До боргів» disabled: [True]

Her page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. ← До боргів Лоран шоколад шоколад × 1 Ірина Боржник · «Магазин на Ринку» · з 13.12 Ще не підтверджено Внесок ще не підтверджено Внесок 300,00 грн готівкою за «Лоран шоколад шоколад × 1» — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 02:54. Запишіть цю операцію на папері з позначкою «у телефоні — Оксана» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевіряємо кожні 20 с Перевірити результат внеску Винні 1 500,00 грн Сплачено`

The debt's payments on the server: 1 500.00

- held: kept, never sent: «Внесок ще не підтверджено» on her page; nothing recorded

- held: while it waits, its screen holds her: no sections on it (a payment's form at the till, by design) and «← До боргів» held, as the code reads: sections [], «← До боргів» disabled [True]

# Part 3. Оксана's page back on the network

Оксана's page left open, back on the network: ['POST /api/v1/credits/85a490b7-fe25-44f3-9c72-18a3d81d9079/payments 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Внесок записано один раз" [level=3]']; keeps []

**Her debt's payments after her page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(sum(amount)::text, '0') FROM credit_entry WHERE credit_id = '85a490b7-fe25-44f3-9c72-18a3d81d9079' AND kind = 'PAYMENT';
SQL
```

```
2 800.00
```

Оксана's sections after: ['Продаж', 'Замовлення', 'Каса', 'Ще']

- held: the payment sent once by itself, recorded once (`2 800.00`); her phone keeps nothing of it: ['POST /api/v1/credits/85a490b7-fe25-44f3-9c72-18a3d81d9079/payments 201']

- held: her sections free again: ['Продаж', 'Замовлення', 'Каса', 'Ще']

The pages' console errors: {'oksana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED']}

**Removed** — ran (exit 0, 1.1 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-caddy-1 Stopped 
 Container birka-kept-check-caddy-1 Removing 
 Container birka-kept-check-caddy-1 Removed 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-web-1 Stopping 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-web-1 Stopped 
 Container birka-kept-check-web-1 Removing 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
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

None.
