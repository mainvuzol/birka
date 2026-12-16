# Rehearsal: a payment taken in cash at another store but marked «Переказ», found at its close; a manager of both stores sets out to fix it

One server at main, `2e1a876`; started 2026-12-16 01:04:10 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `2e1a876`; Ліна, a manager of both stores; Олена's debt at SECOND; each store's first count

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

**Install step 3, the images, at `2e1a876`** — held (exit 0, 1.4 s)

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

**Install step 4 and 8's directory, at `2e1a876`** — held (exit 0, 10.6 s)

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
2e1a876
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `2e1a876`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 10.1 s)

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
2026-12-15 23:04:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=fad14ccf-4efa-4031-a289-86451028a4b6 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-e8c26d5bd005 Creating 
 Container birka-kept-check-api-run-e8c26d5bd005 Created 
2026-12-15 23:04:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=cee1efb9-6f84-4f33-b2d1-470efe7a571b role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-c30dc1a16631 Creating 
 Container birka-kept-check-api-run-c30dc1a16631 Created 
2026-12-15 23:04:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=394ff71d-535a-4539-9ea4-54fbdfe447b9 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-a65f20060d49 Creating 
 Container birka-kept-check-api-run-a65f20060d49 Created 
2026-12-15 23:04:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=691331e3-429d-41ae-a959-9959395243de role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-a4e5a9f6ad05 Creating 
 Container birka-kept-check-api-run-a4e5a9f6ad05 Created 
2026-12-15 23:04:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=f864a65c-8b71-4df8-9b6e-9d469f72e48b role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-8c9f6ebd56bc Creating 
 Container birka-kept-check-api-run-8c9f6ebd56bc Created 
2026-12-15 23:04:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=956bf6d6-30cb-41e1-98f5-6ab4aec6c26e role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-5f8af8ceec5e Creating 
 Container birka-kept-check-api-run-5f8af8ceec5e Created 
2026-12-15 23:04:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=7c54ff5a-522b-4cf7-9d79-6e6822e97ca0 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-5f268beec4f5 Creating 
 Container birka-kept-check-api-run-5f268beec4f5 Created 
2026-12-15 23:04:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=aeb4827f-1236-464e-b614-f024e9483abb role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
46576e8b-6121-4a18-827a-ccfee104aaaa
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 1.1 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-161800b7b859 Creating 
 Container birka-kept-check-api-run-161800b7b859 Created 
2026-12-15 23:04:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=f62cb03e-f795-4423-87a4-f5f7dc2f9b41 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**And again: Ліна, a manager of MAIN too** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store MAIN --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-f030b4652b3b Creating 
 Container birka-kept-check-api-run-f030b4652b3b Created 
2026-12-15 23:04:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=7162ba47-e136-4af0-a17f-fa1b589360bb role=MANAGER
granted: 700000405 is MANAGER in MAIN
```

**Staged: both first counts moved one business day back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';
SELECT number || ' ' || business_day || ' ' || is_opening || ' ' || counted FROM cash_close ORDER BY number;
SQL
```

```
SET
UPDATE 2
1 2026-12-14 true 500.00
1 2026-12-14 true 1000.00
```

The closes now: `SET
UPDATE 2
1 2026-12-14 true 500.00
1 2026-12-14 true 1000.00`

- held: Олена Винна owes SECOND 2000.00; 01:04 the first counts: SECOND 500, MAIN 1 000, a business day back

# Part 2. SECOND blocked; Олена Винна pays 300 in cash at MAIN's till; Оксана taps «Переказ»

The block's answer: 200 {"id":"435846c7-87ba-4b3b-961b-e524c32ef6a1","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-15T23:04:42.659596Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-15T23:04:42.656815Z"}]}

It sent ['POST /api/v1/credits/70fd3f65-ffc6-4be8-abf5-938eac37db52/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Переказ Перевірте, що переказ надійшов 300,00 грн Внесок 300,00 грн прийнято переказом. Залишок боргу 1 700,00 грн. Марсель чорний чорний × 1 Залишок боргу 1 700,00 грн Відкрити борг До боргів`

- held: SECOND blocked; at MAIN's till Оксана takes 300 for Олена Винна's debt of SECOND, marked «Переказ»: recorded once; Олена Винна owes 1700.00

**The 300's own id, as the drawer's list would carry it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text FROM credit_entry WHERE credit_id = '70fd3f65-ffc6-4be8-abf5-938eac37db52' AND kind = 'PAYMENT' AND amount = 300;
SQL
```

```
f62eac58-18bf-49fa-8fd7-9771575b31e7
```

# Part 3. Оксана closes MAIN's drawer, counting 1 300, and writes why

**MAIN's close, its id** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' FROM cash_close WHERE store_id = 'b64ad585-7d41-4ef8-8e16-b7b1da601ddf' AND NOT is_opening;
SQL
```

```
b6c7944f-ed1d-4190-a3b5-d83db3747cef 1300.00 of 1000.00 (300.00)
```

MAIN's close: `Продаж Замовлення Каса Ще ← Каса Касу закрито Магазин на Ринку · Оксана · закриття 15.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 300,00 грн Чому не збігається? (обов’язково) Продаж під час збою Повернення чи внесок під час збою Продажі з паперу перших днів Без імен і телефонів покупців. Поки причину не записано, інші розділи недоступні. Записати причину`

After the reason: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 15.12 Мало бути 1 000,00 грн Порахували 1 300,00 грн Надлишок 300,00 грн Картка звірте з чеком терміналу 0,00 грн Переказ 300,00 грн Причина: «Внесок прийняли готівкою, а позначили переказ» · Оксана Причину записано. Власник отримає повідомлення. Готово`

- held: MAIN's close: «Надлишок 300,00 грн», «Переказ 300,00 грн» beside the drawer; the reason written (`1300.00 of 1000.00 (300.00)`)

# Part 4. SECOND still blocked: Ліна, a manager of both stores, opens her app; into MAIN; «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», transfer to cash

Her app, before a store is chosen: `Де ви сьогодні? Продажі запишуться на той магазин, у якому ви зараз. Магазин на Ринку MAIN Магазин у ТЦ SECOND Заблоковано власником з 16.12.2026`

In MAIN, «Гроші» offers her: ['Звіт про продажі', 'Закриття · Магазин на Ринку', 'Каса · Магазин на Ринку']

- held: her door names SECOND blocked and MAIN open; in MAIN, «Гроші» offers «Каса · Магазин на Ринку»

**The correction: what it corrects, from and to, at whose drawer, the close it explains, by whom** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE WHEN c.credit_entry_id IS NOT NULL THEN 'PAYMENT' ELSE 'OTHER' END || ' ' || coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || s.code || ' ' || coalesce(c.explains_close_id::text, 'explains nothing') || ' ' || u.display_name FROM payment_correction c JOIN store s ON s.id = c.store_id JOIN app_user u ON u.id = c.actor_user_id;
SQL
```

```
PAYMENT TRANSFER CASH 300.00 MAIN b6c7944f-ed1d-4190-a3b5-d83db3747cef Ліна
```

The day's operations: `Внесок · 01:04 · Оксана
300,00 грн
Марсель чорний чорний × 1 · закриття 15.12
Переказ`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Ліна Внесок · 01:04 · Марсель чорний чорний × 1 · Оксана 300,00 грн Зараз: Переказ Пояснить різницю закриття 15.12 Готівка Картка Переказ зараз Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Ліна Змінити магазин Сьогодні закрито о 01:04 · Оксана Спосіб оплати змінено: Переказ → Готівка. Пояснює різницю закриття 15.12. Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, будь-який день Закриття Усі закриття й різниці`

- held: SECOND still blocked, Ліна's fix at MAIN: the 300 listed; the card says «Зараз: Переказ», «Пояснить різницю закриття …»; recorded once, at MAIN's drawer, explaining MAIN's close, by her (`PAYMENT TRANSFER CASH 300.00 MAIN b6c7944f-ed1d-4190-a3b5-d83db3747cef Ліна`)

# Part 5. MAIN's close through the API; the 300's way, the debt, SECOND's state

**The 300's way of paying now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce((SELECT to_method FROM payment_correction WHERE credit_entry_id = 'f62eac58-18bf-49fa-8fd7-9771575b31e7' ORDER BY seq DESC LIMIT 1), (SELECT payment_method FROM credit_entry WHERE id = 'f62eac58-18bf-49fa-8fd7-9771575b31e7'))::text;
SQL
```

```
CASH
```

**SECOND's state** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT state FROM store WHERE id = '435846c7-87ba-4b3b-961b-e524c32ef6a1';
SQL
```

```
BLOCKED
```

MAIN's close: {"difference": "300.00", "explained": "300.00", "unexplained": "0.00", "transfer": {"came_in": "300.00", "went_out": "0.00", "corrected": "0.00", "net": "300.00"}, "explanations": [{"kind": "CORRECTION", "by": "Ліна"}]}

The 300's way: `CASH`; Олена Винна owes 1700.00; SECOND is `BLOCKED`

- held: MAIN's close: its 300 explained by Ліна's correction, nothing unexplained; the payment now cash; Олена Винна still owes 1 700; SECOND still blocked

The owner lets SECOND trade again: 200 {"id":"435846c7-87ba-4b3b-961b-e524c32ef6a1","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-15T23:05:00.098189Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-15T23:05:00.096206Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

The pages' console errors: {'zoriana': [], 'oksana': [], 'lina': []}

**Removed** — ran (exit 0, 1.3 s)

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
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
