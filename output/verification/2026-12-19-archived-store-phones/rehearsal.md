# Rehearsal: an archived store on phones — its open stocktake finished by the other store's manager, its invoice written off by the owner

One server at main, `de9f78c`; started 2026-12-19 02:29:51 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `de9f78c`; Ліна, SECOND's manager; the shared warehouse's Марсель; SECOND's invoice to «Сусідня крамниця», 1 000 paid; Ліна's stocktake of the shared warehouse; SECOND archived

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

**Install step 3, the images, at `de9f78c`** — held (exit 0, 1.6 s)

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

**Install step 4 and 8's directory, at `de9f78c`** — held (exit 0, 10.3 s)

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
de9f78c
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `de9f78c`

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.5 s)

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
2026-12-19 00:30:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=49513138-6b79-4559-9ab3-1554eff2a080 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-95e033a2a0a6 Creating 
 Container birka-kept-check-api-run-95e033a2a0a6 Created 
2026-12-19 00:30:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=cf0002b9-47e1-47df-a892-308750b4fe44 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-aae266f5d44a Creating 
 Container birka-kept-check-api-run-aae266f5d44a Created 
2026-12-19 00:30:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=303e44ae-a2fa-4d74-a282-317259d5abdb role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-a3f052a2bf7d Creating 
 Container birka-kept-check-api-run-a3f052a2bf7d Created 
2026-12-19 00:30:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=c0544433-623b-468a-b031-202f8c36af8a role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-ccc70890f981 Creating 
 Container birka-kept-check-api-run-ccc70890f981 Created 
2026-12-19 00:30:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=ffffda0e-0d45-43f2-9a73-4f0eeb28ebb3 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-2a0a08f3a177 Creating 
 Container birka-kept-check-api-run-2a0a08f3a177 Created 
2026-12-19 00:30:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=f17cb60c-25e1-490e-b615-0d22e187b3d2 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-2b42f4065342 Creating 
 Container birka-kept-check-api-run-2b42f4065342 Created 
2026-12-19 00:30:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=744010b1-f168-4147-80b2-9fe11a901b43 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-e29fa15fe8b4 Creating 
 Container birka-kept-check-api-run-e29fa15fe8b4 Created 
2026-12-19 00:30:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=2cda93e6-775d-4286-8e61-eefee1c27594 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-c83f0610042d Creating 
 Container birka-kept-check-api-run-c83f0610042d Created 
2026-12-19 00:30:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=06b4fb7d-ce3f-4806-8428-e5e8a106fe7b role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
622b1680-62dc-446f-9f23-4727f0a04a41
```

Answers: the shared warehouse's Марсель 201; borrowed 201; sold [201, 201]; marked sold 201; 1 000 paid at SECOND 201; the stocktake 201, its count 201; the archive 200 ARCHIVED

- held: Марсель 48 and 50, four of each, in «Спільний склад»; two Марсель 52 «Позичено» from «Сусідня крамниця» into SECOND's own warehouse, sold by Тетяна and marked sold by Ліна: an invoice of 4 000, 1 000 paid at SECOND, 3 000 owed; Ліна begins a stocktake of the shared warehouse through SECOND and counts Марсель 48, 4 as on hand; the owner archives SECOND

# D2. Лариса, MAIN's manager, on her page: «Ще» › «Інвентаризація»; Ліна's stocktake continued; Марсель 50, 3 against 4; finished

Лариса's «Інвентаризація»: `Сьогодні Продаж Замовлення Гроші Ще ← Ще Інвентаризація Магазин на Ринку · Лариса Склад «Спільний склад» Триває з 02:30 · Ліна Пораховано 1 · розбіжностей немає Продовжити Знайшли товар, якого немає в списку`

The stocktake on her page: `← Інвентаризація Інвентаризація · «Спільний склад» Завершити Почато о 02:30 · Ліна Не пораховані 1 Пораховані 1 Завантажуємо позиції… Знайшли товар, якого немає в списку`

- held: Ліна's stocktake, begun through the archived store, offered to Лариса («Продовжити») and opened

It sent ['POST /api/v1/stocktakes/2c567ed7-c80d-43ea-b591-6a29e1ffdc85/counts 201', 'POST /api/v1/stocktakes/2c567ed7-c80d-43ea-b591-6a29e1ffdc85/finish 200']

Asked before finishing: `Завершити інвентаризацію складу «Спільний склад»? НЕСТАЧА 1 шт. Після завершення рахувати в цій інвентаризації вже не можна. Бот надішле підсумок власнику мережі, якщо завершує не власник. Так, завершити Скасувати`

The result: `Сьогодні Продаж Замовлення Гроші Ще Інвентаризацію завершено Склад «Спільний склад» · Лариса Пораховано позицій: 2 Нестача 1 шт. · 1 позиція Марсель чорний чорний · 50 — −1 шт. (пораховано 3, Лариса) До інвентаризації`

**The stocktake: its store, begun by, finished by, its frozen sums** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.code || ' / ' || us.display_name || ' / ' || uf.display_name || ' / ' || st.counted_positions || ' counted, ' || st.unchecked_positions || ' unchecked, ' || st.shortage_units || ' short in ' || st.shortage_positions || ', ' || st.surplus_units || ' over' FROM stocktake st JOIN store s ON s.id = st.store_id JOIN app_user us ON us.id = st.started_by_user_id JOIN app_user uf ON uf.id = st.finished_by_user_id;
SQL
```

```
SECOND / Ліна / Лариса / 2 counted, 0 unchecked, 1 short in 1, 0 over
```

**Its counts, by whom** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(u.display_name || ' ' || c.counted_quantity, ', ' ORDER BY c.created_at) FROM stocktake_count c JOIN app_user u ON u.id = c.counted_by_user_id;
SQL
```

```
Ліна 4, Лариса 3
```

**What the owner is to be told of it** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_message;
SQL
```

```
1
```

The stocktake: `SECOND / Ліна / Лариса / 2 counted, 0 unchecked, 1 short in 1, 0 over`; its counts: `Ліна 4, Лариса 3`; messages queued: 1; on hand now: {'48': 4, '50': 3}

- held: Лариса's count recorded once and the stocktake finished on her page: begun by Ліна, finished by Лариса, two positions counted, one short by one; Марсель 50 on hand 3; the owner's message queued

# D1. SECOND's invoice through MAIN: Лариса's card; the owner reads MAIN's «Постачальникам», then writes off the 3 000 on her page

Лариса's list: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Накладні магазинів, що не працюють Магазин на Ринку · Лариса Винні зараз Усі Постачальник Усі постачальники Сусідня крамниця 3 000,00 грн 19.12 · Ліна · сплачено 1 000,00 грн з 4 000,00 грн магазин «Магазин у ТЦ» · за продане позичене: Марсель чорний чорний, 52 × 2 Сплатити`

Her card: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Сусідня крамниця Магазин на Ринку · Лариса Записано 19.12, 02:30 · Ліна За продане позичене: Марсель чорний чорний, 52 × 2. Накладна магазину «Магазин у ТЦ» (закрито). Сплачуєте ви, борг — за «Магазин у ТЦ». Винні 3 000,00 грн Сплачено 1 000,00 грн з 4 000,00 грн · остання оплата 19.12 ІСТОРІЯ Скасувати: 19.12 Оплата 1 000,00 грн Ліна 1 000,00 грн Сплатити`; «Дії з накладною» buttons: 0

- held: on Лариса's page SECOND's invoice is listed through MAIN with its plate, «Накладна магазину «Магазин у ТЦ» (закрито). Сплачуєте ви, борг — за «Магазин у ТЦ».», and offers nothing to write it off

MAIN's «Постачальникам», on the owner's page, SECOND archived: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Ще Постачальникам Повернути товар постачальнику Магазин на Ринку · Власниця Змінити магазин Постачальник Усі постачальники Цей магазин ще нічого не повертав постачальникам. Скільки постачальник за нього зарахував, записують заліком у «Накладних». Повернути товар постачальнику Позичене й під реалізацію Список постачальників`

The owner's card: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Накладні Сусідня крамниця Магазин на Ринку · Власниця Змінити магазин Записано 19.12, 02:30 · Ліна За продане позичене: Марсель чорний чорний, 52 × 2. Накладна магазину «Магазин у ТЦ» (закрито). Сплачуєте ви, борг — за «Магазин у ТЦ». Винні 3 000,00 грн Сплачено 1 000,00 грн з 4 000,00 грн · остання оплата 19.12 ІСТОРІЯ Скасувати: 19.12 Оплата 1 000,00 грн Ліна 1 000,00 грн Сплатити`

The actions offered her: `Накладна «Сусідня крамниця» від 19.12 Списати залишок`

The sheet: `Списати залишок 3 000,00 грн? Залишок 3 000,00 грн закриється без оплати. Скасувати це потім не можна. Чому списуємо Так, списати 3 000,00 грн Скасувати`

It sent ['POST /api/v1/supplier-invoices/0dbd15df-571f-48cc-803a-43bfd4216271/write-off 200']; then: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Накладні Сусідня крамниця Магазин на Ринку · Власниця Змінити магазин Записано 19.12, 02:30 · Ліна За продане позичене: Марсель чорний чорний, 52 × 2. Накладна магазину «Магазин у ТЦ» (закрито). Сплачуєте ви, борг — за «Магазин у ТЦ». Списано 3 000,00 грн. Залишок списано 4 000,00 грн Сплачено 1 000,00 грн з 4 000,00 грн · остання оплата 19.12 списано 3 000,00 грн ІСТОРІЯ 19.12 Списано 3 000,00 грн Власниця · Сусідня крамниця простила решту 3 000,00 грн 19.12 Оплата 1 000,00 грн Ліна 1 000,00 грн`

The invoice, as the server has it: WRITTEN_OFF, owed 0.00, written off 3000.00, its entry's note «Сусідня крамниця простила решту», by Власниця; what SECOND owes its suppliers: 200 0.00

- held: on the owner's page, through MAIN: SECOND's invoice offers «Списати залишок»; she writes off the 3 000 saying «Сусідня крамниця простила решту»: sent once, written off, nothing owed; SECOND owes its suppliers nothing

The pages' console errors: {'larysa': [], 'owner': []}

**Removed** — ran (exit 0, 1.3 s)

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
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
