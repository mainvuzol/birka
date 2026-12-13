# Rehearsal: a paper sale naming who sold, and a payment from paper by transfer naming who took it

One server at main, `1a8a2bb`; started 2026-12-13 01:47:32 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Ірина Боржник's debt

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
2026-12-12 23:47:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=f71a8635-29cd-4b2f-a844-37a636b81233 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-960832780922 Creating 
 Container birka-kept-check-api-run-960832780922 Created 
2026-12-12 23:47:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=3f76052e-855f-4af9-91ed-c940fc55f9c6 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-39bd344bc67e Creating 
 Container birka-kept-check-api-run-39bd344bc67e Created 
2026-12-12 23:47:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=51903a5b-331c-4b0a-97e9-605fe63dc31b role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-5af9c27840b0 Creating 
 Container birka-kept-check-api-run-5af9c27840b0 Created 
2026-12-12 23:47:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=dc4c2297-5612-4a94-ba36-4bb4f7e51a7f role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-8bffc86e869e Creating 
 Container birka-kept-check-api-run-8bffc86e869e Created 
2026-12-12 23:47:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=a669e347-b001-4516-ab5b-aac6cb6cb19f role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-e2b3e81f44bc Creating 
 Container birka-kept-check-api-run-e2b3e81f44bc Created 
2026-12-12 23:47:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=b8a38346-ba91-419a-8be0-9cc2fb86b943 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-9c2521300471 Creating 
 Container birka-kept-check-api-run-9c2521300471 Created 
2026-12-12 23:47:53 [info     ] people.granted                 [app.modules.identity.people] membership_id=e52456f2-040f-4a19-b93d-f47c02dbc06e role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-60dbc0da7812 Creating 
 Container birka-kept-check-api-run-60dbc0da7812 Created 
2026-12-12 23:47:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=e11b571f-3b73-4e2e-a4e4-1eba8ed53d94 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
ede032d4-8ae7-4594-8b47-3428f0854343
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

- held: Ірина Боржник owes 1500.00; Дарина is one of MAIN's people

# Part 2. Оксана types from paper a sale of 01:32, the paper naming Дарина as who sold

**The sale: its mark, who sold by the paper, who typed it, the paper's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT s.during_outage || ' ' || sold.display_name || ' ' || typed.display_name || ' ' || to_char(s.outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM sale s
JOIN app_user sold ON sold.id = s.outage_sold_by JOIN app_user typed ON typed.id = s.seller_user_id;
SQL
```

```
true Дарина Оксана 01:32
```

It sent ['POST /api/v1/sales 201']; its receipt: `Продаж Замовлення Каса Ще Продаж записано Магазин на Ринку · Оксана Готівка Продано під час збою · продавець: Дарина · за папером 13.12, 01:32 1 800,00 грн Лоран бежевий бежевий · M 1 × 1 800,00 грн Склад: Спільний склад Змінити спосіб оплати Помилилися з товаром чи ціною? Оформити повернення Новий продаж`

- held: recorded once; the receipt says «Продано під час збою · продавець: Дарина · за папером 13.12, 01:32»; the database: sold by Дарина on the paper, typed by Оксана (`true Дарина Оксана 01:32`)

# Part 3. Оксана types from paper Ірина Боржник's payment of 01:32, 300, by transfer, the paper naming Дарина as who took it

**The payment: its mark, sum, way, who took it by the paper, the paper's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT e.during_outage || ' ' || e.amount::text || ' ' || e.payment_method || ' ' || took.display_name || ' ' || to_char(e.outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM credit_entry e
JOIN app_user took ON took.id = e.outage_taken_by WHERE e.kind = 'PAYMENT' AND e.during_outage;
SQL
```

```
true 300.00 TRANSFER Дарина 01:32
```

Under the panel's buttons, before the press: `.12 Історія · 1 Внесок з паперу Вношу внесок з паперу Сервер не відповідав Хто прийняв: Дарина Час з паперу Це було вчора Сума, грн Увесь залишок 1 500,00 грн 1 2 3 4 5 6 7 8 9 , 0 Сума, грн: 300 З паперу · Готівка З паперу · Картка З паперу · Переказ Хто прийняв: Дарина · за папером сьогодні, 01:32`

It sent ['POST /api/v1/credits/d64028ee-3aa6-44b6-b11d-62af1c2fb702/payments 201']; the payment says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Внесок під час збою · хто прийняв: Дарина · за папером 13.12, 01:32 Уже взяли під час збою 300,00 грн Внесок 300,00 грн з паперу записано: переказом — отримано під час збою, звірте з папером. Залишок боргу 1 200,00 грн. Лоран шоколад шоколад × 1 Усього винні магазину «Магазин на Ринку» 1 200,00 грн Відкрити борг До боргів`

- held: before the press, under the buttons: «Хто прийняв: Дарина · за папером сьогодні, 01:32»

- held: recorded once; the page names Дарина, says «отримано під час збою, звірте з папером», nothing of checking the transfer came; the database: by transfer, taken by Дарина on the paper (`true 300.00 TRANSFER Дарина 01:32`); Ірина Боржник owes 1200.00

# Part 4. On the owner's page: «Гроші» › «Звіт про продажі» › «Продажі й повернення»

Its «Продажі й повернення»: `13.12
Продаж
1 800,00 грн
01:47 · Оксана · Лоран бежевий бежевий, M × 1
оплачено повністю готівкою · «Магазин на Ринку»
Продано під час збою · продавець: Дарина · за папером 13.12, 01:32 · внесено: Оксана
1 800,00 грн
13.12
Продаж
2 000,00 грн
01:47 · Власниця · Лоран шоколад шоколад, L × 1
частинами, внесено 500,00 грн готівкою · «Магазин на Ринку»
2 000,00 грн`

- held: the owner's list: «Продано під час збою · продавець: Дарина · за папером 13.12, 01:32 · внесено: Оксана»

The pages' console errors: {'oksana': [], 'owner': []}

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
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-web-1 Stopped 
 Container birka-kept-check-web-1 Removing 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-web-1 Removed 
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
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
