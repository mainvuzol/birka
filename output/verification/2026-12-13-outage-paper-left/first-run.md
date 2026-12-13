> **First run, kept as it was.** 5 of 6 checks held. The one that did not is the app's, a finding: after the server refused Дарина, who had left MAIN since the phone read its list («Цієї людини немає серед продавців магазину…»), the sheet opened again still offered her. The till reads who may be named once, when the paper switch turns on (`frontend/src/sales/Sale.tsx`, the `sale-sellers` query), and reads it no more after that refusal. The second run keeps this check and adds a part: the app opened again from the bot, does the list come fresh? See [rehearsal.md](rehearsal.md).

# Rehearsal: a paper return naming who took it; a paper sale naming a person who has left the store

One server at main, `1a8a2bb`; started 2026-12-13 02:00:57 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; the owner sells «Лоран бежевий» M at MAIN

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.4 s)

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
2026-12-13 00:01:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=10a2d73f-540d-43c6-962e-62371ecb6e57 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b924845c665f Creating 
 Container birka-kept-check-api-run-b924845c665f Created 
2026-12-13 00:01:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=62a6f36a-ecea-4ec7-922d-5303560af352 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-44cdb8ad1c38 Creating 
 Container birka-kept-check-api-run-44cdb8ad1c38 Created 
2026-12-13 00:01:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=601753d2-f91a-49f3-987d-ead83d40a478 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-c809339e452b Creating 
 Container birka-kept-check-api-run-c809339e452b Created 
2026-12-13 00:01:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=6fe320b3-2862-4d54-9e5a-891b781b8f69 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-0325cde3c96f Creating 
 Container birka-kept-check-api-run-0325cde3c96f Created 
2026-12-13 00:01:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=46112822-3cd7-4eae-9689-ed54924aca20 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-fbb26276c65b Creating 
 Container birka-kept-check-api-run-fbb26276c65b Created 
2026-12-13 00:01:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=e73ed8e4-608a-4efd-a3bc-3688676e3dbc role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-4632df86cfd7 Creating 
 Container birka-kept-check-api-run-4632df86cfd7 Created 
2026-12-13 00:01:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=3bb9c147-c1a9-46a2-8eed-c7683963b423 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-fa2bce3b6d0c Creating 
 Container birka-kept-check-api-run-fa2bce3b6d0c Created 
2026-12-13 00:01:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=88a2f22d-883a-413d-83b3-2d62a6be88a9 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
ce0f247a-3c3b-4692-8323-b3107c50b59c
```

**Оксана and Дарина, by name** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(display_name || ' ' || telegram_user_id::text, ', ') FROM app_user WHERE telegram_user_id IN (700000402, 700000406);
SQL
```

```
Оксана 700000402, Дарина 700000406
```

- held: the sale recorded; Дарина is one of MAIN's people (`Оксана 700000402, Дарина 700000406`)

# Part 2. Оксана types from paper its return of 01:46, the paper naming Дарина as who took it

**The return: its mark, sum, who took it by the paper, who typed it, the paper's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT r.during_outage || ' ' || r.total_amount::text || ' ' || took.display_name || ' ' || typed.display_name || ' ' || to_char(r.outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM refund r
JOIN app_user took ON took.id = r.outage_taken_by JOIN app_user typed ON typed.id = r.actor_user_id;
SQL
```

```
true 1800.00 Дарина Оксана 01:46
```

It sent ['POST /api/v1/sales/ca709258-8fb8-413a-a9b9-168e2a2e1a1e/refunds 201']; the return says `Продаж Замовлення Каса Ще Повернення записано Магазин на Ринку · Оксана Повернено під час збою · хто прийняв: Дарина · за папером 13.12, 01:46 Уже повернули під час збою 1 800,00 грн 1 800,00 грн готівкою повернули під час збою — вдруге не повертайте. Лоран бежевий бежевий · M × 1 Цілі: 1 шт. — на склад, з якого продали. Помилилися з поверненням? Продайте ці речі знову на касі. Ще повернення Новий продаж`

- held: recorded once; the return names «хто прийняв: Дарина»; the database: taken by Дарина on the paper, typed by Оксана (`true 1800.00 Дарина Оксана 01:46`)

# Part 3. Оксана starts a paper sale of 01:46 naming Дарина; the owner takes Дарина out of MAIN; Оксана sends it

**Дарина leaves MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 --store MAIN
```

```
Container birka-kept-check-api-run-eef81d442eee Creating 
 Container birka-kept-check-api-run-eef81d442eee Created 
2026-12-13 00:01:26 [info     ] people.removed                 [app.modules.identity.people] membership_id=70bcdfe4-f6ba-4e9e-9f56-3eea411a4006 sign_ins_ended=True
removed: 700000406 from MAIN
```

**The sales now** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
1
```

It sent ['POST /api/v1/sales 422']; the page says `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Оксана Продати Повернути Внесок Режим: продаж з паперу Продаж позначать «продано під час збою». Він увійде в сьогоднішні продажі й у касу до наступного закриття. Знайти модель Вношу продаж з паперу Сервер не відповідав Продавець: Дарина Час з паперу Це було вчора Лоран бежевий бежевий S 6 M 8 L 6 ×1 XL 12 Лоран шоколад шоколад M 12 L 20 Марсель чорний чорний 48 4 50 4 52 4 Оплату взяли під час збою: натисніть, як оплатили. На терміналі нічого не проводьте. КОШИК · 1 Лоран бежевий бежевий · L Разом 1 900,00 грн Цієї людини немає серед продавців магазину. Оберіть іншу або залиште «не вказано». Кошик збережено — нічого не продано. З паперу · Готівка З паперу · Картка З паперу · Переказ Продавець: Дарина · склад: Спільний склад`

- held: refused (422): «Цієї людини немає серед продавців магазину. Оберіть іншу або залиште «не вказано».»; nothing recorded (sales: 1)

# Part 4. Оксана opens the sheet again, then «Не вказано» and sends again

**The paper sale: its mark, who sold by the paper, who typed it, the paper's time, its sum** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.during_outage || ' ' || coalesce(sold.display_name, 'nobody') || ' ' || typed.display_name || ' ' || to_char(s.outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') || ' ' || s.total::text FROM sale s
LEFT JOIN app_user sold ON sold.id = s.outage_sold_by JOIN app_user typed ON typed.id = s.seller_user_id WHERE s.during_outage;
SQL
```

```
true nobody Оксана 01:46 1900.00
```

The sheet: `З паперу
Що вносите з паперу?
Перші дні, до затвердження залишків
Сервер не відповідав
Хто продав
Не вказано
Богдана
Віра
Власниця
Дарина
Лариса
Марко
Ніна
Оксана
Олена
Готово`

It sent ['POST /api/v1/sales 201']; its receipt: `Продаж Замовлення Каса Ще Продаж записано Магазин на Ринку · Оксана Сьогодні ви продали 1 шт. Готівка Продано під час збою · за папером 13.12, 01:46 1 900,00 грн Лоран бежевий бежевий · L 1 × 1 900,00 грн Склад: Спільний склад Змінити спосіб оплати Помилилися з товаром чи ціною? Оформити повернення Новий продаж`

- DID NOT HOLD: the sheet read again no longer offers Дарина: `З паперу
Що вносите з паперу?
Перші дні, до затвердження залишків
Сервер не відповідав
Хто продав
Не вказано
Богдана
Віра
Власниця
Дарина
Лариса
Марко
Ніна
Оксана
Олена
Готово`

> **Finding:** the sheet read again no longer offers Дарина: `З паперу
Що вносите з паперу?
Перші дні, до затвердження залишків
Сервер не відповідав
Хто продав
Не вказано
Богдана
Віра
Власниця
Дарина
Лариса
Марко
Ніна
Оксана
Олена
Готово`


- held: sent again with nobody named: recorded once, marked, typed by Оксана, the paper's time kept (`true nobody Оксана 01:46 1900.00`)

The pages' console errors: {'oksana': ['Failed to load resource: the server responded with a status of 422 ()'], 'owner': []}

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
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the sheet read again no longer offers Дарина: `З паперу
Що вносите з паперу?
Перші дні, до затвердження залишків
Сервер не відповідав
Хто продав
Не вказано
Богдана
Віра
Власниця
Дарина
Лариса
Марко
Ніна
Оксана
Олена
Готово`
