> **The first run, kept as it ran.** Its first six checks held, cases B and X among them. It then stopped on the script: it asked to let SECOND trade again with no reason, which the server refuses (422, `reason` required), so SECOND stayed blocked and Тетяна's app opened on its plate. The rerun gives a reason ([rehearsal.md](rehearsal.md)).

# Rehearsal: a blocked store's own people on their phones, and a payment cancelled on a phone

One server at main, `1f6ef6f`; started 2026-12-12 13:27:38 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1f6ef6f`; SECOND's goods; its borrowed sold and marked sold; Ліна pays 1 000 at SECOND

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

**Install step 3, the images, at `1f6ef6f`** — held (exit 0, 1.1 s)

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

**Install step 4 and 8's directory, at `1f6ef6f`** — held (exit 0, 10.3 s)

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
1f6ef6f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1f6ef6f`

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
2026-12-12 11:27:54 [info     ] people.granted                 [app.modules.identity.people] membership_id=ecc89162-b17a-4d53-b3b7-d4ee382ebbce role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-ec7a60d0bb03 Creating 
 Container birka-kept-check-api-run-ec7a60d0bb03 Created 
2026-12-12 11:27:55 [info     ] people.granted                 [app.modules.identity.people] membership_id=7d9703bf-9b19-4fc2-b7ff-142cc4d2b450 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-a1b37b59e7ab Creating 
 Container birka-kept-check-api-run-a1b37b59e7ab Created 
2026-12-12 11:27:56 [info     ] people.granted                 [app.modules.identity.people] membership_id=40bc9c94-397c-4890-b0c8-4206be59090f role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-78a150d308a0 Creating 
 Container birka-kept-check-api-run-78a150d308a0 Created 
2026-12-12 11:27:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=7331248d-433f-42e8-8ebf-cc963db86935 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-1941f02efebe Creating 
 Container birka-kept-check-api-run-1941f02efebe Created 
2026-12-12 11:27:57 [info     ] people.granted                 [app.modules.identity.people] membership_id=c75d18ef-a0a2-4848-af55-0a7493bc9f96 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-28c7e4623210 Creating 
 Container birka-kept-check-api-run-28c7e4623210 Created 
2026-12-12 11:27:58 [info     ] people.granted                 [app.modules.identity.people] membership_id=f2aeebf6-c46d-482e-9a6f-d47aa0f8aa87 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-b63d17a46062 Creating 
 Container birka-kept-check-api-run-b63d17a46062 Created 
2026-12-12 11:27:59 [info     ] people.granted                 [app.modules.identity.people] membership_id=122c8314-a471-4d3c-8639-6e1b881cf2a8 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-0a8e3126bd96 Creating 
 Container birka-kept-check-api-run-0a8e3126bd96 Created 
2026-12-12 11:28:00 [info     ] people.granted                 [app.modules.identity.people] membership_id=17874b54-ed86-432e-9b95-ac50ec51e185 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-f7fd506b987f Creating 
 Container birka-kept-check-api-run-f7fd506b987f Created 
2026-12-12 11:28:01 [info     ] people.granted                 [app.modules.identity.people] membership_id=0987eabb-0569-4f8f-a7e7-0dae6ecbbc7a role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
ec3175c2-504c-42c9-93b1-de941131b7ac
```

Ліна marks the two borrowed sold: 201 {"id":"6ee574a7-0704-4b2f-9d0e-5ad67262978e","store_id":"df06d976-acbc-4e23-bb58-dea5d833c3d7","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"c533f3c9-dd11-4e36-9315-551e71652ff4","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"0.00","set_off":"0.00","written_off":"0.00","owed":"4000.00","by":"Ліна",

Ліна pays 1 000 at SECOND: 201 {"id":"6ee574a7-0704-4b2f-9d0e-5ad67262978e","store_id":"df06d976-acbc-4e23-bb58-dea5d833c3d7","store_name":"Магазин у ТЦ","store_state":"ACTIVE","supplier":{"id":"c533f3c9-dd11-4e36-9315-551e71652ff4","name":"Сусідня крамниця","phone":"0671234569"},"amount":"4000.00","currency_code":"UAH","note":null,"status":"OPEN","paid":"1000.00","set_off":"0.00","written_off":"0.00","owed":"3000.00","by":"Лін

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
2
```

- held: Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, and two Марсель 50 of the shop's own into SECOND's own warehouse; Тетяна sells both 52; Ліна marks them sold: an invoice of 4 000; she pays 1 000 of it at SECOND: 3 000 owed

# Case B. Тетяна sells a Марсель 50 with no network; the owner blocks SECOND

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
2
```

- held: 13:28:05 kept: «Продаж ще не підтверджено» on Тетяна's page, ['sale-pending']; the server holds the two sales of before

The block's answer: 200 {"id":"df06d976-acbc-4e23-bb58-dea5d833c3d7","name":"Магазин у ТЦ","code":"SECOND","kind":"SECONDARY","state":"BLOCKED","state_since":"2026-12-12T11:28:05.066990Z","changes":[{"from_state":"ACTIVE","to_state":"BLOCKED","reason":"Перевірка в магазині у ТЦ","by":"Власниця","at":"2026-12-12T11:28:05.064375Z"}]}

SECOND, as the server has it: BLOCKED

Тетяна's page left open, back on the network: ['POST /api/v1/sales 403']; it says ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."', '- alert:', '- alert:']; keeps ['sale-pending']

Тетяна's page: `Продаж Замовлення Каса Ще Продаж Магазин у ТЦ · Тетяна Ще не підтверджено Продаж ще не підтверджено Продаж на 2 600,00 грн · Готівка — сервер не відповів. Двічі він не запишеться. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 13:28. Запишіть цю операцію на папері з позначкою «у телефоні — Тетяна» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевірити результат продажу Магазин заблоковано власником: операції в ньому зупинено. Продати Повернути Внесок Сервер знову відповідає: продажі з паперу можна вносити. Внесіть їх до закриття каси. Вношу продаж з паперу Пізніше Магазин заблоковано власником: операції в ньому зупинено. Спробувати ще раз Склад «Спільний склад» ще чекає початкових залишків: його товар продавайте на папері. Знайти модель Вношу продаж з паперу Магазин заблоковано власником: операції в ньому `

**Every sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM sale;
SQL
```

```
2
```

- held: SECOND blocked; her sale sent once and refused, nothing recorded; her phone keeps it: sent ['POST /api/v1/sales 403'], it says ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: "Магазин заблоковано власником: операції в ньому зупинено."']

Тетяна's app opened again: `Магазин у ТЦ · Тетяна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

Ліна's app opened again: `Магазин у ТЦ · Ліна Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника. Спробувати ще раз`

Its sections: []

- held: opened again while SECOND is blocked, each says «Магазин заблоковано власником…»; Тетяна's phone still keeps the sale

# Case X. Лариса cancels Ліна's 1 000 on her phone, through MAIN, SECOND blocked

Its card: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Сусідня крамниця Магазин на Ринку · Лариса Записано 12.12, 13:28 · Ліна За продане позичене: Марсель чорний чорний, 52 × 2. Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ». Винні 3 000,00 грн Сплачено 1 000,00 грн з 4 000,00 грн · остання оплата 12.12 ІСТОРІЯ Скасувати: 12.12 Оплата 1 000,00 грн Ліна 1 000,00 грн Сплатити`

Its history: `Скасувати: 12.12 Оплата 1 000,00 грн Ліна 1 000,00 грн`

The sheet: `Скасувати: оплата 1 000,00 грн Оплата 1 000,00 грн записано помилково? Борг зросте на цю суму. Чому скасовуємо Так, скасувати Не скасовувати`

The card after: `Сьогодні Продаж Замовлення Гроші Ще ← Накладні Сусідня крамниця Магазин на Ринку · Лариса Записано 12.12, 13:28 · Ліна За продане позичене: Марсель чорний чорний, 52 × 2. Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ». Оплату 1 000,00 грн скасовано. Залишок 4 000,00 грн. Винні 4 000,00 грн Сплачено 0,00 грн з 4 000,00 грн ІСТОРІЯ 12.12 Оплата 1 000,00 грн Ліна Скасовано 12.12 · Оплату внесли помилково · Лариса 1 000,00 грн Сплатити`

The invoice, as the server has it: OPEN, owed 4000.00; Ліна's payment: {'id': 'ac3408cc-cb54-4b6b-916e-4ef3c0c56a5a', 'kind': 'PAYMENT', 'amount': '1000.00', 'at': '2026-12-12T11:28:01.555032Z', 'by': 'Ліна', 'note': None, 'paid_at': None, 'supplier_return_id': None, 'cancelled': {'reason': 'Оплату внесли помилково', 'by': 'Лариса', 'at': '2026-12-12T11:28:25.382614Z'}}

- held: case X: on Лариса's phone the card says «Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ».»; Ліна's payment in its history, pressed, asks «Скасувати: оплата 1 000,00 грн»; with its reason, «Так, скасувати»: cancelled, 4 000 owed again

# SECOND trades again: the owner lets it; Тетяна opens the app again

The answer: 422 {"detail":[{"type":"missing","loc":["body","reason"],"msg":"Field required","input":{"command_id":"4db70015-a4a9-4d27-a880-0794a8b2b9fb","state":"ACTIVE"}}]}

> **Finding:** the rehearsal stopped: RuntimeError('tetiana: no workspace')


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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_edge Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- the rehearsal stopped: RuntimeError('tetiana: no workspace')
