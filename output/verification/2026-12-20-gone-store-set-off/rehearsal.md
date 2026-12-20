# Rehearsal: a set-off kept on a store manager's phone, then the store blocked and archived for good

One server at main, `b10b81d`; started 2026-12-20 21:52:12 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets. The phone: a headless Chromium page (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, opened without a Telegram version.

# Part 1. Installed at main, `b10b81d`; SECOND returns a coat to «Зоря» and owes it an invoice; it then holds nothing, as a store archived must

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

**Install step 3, the images, at `b10b81d`** — held (exit 0, 1.6 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.1s done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `b10b81d`** — held (exit 0, 10.3 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.8 s)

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
2026-12-20 19:52:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=7fa78227-0327-47e8-8459-5434f645caa7 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-37c34a01caa6 Creating 
 Container birka-kept-check-api-run-37c34a01caa6 Created 
2026-12-20 19:52:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=f758d684-7ece-4c59-b86e-14fa49d270db role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-8887a57f37f9 Creating 
 Container birka-kept-check-api-run-8887a57f37f9 Created 
2026-12-20 19:52:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=317b790b-1c14-43d6-9230-a8a480416d22 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-98b832e1f4f0 Creating 
 Container birka-kept-check-api-run-98b832e1f4f0 Created 
2026-12-20 19:52:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=597375db-50c3-47ed-84f0-3db26a96eb00 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-8a4b8367edaf Creating 
 Container birka-kept-check-api-run-8a4b8367edaf Created 
2026-12-20 19:52:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=1cf0c2b4-1c69-4583-9f9e-8b5b8436bf09 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-10934212341f Creating 
 Container birka-kept-check-api-run-10934212341f Created 
2026-12-20 19:52:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=c1c64497-0ca8-4a53-a159-c2b8f8d4ebd1 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-6424578591bd Creating 
 Container birka-kept-check-api-run-6424578591bd Created 
2026-12-20 19:52:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=1e19c112-c87d-4207-814a-eece62d4c7ca role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-c9b591eed95f Creating 
 Container birka-kept-check-api-run-c9b591eed95f Created 
2026-12-20 19:52:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=bd3c06df-8063-42d1-af83-ca6b2a0b43fb role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-4eff4185da2b Creating 
 Container birka-kept-check-api-run-4eff4185da2b Created 
2026-12-20 19:52:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=bddab9d6-32a7-459e-87ad-ad82a2927d0d role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
9907fb0a-7adc-4c74-bcda-cf704a52bfc0
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
b10b81d
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `b10b81d`; Ліна manages SECOND alone; SECOND received a coat into its own warehouse, returned it to «Зоря», holds nothing and owes it 3 000

# Part 2 (G1). Ліна's set-off on SECOND's invoice to «Зоря», kept; the owner blocks SECOND, then archives it

Kept: True, ['supplier-invoice-pending']. The owner: [('BLOCKED', 200, 'BLOCKED'), ('ARCHIVED', 200, 'ARCHIVED')]

Ліна's page back on the network sent nothing by itself; «Перевірити результат заліку» pressed, as its words ask.

Ліна's page left open, back on the network: ['POST /api/v1/supplier-invoices/785f01b2-1532-456f-a482-f4471f42e1bc/set-offs 403']; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Магазин закрито, він в архіві: операції в ньому не проводяться."', '- heading "Історія" [level=3]']; keeps ['supplier-invoice-pending']

Left open, back on the network: sent ['POST /api/v1/supplier-invoices/785f01b2-1532-456f-a482-f4471f42e1bc/set-offs 403']; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Магазин закрито, він в архіві: операції в ньому не проводяться."', '- heading "Історія" [level=3]']; keeps ['supplier-invoice-pending'].

Ліна's page: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Зоря Магазин у ТЦ · Ліна Ще не підтверджено Залік ще не підтверджено Невідомо, чи записано залік. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 21:52. Перевірити результат заліку Магазин закрито, він в архіві: операції в ньому не проводяться. Записано 20.12, 21:52 · Ліна · накладна № 1 Винні 3 000,00 грн Сплачено 0,00 грн з 3 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

«Перевірити результат заліку» pressed twice more: [(['POST /api/v1/supplier-invoices/785f01b2-1532-456f-a482-f4471f42e1bc/set-offs 403'], '- heading "Зоря" [level=1] | - heading "Залік ще не підтверджено" [level=3] | - alert: "Магазин закрито, він в архіві: операції в ньому не проводяться." | - heading "Історія" [level=3]'), (['POST /api/v1/supplier-invoices/785f01b2-1532-456f-a482-f4471f42e1bc/set-offs 403'], '- heading "Зоря" [level=1] | - heading "Залік ще не підтверджено" [level=3] | - alert: "Магазин закрито, він в архіві: операції в ньому не проводяться." | - heading "Історія" [level=3]')]

The app opened again: `Магазин у ТЦ · Ліна Магазин закрито, в архіві з 20.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`.

Her stores as the server tells her: [('SECOND', 'ARCHIVED', [])]. The stub shown False; it keeps ['supplier-invoice-pending']. The buttons on her page: ['  - button "Спробувати ще раз"']. «Зоря»'s invoice as the server has it: OPEN, owed 3000.00, entries []

- held: kept while SECOND traded; SECOND blocked, then archived ([('BLOCKED', 200, 'BLOCKED'), ('ARCHIVED', 200, 'ARCHIVED')]); back on the network it sends nothing by itself; 3 presses at its button, each refused (403); the phone holds it, also opened again (the stub shown: False; «Магазин закрито, він в архіві: операції в ньому не проводяться.» on the page left open: True); nothing recorded, the invoice owes 3 000

# Part 3 (G2). The owner writes the invoice off from MAIN; SECOND opened again; Ліна's set-off at its button

Written off: 200; the invoice: WRITTEN_OFF, owed 0.00, entries ['WRITE_OFF']; Ліна's phone keeps ['supplier-invoice-pending']

SECOND opened again: 200 ACTIVE

The stub shown True; pressed: [(['POST /api/v1/supplier-invoices/785f01b2-1532-456f-a482-f4471f42e1bc/set-offs 422'], '- alert: За цією накладною вже нічого не винні. | - heading "Накладні" [level=1]')]; it keeps [].

Her page: `Сьогодні Продаж Замовлення Гроші Ще За цією накладною вже нічого не винні. ← Гроші Накладні Записати накладну Магазин у ТЦ · Ліна Винні зараз Усі Постачальник Усі постачальники Нічого не винні Зараз магазин нічого не винен постачальникам. Кожна накладна — окремий борг: сплачують частинами, без графіка. Записати накладну Накладні магазинів, що не працюють`

«Зоря»'s invoice: WRITTEN_OFF, owed 0.00, entries ['WRITE_OFF']

- held: written off from MAIN while SECOND was archived; SECOND opened again, Ліна's set-off, still kept, is refused at its button (['POST /api/v1/supplier-invoices/785f01b2-1532-456f-a482-f4471f42e1bc/set-offs 422']): nothing recorded against the invoice written off, owed 0; the phone then keeps: []

The page's console errors: ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 422 ()']

**Removed** — ran (exit 0, 1.4 s)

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
