# Rehearsal: a blocked store, an expense and a buyer's payment kept there

One server at main, `f1bcbd5`; started 2026-12-13 00:33:10 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `f1bcbd5`; Олена's debt at SECOND; SECOND's first count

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

**Install step 3, the images, at `f1bcbd5`** — held (exit 0, 2.6 s)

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

**Install step 4 and 8's directory, at `f1bcbd5`** — held (exit 0, 10.3 s)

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
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-backup-watch-1 Started 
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
2026-12-12 22:33:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=bff46143-0976-4e03-9e86-bfdcfaa51080 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-38abc17183e1 Creating 
 Container birka-kept-check-api-run-38abc17183e1 Created 
2026-12-12 22:33:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=e4a073a9-9d00-49f9-9125-5ad8ee40938f role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-fdf7105b6791 Creating 
 Container birka-kept-check-api-run-fdf7105b6791 Created 
2026-12-12 22:33:29 [info     ] people.granted                 [app.modules.identity.people] membership_id=9b67d128-6011-4afb-8839-7d48fccbd635 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-3a2e8ad3ee73 Creating 
 Container birka-kept-check-api-run-3a2e8ad3ee73 Created 
2026-12-12 22:33:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=5f70be02-26f4-4a6c-8cd8-7bfb7b4c4c76 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-9de666cbe3b2 Creating 
 Container birka-kept-check-api-run-9de666cbe3b2 Created 
2026-12-12 22:33:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=b8f5ae81-0526-4cfc-892e-da620d9c14b2 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-b441f6c720cc Creating 
 Container birka-kept-check-api-run-b441f6c720cc Created 
2026-12-12 22:33:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=f2327296-eb55-4c53-8222-83b68cee9c13 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-25033acf36fe Creating 
 Container birka-kept-check-api-run-25033acf36fe Created 
2026-12-12 22:33:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=464cbff9-65f1-4888-8186-60ae285ec19b role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-652b8b93eff9 Creating 
 Container birka-kept-check-api-run-652b8b93eff9 Created 
2026-12-12 22:33:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=ca094e17-e3b4-483a-bb5b-1a496c5b7149 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
ccf648cb-dfc7-40ee-b421-151d8a13206b
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-25101383fac7 Creating 
 Container birka-kept-check-api-run-25101383fac7 Created 
2026-12-12 22:33:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=652dfa03-8e05-4163-8be1-165b35dbece8 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

Used through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 into «Власний склад другого магазину» and sells one on credit to Олена Винна, 2 600, 600 paid now.

- held: Олена Винна owes SECOND 2000.00

**SECOND's money** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM cash_movement WHERE store_id = 'd8f5feb6-198e-48f5-bf5c-7d8122d2f283') || ' ' || (SELECT count(*) FROM credit_entry WHERE kind = 'PAYMENT');
SQL
```

```
0 1
```

- held: 00:33 SECOND's first count: 500, by Зоряна, on her page; no movement; one payment, the 600 paid at the sale

# Part 2. With no network: Тетяна's 150 for «Витрати», Зоряна's 300 from Олена Винна; the owner blocks SECOND

**What the server holds with both kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM cash_movement WHERE store_id = 'd8f5feb6-198e-48f5-bf5c-7d8122d2f283') || ' ' || (SELECT count(*) FROM credit_entry WHERE kind = 'PAYMENT');
SQL
```

```
0 1
```

- held: 00:33:41 kept: «Видачу ще не підтверджено» on Тетяна's page, «Внесок ще не підтверджено» on Зоряна's; the server holds neither: [('Тетяна', ['cash-pending']), ('Зоряна', ['credit-pending'])]

Тетяна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. Продаж Замовлення Каса Ще Каса Магазин у ТЦ · Тетяна Сьогодні закрито о 00:33 · Зоряна Сервер не відповідає. Касу зараз не закрити: сервер не відповідає. Перерахуйте гроші й запишіть суму для себе. Якщо сервер відповість сьогодні — спершу внесіть усе з паперу, потім закрийте касу; якщо ні — закриєте наступного вечора. Спробувати ще раз Видати з каси Ще не підтверджено Видачу ще не підтверджено Видача 150,00 грн · Витрати — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 00:33. Телефон пер`

Зоряна's page: `Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси. ← До боргів Марсель чорний чорний × 1 Олена Винна · «Магазин у ТЦ» · з 13.12 Ще не підтверджено Внесок ще не підтверджено Внесок 300,00 грн готівкою за «Марсель чорний чорний × 1» — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 00:33. Запишіть цю операцію на папері з позначкою «у телефоні — Зоряна» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевіряємо кожні 20 с Перевірити результат внеску Винні 2 000,00 грн Сплачено 600,0`

The block's answer: 200 {"id":"d8f5feb6-198e-48f5-bf5c-7d8122d2f283","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T22:33:41.206115Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T22:33:41.203873Z"}]}

SECOND, as the server has it: BLOCKED

- held: the owner blocks SECOND, with a reason

# Part 3. Each page back on the network, then opened again

Тетяна's page left open, back on the network: ['POST /api/v1/cash/movements 403']; it says ['- heading "Каса" [level=1]', '- alert:', '- heading "Видати з каси" [level=2]', '- heading "Видачу ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."']; keeps ['cash-pending']

**What the server holds after Тетяна's page** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM cash_movement WHERE store_id = 'd8f5feb6-198e-48f5-bf5c-7d8122d2f283') || ' ' || (SELECT count(*) FROM credit_entry WHERE kind = 'PAYMENT');
SQL
```

```
0 1
```

- held: Тетяна's movement sent once and refused (403): nothing recorded; sent ['POST /api/v1/cash/movements 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Каса" [level=1]', '- alert:', '- heading "Видати з каси" [level=2]', '- heading "Видачу ще не підтверджено" [level=3]']

Тетяна's app opened again: `Магазин у ТЦ · Тетяна Магазин заблоковано власником з 13.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Тетяна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the movement

Зоряна's page left open, back on the network: ['POST /api/v1/credits/6d5e3832-cb02-4519-a8e3-b9c6cc69a495/payments 403']; it says ['- heading "Марсель чорний чорний × 1" [level=1]', '- heading "Внесок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."']; keeps ['credit-pending']

**What the server holds after Зоряна's page** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM cash_movement WHERE store_id = 'd8f5feb6-198e-48f5-bf5c-7d8122d2f283') || ' ' || (SELECT count(*) FROM credit_entry WHERE kind = 'PAYMENT');
SQL
```

```
0 1
```

- held: Зоряна's credit sent once and refused (403): nothing recorded; sent ['POST /api/v1/credits/6d5e3832-cb02-4519-a8e3-b9c6cc69a495/payments 403']

- held: her phone keeps it and says «Магазин заблоковано власником: операції в ньому зупинено.»: ['- heading "Марсель чорний чорний × 1" [level=1]', '- heading "Внесок ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."']

Зоряна's app opened again: `Магазин у ТЦ · Зоряна Магазин заблоковано власником з 13.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: Зоряна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone still keeps the credit

# Part 4. The owner lets SECOND trade again; each app opened in SECOND

The answer: 200 {"id":"d8f5feb6-198e-48f5-bf5c-7d8122d2f283","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"ACTIVE","state_since":"2026-12-12T22:34:01.747508Z","changes":[{"from_state":"BLOCKED","to_state":"ACTIVE","reason":"Перевірку закінчено","by":"Власниця","at":"2026-12-12T22:34:01.744107Z"},{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","a

Тетяна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/cash/movements 201']; it says `Продаж Замовлення Каса Ще Каса Магазин у ТЦ · Тетяна Сьогодні закрито о 00:33 · Зоряна Видачу записано один раз: Витрати, 150,00 грн. Видати з каси Витрати, кур’єру постачальника Змінити спосіб оплати Ваші операції до закриття ВИДАНО Й ВНЕСЕНО ПІСЛЯ ЗАКРИТТЯ 00:34 Витрати · Пакети для магазину Тетяна −150,00 грн`

Зоряна's app sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/credits/6d5e3832-cb02-4519-a8e3-b9c6cc69a495/payments 201']; it says `Продаж Замовлення Каса Ще Продаж Магазин у ТЦ · Зоряна Внесок записано один раз Готівка 300,00 грн Внесок 300,00 грн готівкою. Олена Винна: залишок боргу 1 700,00 грн. Зрозуміло Продати Повернути Внесок Ім’я або телефон ОВ Олена Винна 0671110007 · Марсель чорний чорний × 1 1 700,00 грн`

**SECOND's money after both apps** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT (SELECT count(*) FROM cash_movement WHERE store_id = 'd8f5feb6-198e-48f5-bf5c-7d8122d2f283') || ' ' || (SELECT count(*) FROM credit_entry WHERE kind = 'PAYMENT');
SQL
```

```
1 2
```

**SECOND's movements** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(amount::text, ',') FROM cash_movement WHERE store_id = 'd8f5feb6-198e-48f5-bf5c-7d8122d2f283';
SQL
```

```
150.00
```

SECOND's movements: 150.00; the payments, the sale's 600 with them: 2; Олена Винна owes 1700.00

- held: SECOND trades again; opened there, each app sends its own once by itself: the expense of 150 and the payment of 300, each recorded once; Олена Винна owes 1700.00; the phones keep nothing: {'Тетяна': True, 'Зоряна': True}

The pages' console errors: {'zoriana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()']}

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
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
