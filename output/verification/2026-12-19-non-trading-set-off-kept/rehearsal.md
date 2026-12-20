# Rehearsal: a set-off and a write-off kept on the owner's phone for a store that does not trade

One server at main, `6976f6b`; started 2026-12-19 16:31:01 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `6976f6b`; SECOND returns a coat to «Зоря» and owes «Зоря» and «Фортуна» an invoice each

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

**Install step 3, the images, at `6976f6b`** — held (exit 0, 1.1 s)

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

**Install step 4 and 8's directory, at `6976f6b`** — held (exit 0, 10.3 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.6 s)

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
2026-12-19 14:31:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=fa724009-003f-44dc-9004-5b701b1f6021 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-606bae33a193 Creating 
 Container birka-kept-check-api-run-606bae33a193 Created 
2026-12-19 14:31:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=1d0c3bcc-67c2-49be-93d6-9829401c7c52 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-e38f2fe3b4aa Creating 
 Container birka-kept-check-api-run-e38f2fe3b4aa Created 
2026-12-19 14:31:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=707a3f1b-ea6e-46ac-b111-a99726ee0740 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-c9d9b3954ca3 Creating 
 Container birka-kept-check-api-run-c9d9b3954ca3 Created 
2026-12-19 14:31:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=0dcbf6b5-aa00-453e-8edd-1dc50900df46 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-baeaa1e8bc98 Creating 
 Container birka-kept-check-api-run-baeaa1e8bc98 Created 
2026-12-19 14:31:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=cb8d3055-b4fa-45a3-9d6b-bd6b426ec732 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-b75d68139450 Creating 
 Container birka-kept-check-api-run-b75d68139450 Created 
2026-12-19 14:31:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=ed6aa5da-584e-4205-a19c-ca137407f95f role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-ef2b9fb1b5fb Creating 
 Container birka-kept-check-api-run-ef2b9fb1b5fb Created 
2026-12-19 14:31:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=1c4cdc8e-6771-4e28-bad3-e0c9dc5e30a8 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-b4d31320b3c0 Creating 
 Container birka-kept-check-api-run-b4d31320b3c0 Created 
2026-12-19 14:31:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=8a670130-02e7-4439-98e5-c5a71eb87ff7 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-63358a67a3b6 Creating 
 Container birka-kept-check-api-run-63358a67a3b6 Created 
2026-12-19 14:31:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=ade736ae-3423-44be-870f-f053ebd014c7 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
cbc50f06-1788-4f88-b8a9-0f52f31c1cdd
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
6976f6b
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `6976f6b`; SECOND received a coat into its own warehouse and returned it to «Зоря»; it owes «Зоря» 3 000 and «Фортуна» 2 000

# Part 2 (N1). The owner's set-off on SECOND's invoice to «Зоря», kept; SECOND archived

Kept: True, ['supplier-invoice-pending']. The archive: 200 ARCHIVED

Власниця's page back on the network sent nothing by itself; «Перевірити результат заліку» pressed, as its words ask.

Власниця's page left open, back on the network: ['POST /api/v1/supplier-invoices/184a525f-87db-48ab-9779-61a9ef40a907/set-offs 403']; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Магазин закрито, він в архіві: операції в ньому не проводяться."', '- heading "Історія" [level=3]']; keeps ['supplier-invoice-pending']

The owner's page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Накладні Зоря Магазин у ТЦ · Власниця Змінити магазин Ще не підтверджено Залік ще не підтверджено Невідомо, чи записано залік. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 16:31. Перевірити результат заліку Магазин закрито, він в архіві: операції в ньому не проводяться. Записано 19.12, 16:31 · Власниця · накладна № 1 Винні 3 000,00 грн Сплачено 0,00 грн з 3 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

«Перевірити результат заліку» pressed twice more: [(['POST /api/v1/supplier-invoices/184a525f-87db-48ab-9779-61a9ef40a907/set-offs 403'], '- heading "Зоря" [level=1] | - heading "Залік ще не підтверджено" [level=3] | - alert: "Магазин закрито, він в архіві: операції в ньому не проводяться." | - heading "Історія" [level=3]'), (['POST /api/v1/supplier-invoices/184a525f-87db-48ab-9779-61a9ef40a907/set-offs 403'], '- heading "Зоря" [level=1] | - heading "Залік ще не підтверджено" [level=3] | - alert: "Магазин закрито, він в архіві: операції в ньому не проводяться." | - heading "Історія" [level=3]')]

The app opened again, its doors: `Де ви сьогодні? Продажі запишуться на той магазин, у якому ви зараз. Магазин на Ринку MAIN Магазин у ТЦ SECOND Закрито, в архіві з 19.12.2026`. SECOND's door tapped: the stub shown True; it keeps ['supplier-invoice-pending']; it says ['- status:', '- heading "Залік ще не підтверджено" [level=3]', '- heading "Сьогодні" [level=1]', '- status', '- heading "Сьогодні досі" [level=2]', '- heading "Магазин на Ринку" [level=3]']. «Зоря»'s invoice as the server has it: OPEN, owed 3000.00, entries []

- held: kept while SECOND traded; SECOND archived; back on the network it sends nothing by itself, and at its button it is refused (403) in the archive's words «Магазин закрито, він в архіві: операції в ньому не проводяться.»; each press asks again; the phone holds it, its stub shown at SECOND's door, also opened again; nothing recorded, the invoice owes 3 000

# Part 3 (N2). The owner's write-off of SECOND's invoice to «Фортуна», kept, from «Накладні магазинів, що не працюють»

On the phone that holds the set-off, the actions offered: `Накладна «Фортуна» від 19.12 Списати залишок`

Власниця's page back on the network sent nothing by itself; «Перевірити результат списання» pressed, as its words ask.

Власниця's page left open, back on the network: ['POST /api/v1/supplier-invoices/e590495a-a731-4a12-a6e2-c514dfaa0f37/write-off 200']; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Списання записано один раз" [level=3]']; keeps ['supplier-invoice-pending']

«Фортуна»'s invoice as the server has it: WRITTEN_OFF, owed 0.00, its write-off's note «Постачальник пробачив борг»

After it, kept under MAIN's key: False; the set-off still kept under SECOND's: True

- held: kept on «Накладні магазинів, що не працюють» (beside the held set-off), sent nothing by itself, and at its button written off once; nothing owed; the phone keeps nothing of it, the set-off still kept; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Списання записано один раз" [level=3]']

# Part 4. SECOND opened to trade again; the held set-off at its button

SECOND opened again: 200 ACTIVE

Pressed: [(['POST /api/v1/supplier-invoices/184a525f-87db-48ab-9779-61a9ef40a907/set-offs 201'], '- heading "Накладні" [level=1] | - status: | - heading "Залік записано один раз" [level=3]')]; it keeps []. «Зоря»'s invoice: OPEN, owed 2000.00, entries ['SET_OFF']

- held: with SECOND trading again the held set-off lands at its button, once: the invoice owes 2 000; the phone keeps nothing

The pages' console errors: {'owner': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'owner-laptop': []}

**Removed** — ran (exit 0, 1.4 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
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
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
