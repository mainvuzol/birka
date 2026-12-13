# Rehearsal: a debt's payment by transfer typed from paper after the close, naming a person who has left: refused, then the app opened again

One server at main, `1a8a2bb`; started 2026-12-13 02:46:54 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; Ірина Боржник's debt; MAIN's first count, a business day back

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.3 s)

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
2026-12-13 00:47:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=8a1fbafc-c587-4032-8d40-66eb4ebf5400 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-a99ec85587ab Creating 
 Container birka-kept-check-api-run-a99ec85587ab Created 
2026-12-13 00:47:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=6181797d-d8a5-4e3f-8bd2-730062fe1e2a role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-74a1d3b86f97 Creating 
 Container birka-kept-check-api-run-74a1d3b86f97 Created 
2026-12-13 00:47:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=a6c90133-c014-45d5-ba87-378126e30977 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-e48f41a40bec Creating 
 Container birka-kept-check-api-run-e48f41a40bec Created 
2026-12-13 00:47:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=b92dfa4a-6231-463e-b113-604ef82be386 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-69199a34a1c2 Creating 
 Container birka-kept-check-api-run-69199a34a1c2 Created 
2026-12-13 00:47:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=ab6ba7e8-3d38-4391-98ac-23b7c3669fee role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-3950c2b88c35 Creating 
 Container birka-kept-check-api-run-3950c2b88c35 Created 
2026-12-13 00:47:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=19e9ea4e-3b6c-4b96-a895-661aa2aa3e9e role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-65c48bdde28b Creating 
 Container birka-kept-check-api-run-65c48bdde28b Created 
2026-12-13 00:47:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=b9f61e46-bd5c-4e8e-9941-69520c70fcf5 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-7e1bd8b57a65 Creating 
 Container birka-kept-check-api-run-7e1bd8b57a65 Created 
2026-12-13 00:47:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=c15b559a-0ce3-4071-9eed-e292d4f49097 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
15fd3f4e-16e2-461a-9a51-cbd9b8f8df77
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

- held: Ірина Боржник owes 1 500; 02:47 MAIN's first count, 1 000, a business day back

# Part 2. On paper during an outage at 02:32: Ірина Боржник paid 300 by transfer, Дарина named as who took it. Nothing typed yet.

# Part 3. Before typing the paper, Оксана closes the drawer, counting 1 000

**MAIN's closes after the first evening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = 'cd43f1e2-83d8-485a-be2c-3b12f69aeaef';
SQL
```

```
opening 1000.00, 1000.00 of 1000.00 (0.00)
```

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

Through the API: {"number": 2, "expected": "1000.00", "counted": "1000.00", "difference": "0.00", "card": {"came_in": "0.00", "went_out": "0.00", "corrected": "0.00", "net": "0.00"}, "transfer": {"came_in": "0.00", "went_out": "0.00", "corrected": "0.00", "net": "0.00"}, "reason_required": false}

- held: the close before the paper: «Збіглося до копійки», «Переказ 0,00 грн»; nothing asked (`opening 1000.00, 1000.00 of 1000.00 (0.00)`)

# Part 4. The owner takes Дарина out of MAIN; Ніна types the paper naming her; then opens the app again and starts again

**Дарина leaves MAIN, on the owner's word** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 --store MAIN
```

```
Container birka-kept-check-api-run-b89375f52463 Creating 
 Container birka-kept-check-api-run-b89375f52463 Created 
2026-12-13 00:47:24 [info     ] people.removed                 [app.modules.identity.people] membership_id=a468da01-15e6-45ed-9bfb-7271b697694f sign_ins_ended=True
removed: 700000406 from MAIN
```

**The payment: its mark, who took it by the paper, the way, the sum** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(during_outage || ' ' || coalesce(outage_taken_by::text, 'nobody') || ' ' || coalesce(payment_method, '-') || ' ' || amount::text, ', '), '-') FROM credit_entry WHERE kind = 'PAYMENT' AND credit_id = '92dc33b7-29bd-43b2-8280-f5f01c32f601' AND amount = 300;
SQL
```

```
1 true nobody TRANSFER 300.00
```

Pressed, it sent ['POST /api/v1/credits/92dc33b7-29bd-43b2-8280-f5f01c32f601/payments 422']; it says `← До боргів Лоран шоколад шоколад × 1 Ірина Боржник · «Магазин на Ринку» · з 13.12 Режим: з паперу Внесок позначать «під час збою». Він увійде в касу до наступного закриття. Гроші вже взяли — на терміналі нічого не проводьте. Винні 1 500,00 грн Сплачено 500,00 грн з 2 000,00 грн · останній внесок 13.12 Історія · 1 Внесок з паперу Вношу внесок з паперу Сервер не відповідав Хто прийняв: Дарина Час з`

The app opened again, the sheet: `З паперу
Що вносите з паперу?
Перші дні, до затвердження залишків
Сервер не відповідав

Оберіть, що вносите: позначка залишиться назавжди.

Хто прийняв
Не вказано
Богдана
Віра
Власниця
Лариса
Марко
Ніна
Оксана
Олена
Готово`

Pressed with «Не вказано», it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/credits/92dc33b7-29bd-43b2-8280-f5f01c32f601/payments 201']; it says `Продаж Замовлення Каса Ще Внесок записано Магазин на Ринку · Ніна Внесок під час збою · за папером 13.12, 02:32 Уже взяли під час збою 300,00 грн Внесок 300,00 грн з паперу записано: переказом — отримано під час збою, звірте з папером. Залишок боргу 1 200,00 грн. Лоран шоколад шоколад × 1 Усього винні магазину «Магазин на Ринку» 1 200,00 грн Відкрити борг До боргів`

The database: `1 true nobody TRANSFER 300.00`

- held: naming Дарина: refused (422), «Ця людина не може приймати це в цьому магазині. Оберіть іншу або залиште «не вказано».», nothing recorded

- held: the app opened again: the payment's sheet no longer offers Дарина

- held: «Не вказано»: one payment recorded, marked, by transfer, naming nobody

# Part 5. The next evening: Оксана counts 1 000 again

**Staged: the closes moved one business day back again** — held (exit 0, 0.1 s)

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
1 2026-12-10 true 1000.00
2 2026-12-11 false 1000.00
```

MAIN's closes now: `SET
UPDATE 2
1 2026-12-10 true 1000.00
2 2026-12-11 false 1000.00`

**MAIN's closes after the next evening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = 'cd43f1e2-83d8-485a-be2c-3b12f69aeaef';
SQL
```

```
opening 1000.00, 1000.00 of 1000.00 (0.00), 1000.00 of 1000.00 (0.00)
```

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 300,00 грн Готово`

Through the API: {"number": 3, "expected": "1000.00", "counted": "1000.00", "difference": "0.00", "card": {"came_in": "0.00", "went_out": "0.00", "corrected": "0.00", "net": "0.00"}, "transfer": {"came_in": "300.00", "went_out": "0.00", "corrected": "0.00", "net": "300.00"}, "reason_required": false}

- held: the next close: «Збіглося до копійки», the 300 by transfer beside the drawer; nothing asked (`opening 1000.00, 1000.00 of 1000.00 (0.00), 1000.00 of 1000.00 (0.00)`)

The pages' console errors: {'oksana': [], 'nina': ['Failed to load resource: the server responded with a status of 422 ()']}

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
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
