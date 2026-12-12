# Rehearsal: a person's place in SECOND changed while their phone keeps an operation there

One server at main, `80c8430`; started 2026-12-12 11:23:55 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `80c8430`; SECOND's goods in its own warehouse, and an order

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

**Install step 3, the images, at `80c8430`** — held (exit 0, 1.3 s)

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

**Install step 4 and 8's directory, at `80c8430`** — held (exit 0, 10.4 s)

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
80c8430
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `80c8430`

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
2026-12-12 09:24:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=6eed1390-2417-49ab-b94a-5950cf72cde5 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-bc704f93a0f5 Creating 
 Container birka-kept-check-api-run-bc704f93a0f5 Created 
2026-12-12 09:24:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=f5d7be60-a0c1-4138-b141-0d05c16e9918 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-1ad6954a44ba Creating 
 Container birka-kept-check-api-run-1ad6954a44ba Created 
2026-12-12 09:24:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=0a3d758a-9ba3-45b5-8b08-55e7aa0a5f3f role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-6991a8f003fd Creating 
 Container birka-kept-check-api-run-6991a8f003fd Created 
2026-12-12 09:24:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=8325e26a-d883-4ea2-9fa2-8c104f9c1c66 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-ca563278b91e Creating 
 Container birka-kept-check-api-run-ca563278b91e Created 
2026-12-12 09:24:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=cf1d8d97-df12-4daf-a039-9b0435262b68 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-29ad931dc7c1 Creating 
 Container birka-kept-check-api-run-29ad931dc7c1 Created 
2026-12-12 09:24:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=ead9745e-29a9-43c8-82a5-bb548275ff23 role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-27db055b53fd Creating 
 Container birka-kept-check-api-run-27db055b53fd Created 
2026-12-12 09:24:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=ccb786e8-3a60-4090-b596-3df4f5bf335d role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-ac832cbd0f1e Creating 
 Container birka-kept-check-api-run-ac832cbd0f1e Created 
2026-12-12 09:24:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=99c5de4b-41c5-4c1c-96db-dc51609d47fe role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна" --approved-by 700000401
```

```
Container birka-kept-check-api-run-a2adbab67ac9 Creating 
 Container birka-kept-check-api-run-a2adbab67ac9 Created 
2026-12-12 09:24:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=484693f0-fdae-45a8-adf5-299cf0168e29 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
18fc7904-cc78-4f71-a9a6-ff5a7f8533b6
```

**The order's status** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '0184c4aa-f0a5-4d69-abf9-82fdbb4f4fd3';
SQL
```

```
READY_TO_DISPATCH
```

- held: Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «Власний склад другого магазину»; an order of SECOND from it, one Марсель 52, 2 600, by «Нова пошта»: READY_TO_DISPATCH

# Case R. Ліна begins a stocktake of SECOND's own warehouse and counts Марсель 50 with no network; the owner makes her a seller of SECOND

**The stocktake's counts on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
0
```

- held: 11:24:22 the stocktake begun on her page; her count of Марсель 50 (2 of 3) kept: «Підрахунок ще не підтверджено», ['stocktake-count-pending']; the server holds no count

**The owner's word: Ліна a seller of SECOND (a grant takes the old role away)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role SELLER --approved-by 700000401
```

```
Container birka-kept-check-api-run-66edd0a80955 Creating 
 Container birka-kept-check-api-run-66edd0a80955 Created 
2026-12-12 09:24:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=484693f0-fdae-45a8-adf5-299cf0168e29 role=SELLER
granted: 700000405 is SELLER in SECOND
```

Ліна's page left open, back on the network: ['POST /api/v1/stocktakes/ec38c4ec-4184-4338-a1c2-ae3a1a607e77/counts 403']; it says ['- alert: "Підрахунок не записано: у вас більше немає права проводити інвентаризацію. Зверніться до власника."', '- heading "Інвентаризація · «Власний склад другого магазину»" [level=1]']; keeps []

Ліна's page: `Підрахунок не записано: у вас більше немає права проводити інвентаризацію. Зверніться до власника. ← Інвентаризація Інвентаризація · «Власний склад другого магазину» Завершити Почато о 11:24 · Ліна Не пораховані 2 Пораховані 0 Марсель чорний чорний 50 в обліку 3 52 в обліку 2 1 Знайшли товар, якого немає в списку`

**The stocktake's counts on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
0
```

- held: her count sent once and refused: nothing recorded; her phone says «Підрахунок не записано: …» in the words for a right lost, and keeps nothing

- held: her phone works again: the till opens to her, a seller of SECOND

# Case S. Марко presses «Відправлено» on SECOND's order with no network; the owner takes him out of SECOND

- held: 11:24:33 kept: «Операцію «Відправлено» ще не підтверджено», ['pending']

**The owner's word: Марко out of SECOND (he stays a seller of MAIN)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people remove --telegram-user-id 700000434 --store SECOND --approved-by 700000401
```

```
Container birka-kept-check-api-run-17792da96872 Creating 
 Container birka-kept-check-api-run-17792da96872 Created 
2026-12-12 09:24:33 [info     ] people.removed                 [app.modules.identity.people] membership_id=99c5de4b-41c5-4c1c-96db-dc51609d47fe sign_ins_ended=False
removed: 700000434 from SECOND
```

**The order's status** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT status FROM customer_order WHERE id = '0184c4aa-f0a5-4d69-abf9-82fdbb4f4fd3';
SQL
```

```
READY_TO_DISPATCH
```

Марко's page left open, back on the network: sent ['POST /api/v1/orders/0184c4aa-f0a5-4d69-abf9-82fdbb4f4fd3/dispatch 403']; it says ['- heading "Марсель чорний чорний · 52" [level=1]', '- heading "Операцію «Відправлено» ще не підтверджено" [level=3]', '- alert: Немає доступу до цієї операції або складу. Зверніться до менеджера.', '- alert:', '- heading "У посилці" [level=3]', '- heading "Доставка" [level=3]']; keeps ['pending']

His page: `Продаж Замовлення Каса Ще ← До замовлень Марсель чорний чорний · 52 Магазин у ТЦ · Марко · замовлено 12.12 · № 0184c4aa Змінити магазин Ще не підтверджено Операцію «Відправлено» ще не підтверджено Марсель чорний чорний · 52 · Нова пошта — сервер не відповів. Двічі цю операцію не запишуть. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 11:24. Телефон перевірить сам. Нічого не повторюйте, поки він не скаже «не записано». Перевірити результат замовлення Немає доступу до цієї операції або складу. Зверніться до менеджера. Немає доступу до цієї операції або складу. Зверніться до менеджера. Спробувати ще раз До відправлення 12.12 Відправлено Прибув на пошту Клієнт забрав У ПОСИЛЦІ Мар`

The order, as the server has it: READY_TO_DISPATCH

- held: his phone waits: «Відправлено» still kept on it; the server records nothing, the order ready to dispatch

His app opened again: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Марко Продати Повернути Внесок Вношу продаж з паперу На складі «Спільний склад» зараз немає товару в обліку. Поки власник не затвердить початкові залишки, продавайте на папері.`

In MAIN: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Марко Продати Повернути Внесок Вношу продаж з паперу На складі «Спільний склад» зараз немає товару в обліку. Поки власник не затвердить початкові залишки, продавайте на папері.`

- held: SECOND no longer opens for him: not offered as the app opens; MAIN does

The pages' console errors: {'lina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()'], 'marko': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()']}

**Removed** — ran (exit 0, 1.1 s)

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
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_db_data Removing 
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
