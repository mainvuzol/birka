# Rehearsal: a set-off kept on a store manager's phone, then the store blocked

One server at main, `132a69e`; started 2026-12-20 17:09:40 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets. The phone: a headless Chromium page (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, opened without a Telegram version.

# Part 1. Installed at main, `132a69e`; SECOND returns a coat to «Зоря» and owes it an invoice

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

**Install step 3, the images, at `132a69e`** — held (exit 0, 7.5 s)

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

**Install step 4 and 8's directory, at `132a69e`** — held (exit 0, 10.6 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.2 s)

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
2026-12-20 15:10:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=4c57a002-d680-4eaa-a9ec-d862c8585a75 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-8dc904cea34d Creating 
 Container birka-kept-check-api-run-8dc904cea34d Created 
2026-12-20 15:10:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=124f629c-c90d-4a1a-a5d0-bfdbeee3bf70 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-6c84ca58bc05 Creating 
 Container birka-kept-check-api-run-6c84ca58bc05 Created 
2026-12-20 15:10:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=cb686b11-e539-4b0a-8b0e-3bc198a81468 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-bac50c5826b4 Creating 
 Container birka-kept-check-api-run-bac50c5826b4 Created 
2026-12-20 15:10:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=4cde6bd3-4961-4949-ac3d-aa5c17fa855a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-5ddaf29bdae0 Creating 
 Container birka-kept-check-api-run-5ddaf29bdae0 Created 
2026-12-20 15:10:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=e7e6c943-828b-4596-880b-7463fb3628f0 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-c64290cd86a2 Creating 
 Container birka-kept-check-api-run-c64290cd86a2 Created 
2026-12-20 15:10:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=f6cd2ac3-1978-43d7-b5ab-656de1365bef role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-77964bc3a6cc Creating 
 Container birka-kept-check-api-run-77964bc3a6cc Created 
2026-12-20 15:10:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=45f9ae24-bf40-4ffa-83d1-dfc0bae78809 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-df2c89781712 Creating 
 Container birka-kept-check-api-run-df2c89781712 Created 
2026-12-20 15:10:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=65f046f1-e464-479b-b001-470c33cc21e5 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-80e8649d8fc5 Creating 
 Container birka-kept-check-api-run-80e8649d8fc5 Created 
2026-12-20 15:10:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=a0f7fe4b-1baf-4028-b133-ac5247d5a633 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
ab331501-6271-4efe-b1ec-273aae6d65b9
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
132a69e
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `132a69e`; Ліна manages SECOND alone; SECOND received two coats into its own warehouse, returned one to «Зоря» and owes it 3 000

# Part 2 (B1). Ліна's set-off on SECOND's invoice to «Зоря», kept; the owner blocks SECOND

Kept: True, ['supplier-invoice-pending']. The block: 200 BLOCKED

Ліна's page back on the network sent nothing by itself; «Перевірити результат заліку» pressed, as its words ask.

Ліна's page left open, back on the network: ['POST /api/v1/supplier-invoices/d0aa3ced-277a-446c-a1c1-3498b3e21944/set-offs 403']; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- heading "Історія" [level=3]']; keeps ['supplier-invoice-pending']

Left open, back on the network: sent ['POST /api/v1/supplier-invoices/d0aa3ced-277a-446c-a1c1-3498b3e21944/set-offs 403']; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- heading "Історія" [level=3]']; keeps ['supplier-invoice-pending'].

Ліна's page: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Зоря Магазин у ТЦ · Ліна Ще не підтверджено Залік ще не підтверджено Невідомо, чи записано залік. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 17:10. Перевірити результат заліку Магазин заблоковано власником: операції в ньому зупинено. Записано 20.12, 17:10 · Ліна · накладна № 1 Винні 3 000,00 грн Сплачено 0,00 грн з 3 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

«Перевірити результат заліку» pressed twice more: [(['POST /api/v1/supplier-invoices/d0aa3ced-277a-446c-a1c1-3498b3e21944/set-offs 403'], '- heading "Зоря" [level=1] | - heading "Залік ще не підтверджено" [level=3] | - alert: "Магазин заблоковано власником: операції в ньому зупинено." | - heading "Історія" [level=3]'), (['POST /api/v1/supplier-invoices/d0aa3ced-277a-446c-a1c1-3498b3e21944/set-offs 403'], '- heading "Зоря" [level=1] | - heading "Залік ще не підтверджено" [level=3] | - alert: "Магазин заблоковано власником: операції в ньому зупинено." | - heading "Історія" [level=3]')]

The app opened again: `Магазин у ТЦ · Ліна Магазин заблоковано власником з 20.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`.

The stub shown False; it keeps ['supplier-invoice-pending']. «Зоря»'s invoice as the server has it: OPEN, owed 3000.00, entries []

- held: kept while SECOND traded; SECOND blocked; back on the network it sends nothing by itself; 3 presses at its button, each refused (403); the phone holds it, also opened again (the stub shown: False; «Магазин заблоковано власником: операції в ньому зупинено.» on the page left open: True); nothing recorded, the invoice owes 3 000

# Part 3 (B2). SECOND lets trade again; the held set-off at its button

SECOND trading again: 200 ACTIVE

Pressed: [(['POST /api/v1/supplier-invoices/d0aa3ced-277a-446c-a1c1-3498b3e21944/set-offs 201'], '- heading "Накладні" [level=1] | - status: | - heading "Залік записано один раз" [level=3]')]; it keeps []. «Зоря»'s invoice: OPEN, owed 2000.00, entries ['SET_OFF']

- held: with SECOND trading again the held set-off lands at its button, once: the invoice owes 2 000; the phone keeps nothing

The page's console errors: ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()']

**Removed** — ran (exit 0, 1.4 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
