> **The first run, kept as it ran.** Its one check that did not hold was the script's: it expected Ліна's 1 000 to name SECOND as the store that paid, but a payment made at the invoice's own store names none (`paid_at` is set only for a payment made elsewhere, `suppliers/invoices.py`); the list, the plate, the result and the 1 500 owed were as expected. The rerun expects `None` ([rehearsal.md](rehearsal.md)).

# Rehearsal: a blocked store's invoice — paid on Лариса's phone through MAIN, a payment cancelled

One server at main, `80c8430`; started 2026-12-12 11:14:13 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phone: a headless Chromium page (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `80c8430`; SECOND's borrowed goods sold and marked sold; Ліна pays 1 000 at SECOND; the owner blocks SECOND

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.4 s)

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
2026-12-12 09:14:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=babb9a6b-d610-432a-8996-3aa7aa2929d8 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-acfc3f4bca76 Creating 
 Container birka-kept-check-api-run-acfc3f4bca76 Created 
2026-12-12 09:14:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=e33d08f1-f02a-41d1-9ea2-b97124d62965 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-75547bbf48e0 Creating 
 Container birka-kept-check-api-run-75547bbf48e0 Created 
2026-12-12 09:14:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=4e73702a-4041-42ea-ae73-138e0f81bb1d role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-0e96cb2b83d4 Creating 
 Container birka-kept-check-api-run-0e96cb2b83d4 Created 
2026-12-12 09:14:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=36bf21bd-6808-40a9-bee7-a06b208662b6 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-77a2a8afafc7 Creating 
 Container birka-kept-check-api-run-77a2a8afafc7 Created 
2026-12-12 09:14:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=2eee0ec5-0815-4b6e-991c-3fd9a16106fe role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-fd7edeaf5004 Creating 
 Container birka-kept-check-api-run-fd7edeaf5004 Created 
2026-12-12 09:14:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=59238017-6940-46a0-a31b-5d25c24f6efe role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-ac6a4efef358 Creating 
 Container birka-kept-check-api-run-ac6a4efef358 Created 
2026-12-12 09:14:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=ad6f4965-2032-446c-8ada-600d17f4bd7d role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-c985fe560605 Creating 
 Container birka-kept-check-api-run-c985fe560605 Created 
2026-12-12 09:14:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=c19e1f2e-3f5a-43cb-892a-cf4bd1b4e023 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-18f2b9c84334 Creating 
 Container birka-kept-check-api-run-18f2b9c84334 Created 
2026-12-12 09:14:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=655bb2d5-7122-4180-8569-affc5dd8530c role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
7cdebb0f-f9dc-4efa-8f40-dcf3b18d39a4
```

Ліна marks the two borrowed sold: 201 {"id":"9f008722-8af5-471a-90e6-6365334840eb","store_id":"264e42b1-8a7a-4ec8-a723-398aab7e343e","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"fd9abd58-5718-4127-8656-889438f27ad4","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"0.00","set_off":"0.00","written_off":"0.00","owed":"4000.00","by":"Ліна",

Ліна pays 1 000 at SECOND: 201 {"id":"9f008722-8af5-471a-90e6-6365334840eb","store_id":"264e42b1-8a7a-4ec8-a723-398aab7e343e","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"fd9abd58-5718-4127-8656-889438f27ad4","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"1000.00","set_off":"0.00","written_off":"0.00","owed":"3000.00","by":"Лін

The block's answer: 200 {"id":"264e42b1-8a7a-4ec8-a723-398aab7e343e","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T09:14:36.917988Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T09:14:36.916186Z"}]}

SECOND, as the server has it: BLOCKED

- held: Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, into SECOND's own warehouse; Тетяна sells both; Ліна marks them sold: an invoice of 4 000; she pays 1 000 of it at SECOND: 3 000 owed; the owner blocks SECOND

# Case M. Лариса pays 1 500 of SECOND's invoice on her phone, through MAIN, SECOND blocked

The invoices MAIN pays for stores that do not trade: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Накладні магазинів, що не працюють Магазин на Ринку · Лариса Винні зараз Усі Постачальник Усі постачальники Сусідня крамниця 3 000,00 грн 12.12 · Ліна · сплачено 1 000,00 грн з 4 000,00 грн магазин «Магазин у ТЦ» · за продане позичене: Марсель чорний чорний, 52 × 2 Сплатити`

Its card: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Сусідня крамниця Магазин на Ринку · Лариса Записано 12.12, 11:14 · Ліна За продане позичене: Марсель чорний чорний, 52 × 2. Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ». Винні 3 000,00 грн Сплачено 1 000,00 грн з 4 000,00 грн · остання оплата 12.12 ІСТОРІЯ Скасувати: 12.12 Оплата 1 000,00 грн Ліна 1 000,00 грн Сплатити`

The result: `Оплату записано 1 500,00 грн Сусідня крамниця · накладна від 12.12 Залишок 1 500,00 грн.`

The invoice, as the server has it: OPEN, owed 1500.00; payments [('1000.00', None, 'Ліна'), ('1500.00', 'Магазин на Ринку', 'Лариса')]

- DID NOT HOLD: case M: on Лариса's phone MAIN lists SECOND's invoice among the stores that do not trade; its card says «Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ».»; she pays 1 500 on the keypad: «Залишок 1 500,00 грн.»; the server has it paid through «Магазин на Ринку» by Лариса beside Ліна's 1 000 at SECOND, 1 500 owed

> **Finding:** case M: on Лариса's phone MAIN lists SECOND's invoice among the stores that do not trade; its card says «Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ».»; she pays 1 500 on the keypad: «Залишок 1 500,00 грн.»; the server has it paid through «Магазин на Ринку» by Лариса beside Ліна's 1 000 at SECOND, 1 500 owed


# Case N. Ліна's 1 000, paid at SECOND before the block, cancelled as a mistake

The owner cancels it where it is owed (SECOND): 403 {"code":"STORE_NOT_TRADING","message":"This store is not trading","details":{"store_id":"264e42b1-8a7a-4ec8-a723-398aab7e343e","state":"BLOCKED"}}

Ліна cancels it through MAIN: 403 {"code":"FORBIDDEN_STORE","message":"You do not have access to this store","details":{"store_id":"bd25043f-be93-4614-9b91-7bb148972398"}}

Лариса cancels it through MAIN: 200 {"id":"9f008722-8af5-471a-90e6-6365334840eb","store_id":"264e42b1-8a7a-4ec8-a723-398aab7e343e","store_name":"Магазин у ТЦ","store_state":"BLOCKED","supplier":{"id":"fd9abd58-5718-4127-8656-889438f27ad4","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"1500.00","set_off":"0.00","written_off":"0.00","owed":"2500.00","by":"Лі

- held: case N: Ліна's 1 000 is refused cancelled at SECOND (403 `STORE_NOT_TRADING`) and by Ліна through MAIN (403 `FORBIDDEN_STORE`); Лариса cancels it through MAIN with its reason: 2 500 owed again

The page's console errors: {'larysa': []}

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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- case M: on Лариса's phone MAIN lists SECOND's invoice among the stores that do not trade; its card says «Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ».»; she pays 1 500 on the keypad: «Залишок 1 500,00 грн.»; the server has it paid through «Магазин на Ринку» by Лариса beside Ліна's 1 000 at SECOND, 1 500 owed
