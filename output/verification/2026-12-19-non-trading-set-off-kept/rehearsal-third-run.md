# Rehearsal: a set-off and a write-off kept on the owner's phone for a store that does not trade

One server at main, `6976f6b`; started 2026-12-19 16:28:46 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install step 3, the images, at `6976f6b`** — held (exit 0, 2.7 s)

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

**Install step 4 and 8's directory, at `6976f6b`** — held (exit 0, 10.4 s)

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
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.8 s)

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
2026-12-19 14:29:04 [info     ] people.granted                 [app.modules.identity.people] membership_id=f7936c9a-b530-4446-ab0a-47144c3666c1 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-9ad391c42d47 Creating 
 Container birka-kept-check-api-run-9ad391c42d47 Created 
2026-12-19 14:29:05 [info     ] people.granted                 [app.modules.identity.people] membership_id=934fff5a-4437-4c31-bfa3-f00369a1305e role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-27ab9e964060 Creating 
 Container birka-kept-check-api-run-27ab9e964060 Created 
2026-12-19 14:29:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=120f036b-3b17-4331-9be2-2aedb7d2d79c role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-4b391ffde968 Creating 
 Container birka-kept-check-api-run-4b391ffde968 Created 
2026-12-19 14:29:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=44a87bf8-624b-47d4-a045-ac365ea6da92 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-d6ece0990cf7 Creating 
 Container birka-kept-check-api-run-d6ece0990cf7 Created 
2026-12-19 14:29:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=af947869-aae5-4c53-a2fe-d5e88d12fbb9 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-39849d65f5e8 Creating 
 Container birka-kept-check-api-run-39849d65f5e8 Created 
2026-12-19 14:29:08 [info     ] people.granted                 [app.modules.identity.people] membership_id=a515b328-5838-43af-96d0-34781c32ae18 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-af8b0e9b590e Creating 
 Container birka-kept-check-api-run-af8b0e9b590e Created 
2026-12-19 14:29:09 [info     ] people.granted                 [app.modules.identity.people] membership_id=6af61188-380f-4c54-aafb-e985f3ab7c70 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-e5f557a5f8df Creating 
 Container birka-kept-check-api-run-e5f557a5f8df Created 
2026-12-19 14:29:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=9f434ee0-b303-43a4-84cf-159b02d794c5 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна"
```

```
Container birka-kept-check-api-run-8f7f598f6bf0 Creating 
 Container birka-kept-check-api-run-8f7f598f6bf0 Created 
2026-12-19 14:29:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=568ebd34-a6aa-4f91-95e6-2e205ccbe6b8 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
acda7ae8-8e1d-4e20-a101-6b14f6ed7892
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

Власниця's page left open, back on the network: ['POST /api/v1/supplier-invoices/591f632c-7c35-4935-8a39-ef0983babfa1/set-offs 403']; it says ['- heading "Зоря" [level=1]', '- heading "Залік ще не підтверджено" [level=3]', '- alert: "Магазин закрито, він в архіві: операції в ньому не проводяться."', '- heading "Історія" [level=3]']; keeps ['supplier-invoice-pending']

The owner's page: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Накладні Зоря Магазин у ТЦ · Власниця Змінити магазин Ще не підтверджено Залік ще не підтверджено Невідомо, чи записано залік. Перевірте результат — та сама операція не запишеться двічі. Чекає відповіді сервера з 16:29. Перевірити результат заліку Магазин закрито, він в архіві: операції в ньому не проводяться. Записано 19.12, 16:29 · Власниця · накладна № 1 Винні 3 000,00 грн Сплачено 0,00 грн з 3 000,00 грн ІСТОРІЯ Оплат і заліків ще не було. Сплатити`

«Перевірити результат заліку» pressed twice more: [(['POST /api/v1/supplier-invoices/591f632c-7c35-4935-8a39-ef0983babfa1/set-offs 403'], '- heading "Зоря" [level=1] | - heading "Залік ще не підтверджено" [level=3] | - alert: "Магазин закрито, він в архіві: операції в ньому не проводяться." | - heading "Історія" [level=3]'), (['POST /api/v1/supplier-invoices/591f632c-7c35-4935-8a39-ef0983babfa1/set-offs 403'], '- heading "Зоря" [level=1] | - heading "Залік ще не підтверджено" [level=3] | - alert: "Магазин закрито, він в архіві: операції в ньому не проводяться." | - heading "Історія" [level=3]')]

The app opened again, its doors: `Де ви сьогодні? Продажі запишуться на той магазин, у якому ви зараз. Магазин на Ринку MAIN Магазин у ТЦ SECOND Закрито, в архіві з 19.12.2026`. SECOND's door tapped: the stub shown True; it keeps ['supplier-invoice-pending']; it says ['- status:', '- heading "Залік ще не підтверджено" [level=3]', '- heading "Сьогодні" [level=1]', '- status', '- heading "Сьогодні досі" [level=2]', '- heading "Магазин на Ринку" [level=3]']. «Зоря»'s invoice as the server has it: OPEN, owed 3000.00, entries []

- held: kept while SECOND traded; SECOND archived; back on the network it sends nothing by itself, and at its button it is refused (403) in the archive's words «Магазин закрито, він в архіві: операції в ньому не проводяться.»; each press asks again; the phone holds it, its stub shown at SECOND's door, also opened again; nothing recorded, the invoice owes 3 000

# Part 3 (N2). The owner's write-off of SECOND's invoice to «Фортуна», kept, from «Накладні магазинів, що не працюють»

On the phone that holds the set-off, the actions offered: `Накладна «Фортуна» від 19.12 Списати залишок`

Власниця's page back on the network sent nothing by itself; «Перевірити результат списання» pressed, as its words ask.

Власниця's page left open, back on the network: ['POST /api/v1/supplier-invoices/8449aa67-7b10-4f8c-aa22-8f7e7f9c9a59/write-off 200']; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Списання записано один раз" [level=3]']; keeps ['supplier-invoice-pending']

«Фортуна»'s invoice as the server has it: WRITTEN_OFF, owed 0.00, its write-off's note «Постачальник пробачив борг»

- DID NOT HOLD: kept on «Накладні магазинів, що не працюють» (beside the held set-off), sent nothing by itself, and at its button written off once; nothing owed; the phone keeps nothing of it; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Списання записано один раз" [level=3]']

> **Finding:** kept on «Накладні магазинів, що не працюють» (beside the held set-off), sent nothing by itself, and at its button written off once; nothing owed; the phone keeps nothing of it; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Списання записано один раз" [level=3]']


# Part 4. SECOND opened to trade again; the held set-off at its button

SECOND opened again: 200 ACTIVE

Pressed: [(['POST /api/v1/supplier-invoices/591f632c-7c35-4935-8a39-ef0983babfa1/set-offs 201'], '- heading "Накладні" [level=1] | - status: | - heading "Залік записано один раз" [level=3]')]; it keeps []. «Зоря»'s invoice: None, owed None, entries []

- DID NOT HOLD: with SECOND trading again the held set-off lands at its button, once: the invoice owes 2 000; the phone keeps nothing

> **Finding:** with SECOND trading again the held set-off lands at its button, once: the invoice owes 2 000; the phone keeps nothing


The pages' console errors: {'owner': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'owner-laptop': []}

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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

- kept on «Накладні магазинів, що не працюють» (beside the held set-off), sent nothing by itself, and at its button written off once; nothing owed; the phone keeps nothing of it; it says ['- heading "Накладні" [level=1]', '- status:', '- heading "Списання записано один раз" [level=3]']
- with SECOND trading again the held set-off lands at its button, once: the invoice owes 2 000; the phone keeps nothing
