> **The first run, kept as it ran.** It stopped on the script's last step, not on the app: after SECOND traded again, Зоряна's app was opened the way that waits for «Розділи», and a count refused as too late leaves her on the count's own screen, with no menu (as the stale count of 2026-12-10 found). Everything before it held, Ліна's count recorded once. The later runs open her app as from the bot and count again on that screen: [second-run.md](second-run.md), then [rehearsal.md](rehearsal.md).

# Rehearsal: a blocked store, a stocktake's count and the drawer's close kept there

One server at main, `f1bcbd5`; started 2026-12-12 23:51:04 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `f1bcbd5`; two Марсель 48 in SECOND's own warehouse; SECOND's first count, a business day back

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

**Install step 3, the images, at `f1bcbd5`** — held (exit 0, 7.7 s)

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

**Install step 4 and 8's directory, at `f1bcbd5`** — held (exit 0, 10.5 s)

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
f1bcbd5
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `f1bcbd5`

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
2026-12-12 21:51:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=2f6bf937-26f5-4c03-8222-1cb11165c0b8 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-f4073f15748c Creating 
 Container birka-kept-check-api-run-f4073f15748c Created 
2026-12-12 21:51:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=e480b4a3-dad8-4f89-8694-28e6599b85b6 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-98498073c725 Creating 
 Container birka-kept-check-api-run-98498073c725 Created 
2026-12-12 21:51:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=31d3d5c4-2772-4ddc-be55-b6ad2dbe2ba3 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-4624446ad6d7 Creating 
 Container birka-kept-check-api-run-4624446ad6d7 Created 
2026-12-12 21:51:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=7912e806-a508-4ecb-b058-ef7344dcdbd5 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-561c4b0daf9b Creating 
 Container birka-kept-check-api-run-561c4b0daf9b Created 
2026-12-12 21:51:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=a8dc24de-ae9a-445c-b5ca-369224048e9b role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-222e740c1808 Creating 
 Container birka-kept-check-api-run-222e740c1808 Created 
2026-12-12 21:51:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=17ac595f-09be-4991-9494-de700605bf92 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-cc74632672a3 Creating 
 Container birka-kept-check-api-run-cc74632672a3 Created 
2026-12-12 21:51:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=1d999552-cf8a-416b-8fa0-1b5fbab0e5e3 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-39e4ea5dd79d Creating 
 Container birka-kept-check-api-run-39e4ea5dd79d Created 
2026-12-12 21:51:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=e62ed330-5c72-4ce1-bfd1-b864d8059623 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
0fae1937-3e2c-415b-aff3-df83ce6d6cfd
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-66ddbb481152 Creating 
 Container birka-kept-check-api-run-66ddbb481152 Created 
2026-12-12 21:51:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=646c10a5-efef-4593-9b42-61bdf43c02cf role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 into «Власний склад другого магазину».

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
1 2026-12-11 true 500.00
```

SECOND's closes now: `SET
UPDATE 1
1 2026-12-11 true 500.00`

**SECOND's closes** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '0667fe09-40f5-4934-bd9f-0f1508e70006');
SQL
```

```
0 1
```

- held: 23:51 SECOND's first count: 500, by Зоряна, on her page; a business day back

# Part 2. With no network: Ліна's stocktake count, Зоряна's close; the owner blocks SECOND

**What the server holds with both kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '0667fe09-40f5-4934-bd9f-0f1508e70006');
SQL
```

```
0 1
```

- held: 23:51:41 kept: Ліна's count of Марсель 48 (1 of 2) in the stocktake begun on her page, Зоряна's close of 500, each «Підрахунок ще не підтверджено»; the server holds neither: [('Ліна', ['stocktake-count-pending']), ('Зоряна', ['cash-pending'])]

Ліна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. ← Інвентаризація Інвентаризація · «Власний склад другого магазину» Завершити Почато о 23:51 · Ліна Ще не підтверджено Підрахунок ще не підтверджено Невідомо, чи записано попередній підрахунок інвентаризації. Перевірте результат — той самий підрахунок не застосується двічі. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 23:51. Запишіть цю операцію на папері з позначкою «у телефоні — Ліна» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевіряємо кожні 20 с Перевірити резул`

Зоряна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Продаж Замовлення Каса Ще Каса Магазин у ТЦ · Зоряна Каса відкрита · останнє закриття 11.12, 23:51 · Зоряна Ще не підтверджено Підрахунок ще не підтверджено Підрахунок 500,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 23:51. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевіряємо кожні 20 с Перевірити підрахунок Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закри`

The block's answer: 200 {"id":"0667fe09-40f5-4934-bd9f-0f1508e70006","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T21:51:42.119742Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T21:51:42.116110Z"}]}

SECOND, as the server has it: BLOCKED

- held: the owner blocks SECOND, with a reason

# Part 3. Each page back on the network, then opened again

Ліна's page left open, back on the network: ['POST /api/v1/stocktakes/77e8bd5b-ae8b-49e4-bc34-4b4d26b2ed3a/counts 403']; it says ['- heading "Інвентаризація · «Власний склад другого магазину»" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']; keeps ['stocktake-count-pending']

**What the server holds after Ліна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '0667fe09-40f5-4934-bd9f-0f1508e70006');
SQL
```

```
0 1
```

- held: Ліна's stocktake sent once and refused (403): nothing recorded; sent ['POST /api/v1/stocktakes/77e8bd5b-ae8b-49e4-bc34-4b4d26b2ed3a/counts 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Інвентаризація · «Власний склад другого магазину»" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

Ліна's app opened again: `Магазин у ТЦ · Ліна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Ліна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the stocktake

Зоряна's page left open, back on the network: ['POST /api/v1/cash/closes 403']; it says ['- heading "Каса" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']; keeps ['cash-pending']

**What the server holds after Зоряна's page** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '0667fe09-40f5-4934-bd9f-0f1508e70006');
SQL
```

```
0 1
```

- held: Зоряна's count sent once and refused (403): nothing recorded; sent ['POST /api/v1/cash/closes 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Каса" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

Зоряна's app opened again: `Магазин у ТЦ · Зоряна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Зоряна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the count

# Part 4. At 00:02:11, over ten minutes after Зоряна's count, the owner lets SECOND trade again; each app opened in SECOND

The answer: 200 {"id":"0667fe09-40f5-4934-bd9f-0f1508e70006","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T22:02:13.319198Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T22:02:13.312866Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

Ліна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/stocktakes/77e8bd5b-ae8b-49e4-bc34-4b4d26b2ed3a/counts 201']; it says `Сьогодні Продаж Замовлення Гроші Ще ← Ще Інвентаризація Магазин у ТЦ · Ліна Підрахунок записано один раз Облік 2 → 1. Зрозуміло Власний склад другого магазину Спільний склад`

**What the server holds after Ліна's app** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '0667fe09-40f5-4934-bd9f-0f1508e70006');
SQL
```

```
1 1
```

- held: SECOND trades again; opened there, Ліна's app sends her count once by itself: recorded, her phone keeps nothing ([])

> **Finding:** the rehearsal stopped: RuntimeError('zoriana: no workspace')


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
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('zoriana: no workspace')
