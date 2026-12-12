# Rehearsal: an archived store's money on phones — archived on the owner's, paid on Лариса's

One server at main, `8f92bf3`; started 2026-12-12 01:27:02 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `8f92bf3`; SECOND's borrowed goods sold and marked sold, a jacket under consignment sold and not marked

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

**Install step 3, the images, at `8f92bf3`** — held (exit 0, 1.0 s)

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

**Install step 4 and 8's directory, at `8f92bf3`** — held (exit 0, 10.3 s)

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
8f92bf3
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `8f92bf3`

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
2026-12-11 23:27:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=5fad10df-6514-4105-9333-5c35b0de7e4b role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-8a63c807fb19 Creating 
 Container birka-kept-check-api-run-8a63c807fb19 Created 
2026-12-11 23:27:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=7c3fe2a9-6777-472c-8e96-61a8e17ef73c role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-8901f1d1d607 Creating 
 Container birka-kept-check-api-run-8901f1d1d607 Created 
2026-12-11 23:27:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=f39977db-3357-4117-8c79-2e15419ddf4f role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-a71b2aa4ba6b Creating 
 Container birka-kept-check-api-run-a71b2aa4ba6b Created 
2026-12-11 23:27:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=416257a6-b2bb-41d9-9e10-1db65f8dd1d0 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-7c27c1adcd3d Creating 
 Container birka-kept-check-api-run-7c27c1adcd3d Created 
2026-12-11 23:27:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=6f312b76-945c-4042-9afb-d446d08be590 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-83fa01325906 Creating 
 Container birka-kept-check-api-run-83fa01325906 Created 
2026-12-11 23:27:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=c2ee38f5-d892-4f2a-97bc-44cffff5b2c1 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-58d44c74f369 Creating 
 Container birka-kept-check-api-run-58d44c74f369 Created 
2026-12-11 23:27:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=ca408f7a-0996-448b-a0c3-45e7cececa95 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-47048b919eaf Creating 
 Container birka-kept-check-api-run-47048b919eaf Created 
2026-12-11 23:27:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=c09cd768-4580-48a0-a191-d428dcd75008 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-8959fc9c5312 Creating 
 Container birka-kept-check-api-run-8959fc9c5312 Created 
2026-12-11 23:27:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=14e1996b-5b8f-4edd-ae1a-1aea66b4fafe role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
577789da-d314-4e86-8500-a5c9a18ad94f
```

- held: Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, and one Марсель 50 «Під реалізацію» from «Ательє на Подолі», 1 800, into SECOND's own warehouse; Тетяна sells all three; Ліна marks the two borrowed sold: an invoice of 4 000 owed; the consigned one nobody marks

# Case L. The owner archives SECOND on her phone, «Ще» › «Магазини»

The sheet, before she closes it: `Закрити «Магазин у ТЦ» в архів? Закрити можна лише порожній магазин: на його власних складах і в «Брак» нічого немає, відкритих замовлень немає. Його люди не зможуть нічого робити в ньому; відкрити його знову можна пізніше. Борги його покупців приймає будь-який магазин, що працює. Причина Її бачите ви й менеджери мережі, не продавці. Так, закрити в архів «Магазин у ТЦ» Скасувати`

Its card after: `«Магазин у ТЦ»: в архіві. 01:27 · Причина: Закрили магазин у ТЦ Магазин у ТЦ SECOND В архіві з 12.12 Причина: Закрили магазин у ТЦ ІСТОРІЯ ЗМІН 12.12 Працює → В архіві Власниця · Закрили магазин у ТЦ Відкрити знову`

SECOND, as the server has it: ARCHIVED

The door: `Де ви сьогодні? Продажі запишуться на той магазин, у якому ви зараз. Магазин на Ринку MAIN Магазин у ТЦ SECOND Закрито, в архіві з 12.12.2026`

At SECOND, archived, «Гроші»: `Закрито, в архіві з 12.12.2026. Лише перегляд: продажі, приймання, повернення й оплати в цьому магазині зупинено. Сьогодні Замовлення Гроші Ще — є що перевірити Гроші Субота, 12 грудня · Власниця Змінити магазин ДЕ ГРОШІ ЗАРАЗ наживо · 01:27 У касах «МАГАЗИН НА РИНКУ» : Каса ще не рахувалась «МАГАЗИН У ТЦ» в архіві : Каса ще не рахувалась Сьогоднішня готівка — після вечірнього підрахунку. Картка сьогодні · звірте з чеком «МАГАЗИН НА РИНКУ» : 0,00 грн «МАГАЗИН У ТЦ» в архіві : 0,00 грн Перекази сьогодні «МАГАЗИН НА РИНКУ» : 0,00 грн «МАГАЗИН У ТЦ» в архіві : 0,00 грн Вам винні клієнти «МАГАЗИН НА РИНКУ» : Ніхто не винен «МАГАЗИН У ТЦ» в архіві : Ніхто не винен Ви винні постачальникам «МАГАЗИН НА РИНКУ» : Нічого не винні «МАГАЗИН У ТЦ» в архіві : 4 000,00 грн · 1 накладна Кожне місце окремо — ніколи не складаємо в одну суму. НАДІЙШЛО Сьогодні Вчора Тиждень Місяць Надійшло, грн грн «Магазин на Ринку» «Магазин у ТЦ» в архіві Готівка 0,00 7 600,00 Картка 0,00 0,00 Переказ 0,00 0,00 Разом 0,00 7 600,00 Звіт про продажі Закриття · Магазин у ТЦ Каса · Магазин у ТЦ`

At SECOND, archived: «Розділи» `Сьогодні Замовлення Гроші Ще`; «Ще» `ЛЮДИ Покупці ніхто не винен ТОВАР Брак Залишки МЕРЕЖА Магазини Резервні копії потрібна ваша увага ЦЕЙ ТЕЛЕФОН Змінити магазин Магазин у ТЦ`

- held: case L: archived on her phone — the sheet asks only for an empty store (own warehouses, «Брак», open orders) and says customers' debts move to any trading store; the door says SECOND is in the archive since today; inside it her «Ще» offers neither «Позичене й під реалізацію» nor «Накладні»

# Case K. Лариса pays 1 500 of SECOND's invoice on her phone, through MAIN

The invoices MAIN pays for stores that do not trade: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Накладні магазинів, що не працюють Магазин на Ринку · Лариса Винні зараз Усі Постачальник Усі постачальники Сусідня крамниця 4 000,00 грн 12.12 · Ліна магазин «Магазин у ТЦ» · за продане позичене: Марсель чорний чорний, 52 × 2 Сплатити`

Its card: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Сусідня крамниця Магазин на Ринку · Лариса Записано 12.12, 01:27 · Ліна За продане позичене: Марсель чорний чорний, 52 × 2. Накладна магазину «Магазин у ТЦ» (закрито). Сплачуєте ви, борг — за «Магазин у ТЦ». Винні 4 000,00 грн Сплачено 0,00 грн з 4 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

The result: `Оплату записано 1 500,00 грн Сусідня крамниця · накладна від 12.12 Залишок 2 500,00 грн.`

The invoice, as the server has it: OPEN, owed 2500.00; payments [('1500.00', 'Магазин на Ринку', 'Лариса')]

- held: case K: on Лариса's phone MAIN lists SECOND's invoice among the stores that do not trade; its card says «Накладна магазину «Магазин у ТЦ» (закрито). Сплачуєте ви, борг — за «Магазин у ТЦ».»; she pays 1 500 on the keypad: «Залишок 2 500,00 грн.»; the server has it paid through «Магазин на Ринку» by Лариса, 2 500 owed

The pages' console errors: {'owner': [], 'larysa': []}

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
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
