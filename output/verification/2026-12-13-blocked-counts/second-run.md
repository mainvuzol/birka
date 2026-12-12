> **The second run, kept as it ran.** 13 of 14 checks held. The one that did not was the script's: it took the stale count's refusal for a 409, and the server answers a drawer refusal after its lookup with `422 VALIDATION_ERROR`, `reason` `COUNT_IS_STALE`, `recorded: false` (`cash/service.py`, `refuse`; ADR-0012, B4). The app did what the check meant: refused, not recorded, let go, and the page said to count again; counted again, the close was recorded once. The third run checks for 422: [rehearsal.md](rehearsal.md).

# Rehearsal: a blocked store, a stocktake's count and the drawer's close kept there

One server at main, `f1bcbd5`; started 2026-12-13 00:08:44 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 3, the images, at `f1bcbd5`** — held (exit 0, 4.0 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.4 s)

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
2026-12-12 22:09:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=18c0b225-03b6-447a-86f0-1103073d46e8 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-00f4480082fb Creating 
 Container birka-kept-check-api-run-00f4480082fb Created 
2026-12-12 22:09:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=7cf2ceac-20d3-49eb-8f02-cc876187be3d role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-7d496db9a5e1 Creating 
 Container birka-kept-check-api-run-7d496db9a5e1 Created 
2026-12-12 22:09:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=dd9becea-e8e2-4ee2-a960-022222b5d9ed role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-c010176222bf Creating 
 Container birka-kept-check-api-run-c010176222bf Created 
2026-12-12 22:09:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=48e5c7b0-22df-4a3c-848c-febd5409d6c8 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-c5079f038873 Creating 
 Container birka-kept-check-api-run-c5079f038873 Created 
2026-12-12 22:09:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=3d53eca4-ac67-456a-b5ba-5ff4300a0b7b role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-d57bda8f4ee7 Creating 
 Container birka-kept-check-api-run-d57bda8f4ee7 Created 
2026-12-12 22:09:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=286a45bf-fca4-44dc-aa87-993f4c6a3fbd role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-49cc8a398255 Creating 
 Container birka-kept-check-api-run-49cc8a398255 Created 
2026-12-12 22:09:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=36b181d5-dca3-4281-a7d3-fd81cebe0ffb role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-35a1b9e4b420 Creating 
 Container birka-kept-check-api-run-35a1b9e4b420 Created 
2026-12-12 22:09:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=a9945a86-12e6-4e96-8efe-7d4d2475bd99 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
506e6af6-3c1a-40f3-a8ea-0229867c2264
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-1fe50c9a5e63 Creating 
 Container birka-kept-check-api-run-1fe50c9a5e63 Created 
2026-12-12 22:09:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=b1daed99-d21c-4cdc-af14-310d21110be4 role=MANAGER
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
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '3cadab0f-1a15-42b2-a91e-1f41ca31370d');
SQL
```

```
0 1
```

- held: 00:09 SECOND's first count: 500, by Зоряна, on her page; a business day back

# Part 2. With no network: Ліна's stocktake count, Зоряна's close; the owner blocks SECOND

**What the server holds with both kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '3cadab0f-1a15-42b2-a91e-1f41ca31370d');
SQL
```

```
0 1
```

- held: 00:09:18 kept: Ліна's count of Марсель 48 (1 of 2) in the stocktake begun on her page, Зоряна's close of 500, each «Підрахунок ще не підтверджено»; the server holds neither: [('Ліна', ['stocktake-count-pending']), ('Зоряна', ['cash-pending'])]

Ліна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. ← Інвентаризація Інвентаризація · «Власний склад другого магазину» Завершити Почато о 00:09 · Ліна Ще не підтверджено Підрахунок ще не підтверджено Невідомо, чи записано попередній підрахунок інвентаризації. Перевірте результат — той самий підрахунок не застосується двічі. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 00:09. Запишіть цю операцію на папері з позначкою «у телефоні — Ліна» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевіряємо кожні 20 с Перевірити резул`

Зоряна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Продаж Замовлення Каса Ще Каса Магазин у ТЦ · Зоряна Каса відкрита · останнє закриття 12.12, 00:09 · Зоряна Ще не підтверджено Підрахунок ще не підтверджено Підрахунок 500,00 грн — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 00:09. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевіряємо кожні 20 с Перевірити підрахунок Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закри`

The block's answer: 200 {"id":"3cadab0f-1a15-42b2-a91e-1f41ca31370d","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T22:09:18.913289Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T22:09:18.910846Z"}]}

SECOND, as the server has it: BLOCKED

- held: the owner blocks SECOND, with a reason

# Part 3. Each page back on the network, then opened again

Ліна's page left open, back on the network: ['POST /api/v1/stocktakes/fe09bdd9-d299-41a7-b378-f03985125a31/counts 403']; it says ['- heading "Інвентаризація · «Власний склад другого магазину»" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']; keeps ['stocktake-count-pending']

**What the server holds after Ліна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '3cadab0f-1a15-42b2-a91e-1f41ca31370d');
SQL
```

```
0 1
```

- held: Ліна's stocktake sent once and refused (403): nothing recorded; sent ['POST /api/v1/stocktakes/fe09bdd9-d299-41a7-b378-f03985125a31/counts 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Інвентаризація · «Власний склад другого магазину»" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

Ліна's app opened again: `Магазин у ТЦ · Ліна Магазин заблоковано власником з 13.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Ліна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the stocktake

Зоряна's page left open, back on the network: ['POST /api/v1/cash/closes 403']; it says ['- heading "Каса" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']; keeps ['cash-pending']

**What the server holds after Зоряна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '3cadab0f-1a15-42b2-a91e-1f41ca31370d');
SQL
```

```
0 1
```

- held: Зоряна's count sent once and refused (403): nothing recorded; sent ['POST /api/v1/cash/closes 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Каса" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:']

Зоряна's app opened again: `Магазин у ТЦ · Зоряна Магазин заблоковано власником з 13.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Зоряна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the count

# Part 4. At 00:19:48, over ten minutes after Зоряна's count, the owner lets SECOND trade again; each app opened in SECOND

The answer: 200 {"id":"3cadab0f-1a15-42b2-a91e-1f41ca31370d","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T22:19:50.170231Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T22:19:50.164333Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

Ліна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/stocktakes/fe09bdd9-d299-41a7-b378-f03985125a31/counts 201']; it says `Сьогодні Продаж Замовлення Гроші Ще ← Ще Інвентаризація Магазин у ТЦ · Ліна Підрахунок записано один раз Облік 2 → 1. Зрозуміло Власний склад другого магазину Спільний склад`

**What the server holds after Ліна's app** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM stocktake_count) || ' ' || (SELECT count(*) FROM cash_close WHERE store_id = '3cadab0f-1a15-42b2-a91e-1f41ca31370d');
SQL
```

```
1 1
```

- held: SECOND trades again; opened there, Ліна's app sends her count once by itself: recorded, her phone keeps nothing ([])

Зоряна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/cash/closes 422']; it says ['- heading "Підрахунок каси" [level=1]', '- alert: Підрахунок не записано — він дійшов надто пізно. Перерахуйте касу ще раз і закрийте.']; its words `← Каса Підрахунок каси Магазин у ТЦ · Зоряна · 00:19 Підрахунок не записано — він дійшов надто пізно. Перерахуйте касу ще раз і закрийте. Спершу запишіть видане з каси Поки рахуєте, не продавайте. Спершу внесіть усе з паперу й перевірте, чи нічого не чекає на інших телефонах. Скільки готівки в касі зараз 1 2 3 4 5 6 7 8 9 , 0 Закрити касу`

- DID NOT HOLD: Зоряна's app sends her close 637 s after it was taken: refused (409), not recorded, let go

> **Finding:** Зоряна's app sends her close 637 s after it was taken: refused (409), not recorded, let go


- held: her page says «Підрахунок не записано — він дійшов надто пізно. Перерахуйте касу ще раз і закрийте.»

**SECOND's closes after her close again** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) || ' ' || sum(CASE WHEN is_opening THEN 0 ELSE 1 END) || ' ' || max(counted) FROM cash_close WHERE store_id = '3cadab0f-1a15-42b2-a91e-1f41ca31370d';
SQL
```

```
2 1 500.00
```

Зоряна's page after her close again: `Продаж Замовлення Каса Ще Касу закрито Магазин у ТЦ · Зоряна · закриття 12.12 Мало бути 500,00 грн Порахували 500,00 грн Збіглося до копійки Картка звірте з чеком терміналу 0,00 грн Переказ 0,00 грн Готово`

- held: on the same screen she counts again, 500: «Касу закрито», recorded once: 2 1 500.00

The pages' console errors: {'zoriana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 422 ()'], 'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()']}

**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-caddy-1 Stopped 
 Container birka-kept-check-caddy-1 Removing 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-caddy-1 Removed 
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-web-1 Stopping 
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
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- Зоряна's app sends her close 637 s after it was taken: refused (409), not recorded, let go
