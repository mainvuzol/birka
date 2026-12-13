# Rehearsal: a transfer sale's return typed from paper after the close, naming a person who has left: refused, then the app opened again

One server at main, `1a8a2bb`; started 2026-12-13 02:35:48 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; a sale by transfer; MAIN's first count, a business day back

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.0 s)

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
2026-12-13 00:36:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=ac8d067e-93cf-4b82-b576-fc344ab700ba role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-38b5e7b5d06a Creating 
 Container birka-kept-check-api-run-38b5e7b5d06a Created 
2026-12-13 00:36:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=6b4f5fc7-bd0c-4e38-9135-c42a97c86969 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-6b6fa4529636 Creating 
 Container birka-kept-check-api-run-6b6fa4529636 Created 
2026-12-13 00:36:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=ed93b984-cee4-47e0-b70d-7341f5048bcb role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-b86258cf1961 Creating 
 Container birka-kept-check-api-run-b86258cf1961 Created 
2026-12-13 00:36:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=1f32be64-2329-4d15-89fb-a0ac707864d0 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-40643f8045bb Creating 
 Container birka-kept-check-api-run-40643f8045bb Created 
2026-12-13 00:36:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=50dd0e24-226f-4dfa-86a0-38121a9388dc role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-fdb675d62797 Creating 
 Container birka-kept-check-api-run-fdb675d62797 Created 
2026-12-13 00:36:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=7074dccd-2e7e-40c5-b968-6eb516f9d18f role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-1b757f2c95e2 Creating 
 Container birka-kept-check-api-run-1b757f2c95e2 Created 
2026-12-13 00:36:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=eb5f7bb5-c41a-4de0-96fe-f027f14b53ea role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-74791a0dd7d6 Creating 
 Container birka-kept-check-api-run-74791a0dd7d6 Created 
2026-12-13 00:36:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=37fa7b17-f9d4-46fb-8b27-3b3006d40d5a role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
e454ac8b-6bc3-4c44-82aa-45f3fc6a0899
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

- held: the transfer sale recorded; 02:36 MAIN's first count, 1 000, a business day back

# Part 2. On paper during an outage at 02:21: the sale returned, 1 800 sent back by transfer, Дарина named as who took it. Nothing typed yet.

# Part 3. Before typing the paper, Оксана closes the drawer, counting 1 000

**MAIN's closes after the first evening** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '47c72ce9-0792-4624-9c05-bb01396d7c84';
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
Container birka-kept-check-api-run-f45d932bd939 Creating 
 Container birka-kept-check-api-run-f45d932bd939 Created 
2026-12-13 00:36:18 [info     ] people.removed                 [app.modules.identity.people] membership_id=b25d66b0-e3b4-446f-9fe7-da78ac41ca2b sign_ins_ended=True
removed: 700000406 from MAIN
```

**The returns: their mark, who took them by the paper, the way, the sum** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || coalesce(string_agg(during_outage || ' ' || coalesce(outage_taken_by::text, 'nobody') || ' ' || coalesce(payment_method, '-') || ' ' || total_amount::text, ', '), '-') FROM refund;
SQL
```

```
1 true nobody TRANSFER 1800.00
```

Pressed, it sent ['POST /api/v1/sales/70a19b51-e2ec-4fd2-8e86-3491b94c8f89/refunds 422']; it says `← До списку Повернення Продаж 13.12, 02:36 · 1 800,00 грн Режим: з паперу Повернення позначать «під час збою». Воно увійде в сьогоднішні повернення й у касу до наступного закриття. Гроші, які віддали під час збою, вдруге не віддавайте. Що повертають Вношу повернення з паперу Сервер не відповідав Хто прийняв: Дарина Час з паперу Це було вчора Лоран бежевий бежевий · M 1 800,00 грн за 1 шт. · можна `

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

Pressed with «Не вказано», it sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales/70a19b51-e2ec-4fd2-8e86-3491b94c8f89/refunds 201']; it says `Продаж Замовлення Каса Ще Повернення записано Магазин на Ринку · Ніна Повернено під час збою · за папером 13.12, 02:21 Уже повернули під час збою 1 800,00 грн 1 800,00 грн переказом повернули під час збою — вдруге не повертайте. Лоран бежевий бежевий · M × 1 Цілі: 1 шт. — на склад, з якого продали. Помилилися з поверненням? Продайте ці речі знову на касі. Ще повернення Новий продаж`

The database: `1 true nobody TRANSFER 1800.00`

- held: naming Дарина: refused (422), «Ця людина не може приймати це в цьому магазині. Оберіть іншу або залиште «не вказано».», nothing recorded

- held: the app opened again: the sheet no longer offers Дарина

- held: «Не вказано»: one return recorded, marked, by transfer, naming nobody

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
SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, ', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '47c72ce9-0792-4624-9c05-bb01396d7c84';
SQL
```

```
opening 1000.00, 1000.00 of 1000.00 (0.00), 1000.00 of 1000.00 (0.00)
```

Her close: `Продаж Замовлення Каса Ще Касу закрито Магазин на Ринку · Оксана · закриття 12.12 Мало бути 1 000,00 грн Порахували 1 000,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ −1 800,00 грн Готово`

Through the API: {"number": 3, "expected": "1000.00", "counted": "1000.00", "difference": "0.00", "card": {"came_in": "0.00", "went_out": "0.00", "corrected": "0.00", "net": "0.00"}, "transfer": {"came_in": "0.00", "went_out": "1800.00", "corrected": "0.00", "net": "-1800.00"}, "reason_required": false}

- held: the next close: «Збіглося до копійки», «Переказ −1 800,00 грн» beside the drawer; nothing asked (`opening 1000.00, 1000.00 of 1000.00 (0.00), 1000.00 of 1000.00 (0.00)`)

The pages' console errors: {'oksana': [], 'nina': ['Failed to load resource: the server responded with a status of 422 ()']}

**Removed** — ran (exit 0, 1.1 s)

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
