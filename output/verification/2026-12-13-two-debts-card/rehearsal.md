# Rehearsal: a buyer's two debts paid off one after the other from her card in «Покупці»

One server at main, `1a8a2bb`; started 2026-12-13 02:45:39 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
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
2026-12-13 00:45:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=39ebc106-fb23-4987-a978-fd84ceba4570 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b75902a4469a Creating 
 Container birka-kept-check-api-run-b75902a4469a Created 
2026-12-13 00:45:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=349909b6-da6b-4bae-8142-b2126e8af719 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-ee045fdd7017 Creating 
 Container birka-kept-check-api-run-ee045fdd7017 Created 
2026-12-13 00:45:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=009d0271-ffd2-45ab-aa82-7489537a21ae role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-445996050ff1 Creating 
 Container birka-kept-check-api-run-445996050ff1 Created 
2026-12-13 00:45:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=b6f92b7e-52f8-4000-a2b1-b663a963702a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-ca413d5a5bee Creating 
 Container birka-kept-check-api-run-ca413d5a5bee Created 
2026-12-13 00:45:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=cba2e844-fc42-4aad-8252-6b855d87391e role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-edfd498203ca Creating 
 Container birka-kept-check-api-run-edfd498203ca Created 
2026-12-13 00:46:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=ec34b9c0-231b-410e-9198-c305ae1ff02a role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-a6931787c60b Creating 
 Container birka-kept-check-api-run-a6931787c60b Created 
2026-12-13 00:46:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=902a7936-1016-461b-98a2-d92a285c2634 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-0d9e5cbaf333 Creating 
 Container birka-kept-check-api-run-0d9e5cbaf333 Created 
2026-12-13 00:46:02 [info     ] people.granted                 [app.modules.identity.people] membership_id=7bd29c3e-75cc-4e49-9450-6552b1432d36 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
fb837296-4c3f-4cae-978e-8b4cb712d6e0
```

**Staged: the first count moved one business day back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT number || ' ' || business_day || ' ' || is_opening || ' ' || counted FROM cash_close ORDER BY number;
SQL
```

```
SET
UPDATE 1
1 2026-12-11 true 1000.00
```

The closes now: `SET
UPDATE 1
1 2026-12-11 true 1000.00`

- held: two debts of Ірина Боржник: 1 500 and 1 000 owed; 02:46 MAIN's first count, 1 000, a business day back

# Part 2. Оксана, «Ще» › «Покупці», Ірина Боржник's card: «Внесок» twice

«Покупці»: `Продаж Замовлення Каса Ще ← Ще Покупці Ті, хто купує частинами Ім’я або телефон Винні зараз Сплачені Списані МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 2 500,00 грн 1 покупець · 2 борги ІБ Ірина Боржник 0671234567 · 2 борги · останній внесок 13.12 2 500,00 грн Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.`

Her card: `Продаж Замовлення Каса Ще ← Покупці Ірина Боржник Магазин на Ринку · Оксана ІБ 0671234567 Скопіювати МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 2 500,00 грн Лоран бежевий бежевий × 1 Сплачено 800,00 грн з 1 800,00 грн 1 000,00 грн Лоран шоколад шоколад × 1 Сплачено 500,00 грн з 2 000,00 грн 1 500,00 грн ІСТОРІЯ 13.12 «Магазин на Ринку» Внесок · готівка 02:46 · Власниця · Лоран бежевий бежевий × 1 800,00 грн 13.12 «Магазин на Ринку» Частинами 02:46 · Лоран бежевий бежевий × 1 1 800,00 грн 13.12 «Магазин на Ринку» Внесок · готівка 02:46 · Власниця · Лоран шоколад шоколад × 1 500,00 грн 13.12 «Магазин на Ринку» Частинами 02:46 · Лоран шоколад шоколад × 1 2 000,00 грн Ім’я й телефон зберігаємо, поки є борг, і ще рік після того, як його закрито (3 роки — після списання). Внесок`

«На який борг вносить?»: `На який борг вносить?
Лоран бежевий бежевий × 1
з 13.12 · останній внесок 13.12
1 000,00 грн
Лоран шоколад шоколад × 1
з 13.12 · останній внесок 13.12
1 500,00 грн`

The first paid: `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 1 500,00 грн Внесок 1 500,00 грн прийнято готівкою. Борг сплачено повністю. Лоран шоколад шоколад × 1 Борг сплачено повністю. Усього винні магазину «Магазин на Ринку» 1 000,00 грн Відкрити борг Ірина Боржник`

Back on her card: `Продаж Замовлення Каса Ще ← Покупці Ірина Боржник Магазин на Ринку · Оксана ІБ 0671234567 Скопіювати МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 1 000,00 грн Лоран бежевий бежевий × 1 Сплачено 800,00 грн з 1 800,00 грн 1 000,00 грн Лоран шоколад шоколад × 1 Сплачено 2 000,00 грн з 2 000,00 грн Сплачено ІСТОРІЯ 13.12 «Магазин на Ринку» Внесок · готівка 02:46 · Оксана · Лоран шоколад шоколад × 1 1 500,00 грн 13.12 «Магазин на Ринку» Внесок · готівка 02:46 · Власниця · Лоран бежевий бежевий × 1 800,00 грн 13.12 «Магазин на Ринку» Частинами 02:46 · Лоран бежевий бежевий × 1 1 800,00 грн 13.12 «Магазин на Ринку» Внесок · готівка 02:46 · Власниця · Лоран шоколад шоколад × 1 500,00 грн 13.12 «Магазин на Ринк`

The second paid: `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Готівка У касу 1 000,00 грн Внесок 1 000,00 грн прийнято готівкою. Борг сплачено повністю. Лоран бежевий бежевий × 1 Борг сплачено повністю. Відкрити борг Ірина Боржник`

It sent ['POST /api/v1/credits/9028e267-fbf4-4a86-ab7a-d30706d520d7/payments 201', 'POST /api/v1/credits/1610d4e8-4e35-48f0-9297-8562e044c4c4/payments 201']

- held: «Внесок» with two debts: «На який борг вносить?», both offered, nothing chosen: `Лоран бежевий бежевий × 1
з 13.12 · останній внесок 13.12
1 000,00 грн
Лоран шоколад шоколад × 1
з 13.12 · останній внесок 13.12
1 500,00 грн`

- held: the first paid in full; back on her card, «Внесок» opened the one debt left, nothing asked; it paid in full; two payments recorded, one each

**Her debts and their payments** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(c.status || ' ' || e.amount::text, ', ' ORDER BY e.amount DESC) FROM customer_credit c JOIN credit_entry e ON e.credit_id = c.id AND e.kind = 'PAYMENT' WHERE c.id IN ('9028e267-fbf4-4a86-ab7a-d30706d520d7', '1610d4e8-4e35-48f0-9297-8562e044c4c4') AND e.amount IN (1500, 1000);
SQL
```

```
SETTLED 1500.00, SETTLED 1000.00
```

The database: `SETTLED 1500.00, SETTLED 1000.00`

- held: each debt paid by its own payment, both settled (`SETTLED 1500.00, SETTLED 1000.00`)

# Part 3. «Покупці»: «Винні зараз», «Сплачені»

«Винні зараз»: `Продаж Замовлення Каса Ще ← Ще Покупці Ті, хто купує частинами Ім’я або телефон Винні зараз Сплачені Списані МАГАЗИНУ «МАГАЗИН НА РИНКУ» ВИННІ 0,00 грн 0 покупців · 0 боргів Зараз ніхто не винен. Борг з’являється, коли продають частинами. Новий продаж Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.`

«Сплачені»: `Продаж Замовлення Каса Ще ← Ще Покупці Ті, хто купує частинами Ім’я або телефон Винні зараз Сплачені Списані МАГАЗИН «МАГАЗИН НА РИНКУ» ІБ Ірина Боржник 0671234567 · 2 борги · закрито 13.12 Сплачено Покупець з’являється тут, коли купує частинами. Ім’я й телефон боргу зберігаємо рік після того, як його закрито, і 3 роки після списання.`

- held: Ірина Боржник gone from «Винні зараз», under «Сплачені»

# Part 4. Оксана closes MAIN's drawer counting 3 500

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 3 500,00 грн Порахували 3 500,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: the close: «Мало бути 3 500,00 грн» — the first count's 1 000 and both payments — «Збіглося до копійки»

The pages' console errors: {'oksana': []}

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
