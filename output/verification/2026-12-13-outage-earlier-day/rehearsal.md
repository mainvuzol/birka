# Rehearsal: a sale of the evening before typed from paper after midnight

One server at main, `1a8a2bb`; started 2026-12-13 01:31:18 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; «Звіт про продажі» of 12.12 and 13.12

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.5 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.0 s)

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
2026-12-12 23:31:35 [info     ] people.granted                 [app.modules.identity.people] membership_id=59df186d-2fba-4319-9e47-0985657ea466 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-aa235b11b087 Creating 
 Container birka-kept-check-api-run-aa235b11b087 Created 
2026-12-12 23:31:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=56354440-bfa7-4372-ab33-cab00e8eead9 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-28a9ad9556da Creating 
 Container birka-kept-check-api-run-28a9ad9556da Created 
2026-12-12 23:31:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=64fd7f66-7316-49f4-8c8d-2972200cc367 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-2038090699d9 Creating 
 Container birka-kept-check-api-run-2038090699d9 Created 
2026-12-12 23:31:37 [info     ] people.granted                 [app.modules.identity.people] membership_id=b90f5d6d-4bc8-4841-98ac-55e32d484562 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-a432c560b3b9 Creating 
 Container birka-kept-check-api-run-a432c560b3b9 Created 
2026-12-12 23:31:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=72e6e917-cc52-4146-8b98-e69234ffb0a5 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-5e6ebbe576e7 Creating 
 Container birka-kept-check-api-run-5e6ebbe576e7 Created 
2026-12-12 23:31:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=397335fd-c8bb-4770-a42f-eb8b8bcde287 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-e2a2c998a62a Creating 
 Container birka-kept-check-api-run-e2a2c998a62a Created 
2026-12-12 23:31:39 [info     ] people.granted                 [app.modules.identity.people] membership_id=94282f6a-b530-45e5-be5d-ebf3f6f186e7 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-29bf7af2f58f Creating 
 Container birka-kept-check-api-run-29bf7af2f58f Created 
2026-12-12 23:31:40 [info     ] people.granted                 [app.modules.identity.people] membership_id=fa406757-d0aa-4ab6-b962-c0372baa98fd role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
2177beae-a98c-4c25-a648-e5bb4ba8ed0d
```

MAIN's report before: {"2026-12-12": {"sales": 0, "units": 0, "sold": "0.00", "net": "0.00", "paid_in_full": "0.00"}, "2026-12-13": {"sales": 0, "units": 0, "sold": "0.00", "net": "0.00", "paid_in_full": "0.00"}}

- held: 01:31: nothing sold at MAIN, yesterday or today

# Part 2. Оксана types from paper a sale of 12.12, 20:00

**The sale: its mark, sum, the day typed and the paper's day and time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT during_outage || ' ' || total::text || ' ' || to_char(sold_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM') || ' ' || to_char(outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') FROM sale;
SQL
```

```
true 1800.00 13.12 12.12 20:00
```

It sent ['POST /api/v1/sales 201']; its receipt: `Продаж Замовлення Каса Ще Продаж записано Магазин на Ринку · Оксана Сьогодні ви продали 1 шт. Готівка Продано під час збою · за папером 12.12, 20:00 1 800,00 грн Лоран бежевий бежевий · M 1 × 1 800,00 грн Склад: Спільний склад Змінити спосіб оплати Помилилися з товаром чи ціною? Оформити повернення Новий продаж`

- held: recorded once; the receipt says «Продано під час збою · за папером 12.12, 20:00»; the database: typed 13.12, the paper's 12.12 20:00 beside it (`true 1800.00 13.12 12.12 20:00`)

# Part 3. The reports after

MAIN's report after: {"2026-12-12": {"sales": 0, "units": 0, "sold": "0.00", "net": "0.00", "paid_in_full": "0.00"}, "2026-12-13": {"sales": 1, "units": 1, "sold": "1800.00", "net": "1800.00", "paid_in_full": "1800.00"}}

- held: 12.12's report as it was; 13.12's holds the sale, 1 800

# Part 4. On Оксана's page, «Повернути», «Лоран»: the sales list

The list: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Що повертають? СЬОГОДНІ Лоран бежевий бежевий · M 01:31 · 1 шт. Продано під час збою Купили в іншому магазині мережі? Шукати там`

- held: the sale's row in her sales list says «Продано під час збою»

# Part 5. On the owner's page: «Гроші» › «Звіт про продажі» › «Продажі й повернення»

The report: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Гроші Звіт про продажі Сьогодні · 13.12 · Власниця Змінити магазин Сьогодні Вчора Тиждень Місяць Інші дні Звіт про продажі, грн грн «Магазин на Ринку» «Магазин у ТЦ» Усі разом ПРОДАЖІ Продажі 1 800,00 1 · 1 шт. 0,00 0 · 0 шт. 1 800,00 1 · 1 шт. Повернення 0,00 0 · 0 шт. 0,00 0 · 0 шт. 0,00 0 · 0 шт. З урахуванням повернень 1 800,00 0,00 1 800,00 ГРОШІ Оплачено одразу повністю 1 800,00 0,00 1 800,00 Внески за борг 0,00 0,00 0,00 Віддано при поверненнях 0,00 0,00 0,00 Разом 1 800,00 0,00 1 800,00 ЗА СПОСОБОМ ОПЛАТИ Готівка 1 800,00 0,00 1 800,00 Картка 0,00 0,00 0,00 Переказ 0,00 0,00 0,00 Моделі Продажі й повернення Як рахуємо`

Its «Продажі й повернення»: `13.12
Продаж
1 800,00 грн
01:31 · Оксана · Лоран бежевий бежевий, M × 1
оплачено повністю готівкою · «Магазин на Ринку»
Продано під час збою · за папером 12.12, 20:00 · внесено: Оксана
1 800,00 грн`

- held: today's report on the owner's page lists the sale with «Продано під час збою» and the paper's 12.12, 20:00, 1 800

The pages' console errors: {'oksana': [], 'owner': []}

**Removed** — ran (exit 0, 1.1 s)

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
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
