> **First run, kept as it was.** Two misses of the script, not of the app: its database check named a table `credit` (it is `customer_credit`), and it closed the drawer on the same business day as the first count, without moving that count a business day back as every close rehearsal does, so «Закрити касу» was not offered. Everything the app was asked held. The second run is `rehearsal.md`.

# Rehearsal: a buyer's two debts paid off one after the other from her card in «Покупці»

One server at main, `1a8a2bb`; started 2026-12-13 02:42:22 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Ірина Боржник's two debts; MAIN's first count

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 2.7 s)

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
2026-12-13 00:42:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=686169d4-e38e-42b9-90fc-45c9ace6a14a role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-233875e225d2 Creating 
 Container birka-kept-check-api-run-233875e225d2 Created 
2026-12-13 00:42:41 [info     ] people.granted                 [app.modules.identity.people] membership_id=df7831ae-18a1-4215-b65f-3a3167f68790 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-518b6066fad3 Creating 
 Container birka-kept-check-api-run-518b6066fad3 Created 
2026-12-13 00:42:42 [info     ] people.granted                 [app.modules.identity.people] membership_id=1fb4185a-ca10-4ae5-8ab8-09cf258e68c6 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-59701829b133 Creating 
 Container birka-kept-check-api-run-59701829b133 Created 
2026-12-13 00:42:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=5bb319eb-c112-4077-a506-ae9c4048cb24 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-238c3aa2b191 Creating 
 Container birka-kept-check-api-run-238c3aa2b191 Created 
2026-12-13 00:42:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=3955c439-17a2-4150-9efb-0dff79a2117b role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-eedadaabd99e Creating 
 Container birka-kept-check-api-run-eedadaabd99e Created 
2026-12-13 00:42:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=4372b57b-4c87-49ec-b418-37c3c0ebbfbe role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-2847256fa845 Creating 
 Container birka-kept-check-api-run-2847256fa845 Created 
2026-12-13 00:42:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=235e053f-3470-4597-88d6-b75eeaba9003 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-b132c32dcbda Creating 
 Container birka-kept-check-api-run-b132c32dcbda Created 
2026-12-13 00:42:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=ffe9e7eb-edd9-4e8b-a3d7-5efdbecce5eb role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
a6c2b4b2-089a-4f56-8707-9fd3ecf62bd5
```

- held: two debts of Ірина Боржник: 1 500 and 1 000 owed; 02:42 MAIN's first count, 1 000

# Part 2. Оксана, «Ще» › «Покупці», Ірина Боржник's card: «Внесок» twice

«Покупці»: `Продаж Замовлення Каса Ще ← Ще Покупці Ті, хто купує частинами Ім’я або телефон Винні зараз Сплачені Списані МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 2 500,00 грн 1 покупець · 2 борги ІБ Ірина Боржник 0671234567 · 2 борги · останній внесок 13.12 2 500,00 грн Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.`

Her card: `Продаж Замовлення Каса Ще ← Покупці Ірина Боржник Магазин на Ринку · Оксана ІБ 0671234567 Скопіювати МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 2 500,00 грн Лоран бежевий бежевий × 1 Сплачено 800,00 грн з 1 800,00 грн 1 000,00 грн Лоран шоколад шоколад × 1 Сплачено 500,00 грн з 2 000,00 грн 1 500,00 грн ІСТОРІЯ 13.12 «Магазин на Ринку» Внесок · готівка 02:42 · Власниця · Лоран бежевий бежевий × 1 800,00 грн 13.12 «Магазин на Ринку» Частинами 02:42 · Лоран бежевий бежевий × 1 1 800,00 грн 13.12 «Магазин на Ринку» Внесок · готівка 02:42 · Власниця · Лоран шоколад шоколад × 1 500,00 грн 13.12 «Магазин на Ринку» Частинами 02:42 · Лоран шоколад шоколад × 1 2 000,00 грн Ім’я й телефон зберігаємо, поки є борг, і ще рік після того, як його закрито (3 роки — після списання). Внесок`

«На який борг вносить?»: `На який борг вносить?
Лоран бежевий бежевий × 1
з 13.12 · останній внесок 13.12
1 000,00 грн
Лоран шоколад шоколад × 1
з 13.12 · останній внесок 13.12
1 500,00 грн`

The first paid: `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 1 500,00 грн Внесок 1 500,00 грн прийнято готівкою. Борг сплачено повністю. Лоран шоколад шоколад × 1 Борг сплачено повністю. Усього винні магазину «Магазин на Ринку» 1 000,00 грн Відкрити борг Ірина Боржник`

Back on her card: `Продаж Замовлення Каса Ще ← Покупці Ірина Боржник Магазин на Ринку · Оксана ІБ 0671234567 Скопіювати МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 1 000,00 грн Лоран бежевий бежевий × 1 Сплачено 800,00 грн з 1 800,00 грн 1 000,00 грн Лоран шоколад шоколад × 1 Сплачено 2 000,00 грн з 2 000,00 грн Сплачено ІСТОРІЯ 13.12 «Магазин на Ринку» Внесок · готівка 02:42 · Оксана · Лоран шоколад шоколад × 1 1 500,00 грн 13.12 «Магазин на Ринку» Внесок · готівка 02:42 · Власниця · Лоран бежевий бежевий × 1 800,00 грн 13.12 «Магазин на Ринку» Частинами 02:42 · Лоран бежевий бежевий × 1 1 800,00 грн 13.12 «Магазин на Ринку» Внесок · готівка 02:42 · Власниця · Лоран шоколад шоколад × 1 500,00 грн 13.12 «Магазин на Ринк`

The second paid: `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 1 000,00 грн Внесок 1 000,00 грн прийнято готівкою. Борг сплачено повністю. Лоран бежевий бежевий × 1 Борг сплачено повністю. Відкрити борг Ірина Боржник`

It sent ['POST /api/v1/credits/18e4bc0e-4cc7-4840-935f-9c0f0fa1b134/payments 201', 'POST /api/v1/credits/c1a2d067-e538-4241-8918-ed4df8c79499/payments 201']

- held: «Внесок» with two debts: «На який борг вносить?», both offered, nothing chosen: `Лоран бежевий бежевий × 1
з 13.12 · останній внесок 13.12
1 000,00 грн
Лоран шоколад шоколад × 1
з 13.12 · останній внесок 13.12
1 500,00 грн`

- held: the first paid in full; back on her card, «Внесок» opened the one debt left, nothing asked; it paid in full; two payments recorded, one each

**Her debts and their payments** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(c.status || ' ' || e.amount::text, ', ' ORDER BY e.amount DESC) FROM credit c JOIN credit_entry e ON e.credit_id = c.id AND e.kind = 'PAYMENT' WHERE c.id IN ('18e4bc0e-4cc7-4840-935f-9c0f0fa1b134', 'c1a2d067-e538-4241-8918-ed4df8c79499') AND e.amount IN (1500, 1000);
SQL
```

```
ERROR:  relation "credit" does not exist
LINE 1: ...e.amount::text, ', ' ORDER BY e.amount DESC) FROM credit c J...
                                                             ^
```

The database: `ERROR:  relation "credit" does not exist
LINE 1: ...e.amount::text, ', ' ORDER BY e.amount DESC) FROM credit c J...
                                                             ^`

- DID NOT HOLD: each debt paid by its own payment, both settled (`ERROR:  relation "credit" does not exist
LINE 1: ...e.amount::text, ', ' ORDER BY e.amount DESC) FROM credit c J...
                                                             ^`)

> **Finding:** each debt paid by its own payment, both settled (`ERROR:  relation "credit" does not exist
LINE 1: ...e.amount::text, ', ' ORDER BY e.amount DESC) FROM credit c J...
                                                             ^`)


# Part 3. «Покупці»: «Винні зараз», «Сплачені»

«Винні зараз»: `Продаж Замовлення Каса Ще ← Ще Покупці Ті, хто купує частинами Ім’я або телефон Винні зараз Сплачені Списані МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 0,00 грн 0 покупців · 0 боргів Зараз ніхто не винен. Борг з’являється, коли продають частинами. Новий продаж Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.`

«Сплачені»: `Продаж Замовлення Каса Ще ← Ще Покупці Ті, хто купує частинами Ім’я або телефон Винні зараз Сплачені Списані МАГАЗИН «МАГАЗИН НА РИНКУ» ІБ Ірина Боржник 0671234567 · 2 борги · закрито 13.12 Сплачено Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.`

- held: Ірина Боржник gone from «Винні зараз», under «Сплачені»

# Part 4. Оксана closes MAIN's drawer counting 3 500

> **Finding:** the rehearsal stopped: RuntimeError("oksana click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('button', { name: 'Закрити касу', exact: true })\n")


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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- each debt paid by its own payment, both settled (`ERROR:  relation "credit" does not exist
LINE 1: ...e.amount::text, ', ' ORDER BY e.amount DESC) FROM credit c J...
                                                             ^`)
- the rehearsal stopped: RuntimeError("oksana click: locator.click: Timeout 15000ms exceeded.\nCall log:\n  - waiting for getByRole('button', { name: 'Закрити касу', exact: true })\n")
