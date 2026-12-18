# Rehearsal: two debts' payments, each taken at the other store while the selling one was blocked, of days before either store's first count, each fixed on «Інший день» at the drawer that took it

One server at main, `89f593f`; started 2026-12-18 23:19:06 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `89f593f`; Ліна, SECOND's manager; Олена Винна's debt at SECOND and Ірина Боржник's at MAIN; before any count, 300 of Олена Винна's taken at MAIN while SECOND is blocked, marked «Картка», and 400 of Ірина Боржник's at SECOND while MAIN is blocked, marked «Переказ»; then each store's first count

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

**Install step 3, the images, at `89f593f`** — held (exit 0, 1.4 s)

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

**Install step 4 and 8's directory, at `89f593f`** — held (exit 0, 10.3 s)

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
89f593f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `89f593f`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.6 s)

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
2026-12-18 21:19:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=59f1eca0-c62e-43af-95b7-0eed49e2d287 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-139f1840c043 Creating 
 Container birka-kept-check-api-run-139f1840c043 Created 
2026-12-18 21:19:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=74e42a5f-7ace-4707-8108-a40568e9b7b3 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-c9bc3e108c2d Creating 
 Container birka-kept-check-api-run-c9bc3e108c2d Created 
2026-12-18 21:19:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=7bdb48b1-a902-4bf7-9f82-c6cafaa1dabc role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-1651f40f97c2 Creating 
 Container birka-kept-check-api-run-1651f40f97c2 Created 
2026-12-18 21:19:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=a0f62d01-35a7-4389-a067-a99ac3ce585d role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-2907046fdeea Creating 
 Container birka-kept-check-api-run-2907046fdeea Created 
2026-12-18 21:19:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=1f9b9517-de58-4366-917f-4f3fcbdd2000 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-5fe60b6497a2 Creating 
 Container birka-kept-check-api-run-5fe60b6497a2 Created 
2026-12-18 21:19:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=4b11a5da-573d-4b60-84c5-0561ba1c2a9e role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-ac823be114b7 Creating 
 Container birka-kept-check-api-run-ac823be114b7 Created 
2026-12-18 21:19:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=3ef2c22a-3539-4e81-aeb3-42c8bda89fbe role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-31e37bfd9fb4 Creating 
 Container birka-kept-check-api-run-31e37bfd9fb4 Created 
2026-12-18 21:19:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=bc3df375-d52b-42dd-91be-bacb72da8309 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-5d7b756c97cf Creating 
 Container birka-kept-check-api-run-5d7b756c97cf Created 
2026-12-18 21:19:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=f7b9e91b-3254-4827-bff1-b9a048c9daf0 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
8d2d9fed-e0c8-49b0-b7ef-0ece152122b9
```

**The debts' payments: whose debt, the sum, the way, the drawer that took it, its period** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(CASE c.store_id WHEN 'ad90213f-3613-47a2-8028-b3cd73b88755' THEN 'MAIN' WHEN 'f09ac4fa-594a-48dd-84e6-80bc3aec15f8' THEN 'SECOND' END || ' debt ' || e.amount::text || ' ' || e.payment_method || ' at ' || CASE coalesce(e.taken_at_store_id, c.store_id) WHEN 'ad90213f-3613-47a2-8028-b3cd73b88755' THEN 'MAIN' WHEN 'f09ac4fa-594a-48dd-84e6-80bc3aec15f8' THEN 'SECOND' END || ' period ' || e.drawer_period, ', ' ORDER BY e.created_at) FROM credit_entry e JOIN customer_credit c ON c.id = e.credit_id WHERE e.kind = 'PAYMENT';
SQL
```

```
SECOND debt 600.00 CASH at SECOND period 1, MAIN debt 500.00 CASH at MAIN period 1, SECOND debt 300.00 CARD at MAIN period 1, MAIN debt 400.00 TRANSFER at SECOND period 1
```

**The closes: store, number, opening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(CASE store_id WHEN 'ad90213f-3613-47a2-8028-b3cd73b88755' THEN 'MAIN' WHEN 'f09ac4fa-594a-48dd-84e6-80bc3aec15f8' THEN 'SECOND' END || ' ' || number || ' ' || is_opening, ', ' ORDER BY store_id = 'f09ac4fa-594a-48dd-84e6-80bc3aec15f8' DESC) FROM cash_close;
SQL
```

```
SECOND 1 true, MAIN 1 true
```

**The first counts' ids** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE store_id WHEN 'ad90213f-3613-47a2-8028-b3cd73b88755' THEN 'MAIN' WHEN 'f09ac4fa-594a-48dd-84e6-80bc3aec15f8' THEN 'SECOND' END || ' ' || id FROM cash_close WHERE is_opening;
SQL
```

```
SECOND 27990dd7-28ce-414f-9f9b-1dc72f5cd1e3
MAIN 0ed07e7d-2c77-4dca-9ac3-2bb2f13e33ed
```

The stores' states as answered: [(200, 'BLOCKED'), (200, 'ACTIVE'), (200, 'BLOCKED'), (200, 'ACTIVE')]

SECOND's first count: `Продаж Замовлення Каса Ще Перший підрахунок записано Магазин у ТЦ · Зоряна · закриття 18.12 Порахували 500,00 грн З цієї суми почнемо наступного разу. Картка звірте з чеком терміналу 0,00 грн Переказ 400,00 грн Готово`

MAIN's: `Продаж Замовлення Каса Ще Перший підрахунок записано Магазин на Ринку · Оксана · закриття 18.12 Порахували 1 000,00 грн З цієї суми почнемо наступного разу. Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн Готово`

The payments: `SECOND debt 600.00 CASH at SECOND period 1, MAIN debt 500.00 CASH at MAIN period 1, SECOND debt 300.00 CARD at MAIN period 1, MAIN debt 400.00 TRANSFER at SECOND period 1`; the closes: `SECOND 1 true, MAIN 1 true`; owed: Олена Винна 1700.00, Ірина Боржник 1100.00

- held: before any count: SECOND's debt paid 300 at MAIN while SECOND was blocked, by «Картка»; MAIN's paid 400 at SECOND while MAIN was blocked, by «Переказ»; each in the taking drawer's first period; both stores trade again; each store's first count is its close № 1 (`SECOND debt 600.00 CASH at SECOND period 1, MAIN debt 500.00 CASH at MAIN period 1, SECOND debt 300.00 CARD at MAIN period 1, MAIN debt 400.00 TRANSFER at SECOND period 1`)

# Part 2. Staged: the 300 three calendar days back, the 400 two, both first counts one business day back

**Staged: the 300 three days back, the 400 two; their drawers' days** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SET session_replication_role = replica;
UPDATE credit_entry SET created_at = created_at - interval '3 days' WHERE kind = 'PAYMENT' AND credit_id = '38a5d51c-8220-4943-92f5-bb1bcf285150' AND amount = 300;
UPDATE credit_entry SET created_at = created_at - interval '2 days' WHERE kind = 'PAYMENT' AND credit_id = '564bd5b6-0b93-40c4-938c-8b4a065a4f6a' AND amount = 400;
SELECT d FROM (SELECT amount, to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || ((created_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date AS d FROM credit_entry WHERE kind = 'PAYMENT' AND ((credit_id = '38a5d51c-8220-4943-92f5-bb1bcf285150' AND amount = 300) OR (credit_id = '564bd5b6-0b93-40c4-938c-8b4a065a4f6a' AND amount = 400))) x ORDER BY amount;
SQL
```

```
SET
UPDATE 1
UPDATE 1
2026-12-15 23:19 2026-12-15
2026-12-16 23:19 2026-12-16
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
1 2026-12-17 true 500.00
1 2026-12-17 true 1000.00
```

**The first counts' business days now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT CASE store_id WHEN 'ad90213f-3613-47a2-8028-b3cd73b88755' THEN 'MAIN' WHEN 'f09ac4fa-594a-48dd-84e6-80bc3aec15f8' THEN 'SECOND' END || ' ' || business_day FROM cash_close WHERE is_opening;
SQL
```

```
SECOND 2026-12-17
MAIN 2026-12-17
```

The 300 at MAIN now: `2026-12-15 23:19`, the drawer's day 2026-12-15; the 400 at SECOND: `2026-12-16 23:19`, the drawer's day 2026-12-16; the closes: `SET
UPDATE 2
1 2026-12-17 true 500.00
1 2026-12-17 true 1000.00`

- held: the 300 taken at MAIN on 2026-12-15, the 400 at SECOND on 2026-12-16: each before either store's first count (MAIN 2026-12-17, SECOND 2026-12-17)

# Part 3. Лариса, MAIN's manager: «Інший день», 2026-12-15, the 300, «Готівка». The owner, at SECOND: «Інший день», 2026-12-16, the 400, «Готівка». The debts and the first counts read after

Лариса at Магазин на Ринку, 2026-12-15. The day's operations: `Внесок · 23:19 · Оксана
300,00 грн
Марсель чорний чорний × 1 · перший підрахунок 17.12
Картка`

The card: `← Каса Змінити спосіб оплати Магазин на Ринку · Лариса Внесок · 23:19 · Марсель чорний чорний × 1 · Оксана 300,00 грн Зараз: Картка Це було до першого підрахунку 17.12 — суму в касі не змінить Готівка Картка зараз Переказ Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще ← Гроші Каса Магазин на Ринку · Лариса Каса відкрита · останнє закриття 17.12, 23:19 · Оксана Спосіб оплати змінено: Картка → Готівка. Це було до першого підрахунку 17.12 — суму в касі не змінює. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спосіб оплати Будь-яка операція, буд`

Власниця at Магазин у ТЦ, 2026-12-16. The day's operations: `Внесок · 23:19 · Зоряна
400,00 грн
Лоран шоколад шоколад × 1 · перший підрахунок 17.12
Переказ`

The card: `← Каса Змінити спосіб оплати Магазин у ТЦ · Власниця Внесок · 23:19 · Лоран шоколад шоколад × 1 · Зоряна 400,00 грн Зараз: Переказ Це було до першого підрахунку 17.12 — суму в касі не змінить Готівка Картка Переказ зараз Інша операція Пояснення (необов’язково) Без імен і телефонів покупців. Змінити на «Готівка»`

It sent ['POST /api/v1/cash/corrections 201']; then: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Каса Магазин у ТЦ · Власниця Змінити магазин Каса відкрита · останнє закриття 17.12, 23:19 · Зоряна Спосіб оплати змінено: Переказ → Готівка. Це було до першого підрахунку 17.12 — суму в касі не змінює. Закрити касу Скільки мало бути — покажемо після підрахунку Видати з каси Власнику, на витрати, кур’єру Внести в касу Розмін Змінити спо`

**The corrections: from and to, direction, the drawer, the close each explains, by whom** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || c.direction || ' at ' || CASE c.store_id WHEN 'ad90213f-3613-47a2-8028-b3cd73b88755' THEN 'MAIN' WHEN 'f09ac4fa-594a-48dd-84e6-80bc3aec15f8' THEN 'SECOND' END || ' explains ' || coalesce(CASE k.store_id WHEN 'ad90213f-3613-47a2-8028-b3cd73b88755' THEN 'MAIN' WHEN 'f09ac4fa-594a-48dd-84e6-80bc3aec15f8' THEN 'SECOND' END || ' ' || k.number || ' ' || k.is_opening, 'nothing') || ' ' || u.display_name, ', ' ORDER BY c.created_at) FROM payment_correction c JOIN app_user u ON u.id = c.actor_user_id LEFT JOIN cash_close k ON k.id = c.explains_close_id;
SQL
```

```
CARD CASH 300.00 IN at MAIN explains MAIN 1 true Лариса, TRANSFER CASH 400.00 IN at SECOND explains SECOND 1 true Власниця
```

The corrections: `CARD CASH 300.00 IN at MAIN explains MAIN 1 true Лариса, TRANSFER CASH 400.00 IN at SECOND explains SECOND 1 true Власниця`

- held: Лариса's «Внесок» of 300,00 грн: listed in the taking store's first count's period («перший підрахунок 17.12»), changeable; the card and the answer say it was before the first count and moves no sum in the drawer, nothing of a difference; recorded once

- held: Власниця's «Внесок» of 400,00 грн: listed in the taking store's first count's period («перший підрахунок 17.12»), changeable; the card and the answer say it was before the first count and moves no sum in the drawer, nothing of a difference; recorded once

- held: the 300's fix by Лариса at MAIN's drawer, which took it, naming MAIN's first count; the 400's by the owner at SECOND's, which took it, naming SECOND's first count (`CARD CASH 300.00 IN at MAIN explains MAIN 1 true Лариса, TRANSFER CASH 400.00 IN at SECOND explains SECOND 1 true Власниця`)

The debts after, through the API: {"Олена Винна": {"owed": "1700.00", "store": "Магазин у ТЦ", "taken_at": "Магазин на Ринку", "payment_method": "CASH", "corrected": true}, "Ірина Боржник": {"owed": "1100.00", "store": "Магазин на Ринку", "taken_at": "Магазин у ТЦ", "payment_method": "CASH", "corrected": true}}

- held: each debt still its selling store's and owed as before (Олена Винна 1 700, Ірина Боржник 1 100); its history shows the payment taken at the other store, «Готівка», as corrected

The first counts through the API: {"MAIN": {"opening": true, "business_day": "2026-12-17", "counted": "1000.00", "expected": null, "difference": null, "explained": "300.00", "unexplained": null, "explanations": [{"kind": "CORRECTION", "by": "Лариса", "cash": "300.00"}]}, "SECOND": {"opening": true, "business_day": "2026-12-17", "counted": "500.00", "expected": null, "difference": null, "explained": "400.00", "unexplained": null, "explanations": [{"kind": "CORRECTION", "by": "Власниця", "cash": "400.00"}]}}

«Закриття · Магазин на Ринку»: `17.12 · Оксана
Перший підрахунок
23:19 · порахували 1 000,00`

MAIN's first count opened: `Сьогодні Продаж Замовлення Гроші Ще ← Закриття Перший підрахунок 17.12 Магазин на Ринку · 23:19 · Оксана Порахували 1 000,00 грн Картка звірте з чеком терміналу 300,00 грн Переказ 0,00 грн 23:19 Виправлення способу оплати Картка → Готівка Лариса +300,00 грн`

Its lists, as a reader hears them: ['- list "Картка й переказ":', '- list "Що змінили після підрахунку":']

- held: both first counts: no expected sum, no difference, nothing unexplained; MAIN's opened by Лариса lists the 300's fix as changed after the count, nothing of a difference

# Part 4. Оксана closes MAIN counting 1 000, Зоряна SECOND counting 500; the reports, through the API

MAIN's close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 18.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

SECOND's close: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Зоряна · закриття 18.12 Мало бути 500,00 грн Порахували 500,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: today's closes: MAIN «Мало бути 1 000,00 грн», SECOND «Мало бути 500,00 грн», each its first count's, both «Збіглося до копійки»: the fixes moved no expected cash

The reports, by way:

- MAIN today: {'CASH': {'came_in': '500.00', 'went_out': '0.00', 'corrected': '300.00'}, 'CARD': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '-300.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}
- SECOND today: {'CASH': {'came_in': '600.00', 'went_out': '0.00', 'corrected': '400.00'}, 'CARD': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '-400.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}
- MAIN 2026-12-15: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '300.00', 'went_out': '0.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}
- SECOND 2026-12-15: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}
- SECOND 2026-12-16: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '400.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}
- MAIN 2026-12-16: {'CASH': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'CARD': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'TRANSFER': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}, 'NOT_STATED': {'came_in': '0.00', 'went_out': '0.00', 'corrected': '0.00'}}

- held: today's report: MAIN cash +300, card −300; SECOND cash +400, transfer −400; the 300's day keeps it by card at MAIN, the store that took it, the 400's by transfer at SECOND; nothing at the stores whose debts they were

The pages' console errors: {'oksana': [], 'zoriana': [], 'larysa': [], 'owner': []}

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
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
