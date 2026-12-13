# Rehearsal: a return and a payment from paper, each naming a person who has left the store

One server at main, `1a8a2bb`; started 2026-12-13 02:12:28 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; a sale to return; Ірина Боржник's debt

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 2.6 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.3 s)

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
2026-12-13 00:12:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=753e4611-d9c8-4cd6-8760-8e960a172077 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-f3b62659b12c Creating 
 Container birka-kept-check-api-run-f3b62659b12c Created 
2026-12-13 00:12:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=af48df98-37ef-4ac2-a867-468c82803ffb role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-14ab05730c9e Creating 
 Container birka-kept-check-api-run-14ab05730c9e Created 
2026-12-13 00:12:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=df6a5fb4-00d6-40b5-94e7-bedd1fbdfa87 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-8d7e9cd17723 Creating 
 Container birka-kept-check-api-run-8d7e9cd17723 Created 
2026-12-13 00:12:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=627c6ec1-53b7-4d45-9749-237a57244e06 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-2a49a35d813c Creating 
 Container birka-kept-check-api-run-2a49a35d813c Created 
2026-12-13 00:12:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=87f5c129-6974-4c57-a65f-c06e3cae781f role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-c1fcfb393e7d Creating 
 Container birka-kept-check-api-run-c1fcfb393e7d Created 
2026-12-13 00:12:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=0fe20d5c-8ab5-4337-a4ad-e5acc5e0c9ee role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-0ab3619f4675 Creating 
 Container birka-kept-check-api-run-0ab3619f4675 Created 
2026-12-13 00:12:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=524ff586-d6ce-409e-93b5-9ace4d69b8e9 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-868b2dfe8c98 Creating 
 Container birka-kept-check-api-run-868b2dfe8c98 Created 
2026-12-13 00:12:52 [info     ] people.granted                 [app.modules.identity.people] membership_id=c7f1c98b-08ba-403b-848f-f66a8fc3ae4a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
7b7d5bfb-9dc4-49c0-8b0f-3499e7b11c78
```

- held: two sales recorded; Ірина Боржник owes 1500.00

# Part 2. Ніна starts the return from paper, Оксана the payment from paper, each of 01:57 naming Дарина; neither pressed

Ніна's return before the press: `овернути 1 шт. Цілі − Цілі: 1 + Пошкоджені − Пошкоджені: 0 + Додати причину Лоран бежевий бежевий · M × 1 З паперу · Повернути 1 800,00 грн Як повернули гроші під час збою Готівкою На картку Переказом З паперу · Повернути покупцю 1 800,00 грн готівкою Хто прийняв: Дарина · за папером сьогодні, 01:57`

Оксана's payment before the press: `.12 Історія · 1 Внесок з паперу Вношу внесок з паперу Сервер не відповідав Хто прийняв: Дарина Час з паперу Це було вчора Сума, грн Увесь залишок 1 500,00 грн 1 2 3 4 5 6 7 8 9 , 0 Сума, грн: 300 З паперу · Готівка З паперу · Картка З паперу · Переказ Хто прийняв: Дарина · за папером сьогодні, 01:57`

# Part 3. The owner takes Дарина out of MAIN; each presses; then opens the sheet again, «Не вказано», and presses again

**Дарина leaves MAIN, on the owner's word** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 --store MAIN
```

```
Container birka-kept-check-api-run-e1583bc2b964 Creating 
 Container birka-kept-check-api-run-e1583bc2b964 Created 
2026-12-13 00:12:57 [info     ] people.removed                 [app.modules.identity.people] membership_id=d87b88fb-739b-466e-8246-f3273bc54783 sign_ins_ended=True
removed: 700000406 from MAIN
```

**The returns: their mark, who took them by the paper, the paper's time** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(during_outage || ' ' || coalesce(outage_taken_by::text, 'nobody') || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI'), ', '), '-') FROM refund;
SQL
```

```
1 true nobody 01:57
```

**The payments from paper: their sum, who took them by the paper, the paper's time** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(amount::text || ' ' || coalesce(outage_taken_by::text, 'nobody') || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI'), ', '), '-') FROM credit_entry WHERE kind = 'PAYMENT' AND during_outage;
SQL
```

```
1 300.00 nobody 01:57
```

Ніна's return: pressed, it sent ['POST /api/v1/sales/15191be0-337f-4532-90f6-2d8e11454d6c/refunds 422']; it says `← До списку Повернення Продаж 13.12, 02:12 · 1 800,00 грн Режим: з паперу Повернення позначать «під час збою». Воно увійде в сьогоднішні повернення й у касу до наступного закриття. Гроші, які віддали під час збою, вдруге не віддавайте. Що повертають Вношу повернення з паперу Сервер не відповідав Хто прийняв: Дарина Час з паперу Це було вчора Лоран бежевий бежевий · M 1 800,00 грн за 1 шт. · можна повернути 1 шт. Цілі − Цілі: 1 + Пошкоджені − Пошкоджені: 0 + Додати причину Ця людина не може прийм`

Its sheet opened again: `З паперу
Що вносите з паперу?
Перші дні, до затвердження залишків
Сервер не відповідав
Хто прийняв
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

Pressed again with «Не вказано»: it sent ['POST /api/v1/sales/15191be0-337f-4532-90f6-2d8e11454d6c/refunds 201']; it says `Продаж Замовлення Каса Ще Повернення записано Магазин на Ринку · Ніна Повернено під час збою · за папером 13.12, 01:57 Уже повернули під час збою 1 800,00 грн 1 800,00 грн готівкою повернули під час збою — вдруге не повертайте. Лоран бежевий бежевий · M × 1 Цілі: 1 шт. — на склад, з якого продали. Помилилися з поверненням? Продайте ці речі знову на касі. Ще повернення Новий продаж`

Оксана's payment: pressed, it sent ['POST /api/v1/credits/0980e4ef-03e5-4f22-9bd5-4a2d6e5f8e0a/payments 422']; it says `← До боргів Лоран шоколад шоколад × 1 Ірина Боржник · «Магазин на Ринку» · з 13.12 Режим: з паперу Внесок позначать «під час збою». Він увійде в касу до наступного закриття. Гроші вже взяли — на терміналі нічого не проводьте. Винні 1 500,00 грн Сплачено 500,00 грн з 2 000,00 грн · останній внесок 13.12 Історія · 1 Внесок з паперу Вношу внесок з паперу Сервер не відповідав Хто прийняв: Дарина Час з паперу Це було вчора Ця людина не може приймати це в цьому магазині. Оберіть іншу або залиште «не в`

Its sheet opened again: `З паперу
Що вносите з паперу?
Перші дні, до затвердження залишків
Сервер не відповідав
Хто прийняв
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

Pressed again with «Не вказано»: it sent ['POST /api/v1/credits/0980e4ef-03e5-4f22-9bd5-4a2d6e5f8e0a/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Оксана Внесок під час збою · за папером 13.12, 01:57 Уже взяли під час збою 300,00 грн Внесок 300,00 грн з паперу записано: готівкою. Залишок боргу 1 200,00 грн. Лоран шоколад шоколад × 1 Усього винні магазину «Магазин на Ринку» 1 200,00 грн Відкрити борг До боргів`

The database: returns `1 true nobody 01:57`; payments from paper `1 300.00 nobody 01:57`

- held: the return naming Дарина: refused (422), «Ця людина не може приймати це в цьому магазині. Оберіть іншу або залиште «не вказано».», nothing recorded

- DID NOT HOLD: the return's sheet opened again after the refusal no longer offers Дарина

> **Finding:** the return's sheet opened again after the refusal no longer offers Дарина


- held: the return pressed again with «Не вказано»: recorded once

- held: the payment naming Дарина: refused (422), «Ця людина не може приймати це в цьому магазині. Оберіть іншу або залиште «не вказано».», nothing recorded

- DID NOT HOLD: the payment's sheet opened again after the refusal no longer offers Дарина

> **Finding:** the payment's sheet opened again after the refusal no longer offers Дарина


- held: the payment pressed again with «Не вказано»: recorded once

- held: the database: one return and one payment from paper, each naming nobody, the paper's time kept; Ірина Боржник owes 1200.00

The pages' console errors: {'nina': ['Failed to load resource: the server responded with a status of 422 ()'], 'oksana': ['Failed to load resource: the server responded with a status of 422 ()']}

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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the return's sheet opened again after the refusal no longer offers Дарина
- the payment's sheet opened again after the refusal no longer offers Дарина
