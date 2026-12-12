# Rehearsal: «Завершити» pressed by a seller on a stocktake left open, and a delivery kept while its person is taken out of SECOND

One server at main, `1f6ef6f`; started 2026-12-12 13:32:05 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1f6ef6f`; SECOND's goods in its own warehouse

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

**Install step 3, the images, at `1f6ef6f`** — held (exit 0, 1.0 s)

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

**Install step 4 and 8's directory, at `1f6ef6f`** — held (exit 0, 10.2 s)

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
1f6ef6f
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1f6ef6f`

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
2026-12-12 11:32:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=f7add9d0-7f67-418f-ae23-c4149f4fefc4 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-01ba62a0dc66 Creating 
 Container birka-kept-check-api-run-01ba62a0dc66 Created 
2026-12-12 11:32:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=5b308953-0a4b-4166-83ba-6edfc7640474 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-0c88e22a87cb Creating 
 Container birka-kept-check-api-run-0c88e22a87cb Created 
2026-12-12 11:32:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=bd0694b8-8890-4ec3-b60d-3c2d80fbc578 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-68fdf7fbb304 Creating 
 Container birka-kept-check-api-run-68fdf7fbb304 Created 
2026-12-12 11:32:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=d9a120d7-8a14-4b1e-8cc0-634e26e2a084 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-e236461f8950 Creating 
 Container birka-kept-check-api-run-e236461f8950 Created 
2026-12-12 11:32:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=00b4aec0-8a2f-4ce6-9a74-7aa3480788ef role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-943d800386db Creating 
 Container birka-kept-check-api-run-943d800386db Created 
2026-12-12 11:32:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=f7aab65e-8fc3-4a29-93eb-505e3c397eeb role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-606204252fdb Creating 
 Container birka-kept-check-api-run-606204252fdb Created 
2026-12-12 11:32:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=5f2e0a50-2928-49eb-a2e7-09ff4148983f role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-91754610a014 Creating 
 Container birka-kept-check-api-run-91754610a014 Created 
2026-12-12 11:32:27 [info     ] people.granted                 [app.modules.identity.people] membership_id=67d211ad-7657-45e0-866c-4c46145a8171 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна" --approved-by 700000401
```

```
Container birka-kept-check-api-run-bd315869404b Creating 
 Container birka-kept-check-api-run-bd315869404b Created 
2026-12-12 11:32:28 [info     ] people.granted                 [app.modules.identity.people] membership_id=b9f33db3-860b-4ce3-9ca9-df2130332368 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
5f621cd4-be65-4393-9ef9-44ac81fe3258
```

**SECOND's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT sz.code || ':' || sum(b.quantity) FROM inventory b JOIN size sz ON sz.id = b.size_id JOIN stock_location l ON l.id = b.location_id WHERE l.code = 'BOOTSTRAP-CHILD' GROUP BY sz.code ORDER BY sz.code;
SQL
```

```
50:3
52:2
```

- held: Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «Власний склад другого магазину»: 50:3 52:2

# Case F. Ліна begins a stocktake of SECOND's own warehouse and counts both positions; the owner makes her a seller; she presses «Завершити» on the page left open

**The stocktake's counts on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
2
```

**Stocktakes still open** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake WHERE finished_at IS NULL;
SQL
```

```
1
```

- held: 13:32:44 the stocktake begun on her page; both positions counted and recorded: Марсель 50, 3 of 3; 52, 2 of 2

**The owner's word: Ліна a seller of SECOND (a grant takes the old role away)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role SELLER --approved-by 700000401
```

```
Container birka-kept-check-api-run-cdb5a9165a54 Creating 
 Container birka-kept-check-api-run-cdb5a9165a54 Created 
2026-12-12 11:32:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=b9f33db3-860b-4ce3-9ca9-df2130332368 role=SELLER
granted: 700000405 is SELLER in SECOND
```

Ліна's page, left open: `← Інвентаризація Інвентаризація · «Власний склад другого магазину» Завершити Почато о 13:32 · Ліна Не пораховані 0 Пораховані 2 Усі позиції з залишком пораховано. Знайшли товар, якого немає в списку Записано: Марсель чорний чорний · 52 — збігається з обліком (2)`

**SECOND's own warehouse after her press** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT sz.code || ':' || sum(b.quantity) FROM inventory b JOIN size sz ON sz.id = b.size_id JOIN stock_location l ON l.id = b.location_id WHERE l.code = 'BOOTSTRAP-CHILD' GROUP BY sz.code ORDER BY sz.code;
SQL
```

```
50:3
52:2
```

The sheet: `Завершити інвентаризацію складу «Власний склад другого магазину»? Розбіжностей немає Після завершення рахувати в цій інвентаризації вже не можна. Бот надішле підсумок власнику мережі, якщо завершує не власник. Так, завершити Скасувати`

Her press sent ['POST /api/v1/stocktakes/f346ce61-1a00-4507-86f1-92606bb38fd9/finish 403']; it says ['- heading "Інвентаризація · «Власний склад другого магазину»" [level=1]', '- heading "Завершити інвентаризацію складу «Власний склад другого магазину»?" [level=2]', '- alert: Немає доступу до цієї операції або складу. Зверніться до менеджера.']

Her page: `← Інвентаризація Інвентаризація · «Власний склад другого магазину» Завершити Почато о 13:32 · Ліна Не пораховані 0 Пораховані 2 Усі позиції з залишком пораховано. Знайшли товар, якого немає в списку Завершити інвентаризацію складу «Власний склад другого магазину»? Розбіжностей немає Після завершення рахувати в цій інвентаризації вже не можна. Бот надішле підсумок власнику мережі, якщо завершує не власник. Немає доступу до цієї операції або складу. Зверніться до менеджера. Так, завершити Скасувати`

**Stocktakes still open** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake WHERE finished_at IS NULL;
SQL
```

```
1
```

- held: «Завершити» still offered to her as a seller; pressed and confirmed, it is refused (403): the stocktake stays open, the stock as it was (50:3 52:2); sent ['POST /api/v1/stocktakes/f346ce61-1a00-4507-86f1-92606bb38fd9/finish 403']

- held: her page says it was not done and stays on the stocktake: ['- alert: Немає доступу до цієї операції або складу. Зверніться до менеджера.']

# Case D. Марко records two Марсель 48 into SECOND's own warehouse with no network; the owner takes him out of SECOND

**Deliveries on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM goods_receipt;
SQL
```

```
1
```

- held: 13:32:50 kept: «Приймання ще не підтверджено», ['receipt-pending']; the server holds Ліна's delivery alone

**The owner's word: Марко out of SECOND (he stays a seller of MAIN)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people remove --telegram-user-id 700000434 --store SECOND --approved-by 700000401
```

```
Container birka-kept-check-api-run-20ee8fbb7c76 Creating 
 Container birka-kept-check-api-run-20ee8fbb7c76 Created 
2026-12-12 11:32:51 [info     ] people.removed                 [app.modules.identity.people] membership_id=67d211ad-7657-45e0-866c-4c46145a8171 sign_ins_ended=False
removed: 700000434 from SECOND
```

Марко's page left open, back on the network: sent ['POST /api/v1/inventory/receipts 403']; it says ['- heading "Прийшов товар" [level=1]', '- heading "Приймання ще не підтверджено" [level=3]', '- alert: Немає доступу до цієї операції або складу. Зверніться до менеджера.', '- alert:', '- heading "У поставці" [level=2]']; keeps ['receipt-pending']

His page: `Продаж Замовлення Каса Ще ← Ще Прийшов товар Магазин у ТЦ · Марко Змінити магазин Ще не підтверджено Приймання ще не підтверджено Невідомо, чи записано попередню поставку. Перевірте результат — та сама поставка не буде прийнята двічі. Поки чекаємо, інші дії недоступні. Чекає відповіді сервера з 13:32. Запишіть цю операцію на папері з позначкою «у телефоні — Марко» і не вносьте її з паперу: телефон перевірить її сам. Вносьте з паперу, лише якщо застосунок скаже «не записано». Перевірити результат приймання Немає доступу до цієї операції або складу. Зверніться до менеджера. Поставка Власний склад другого магазину Спільний склад Марсель чорний чорний Змінити Немає доступу до цієї операції або с`

**Deliveries on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM goods_receipt;
SQL
```

```
1
```

- held: his phone waits: refused (403), «Немає доступу до цієї операції або складу…», the delivery still kept; the server records nothing

His app opened again: `Продаж Замовлення Каса Ще Продаж Магазин на Ринку · Марко Продати Повернути Внесок Вношу продаж з паперу На складі «Спільний склад» зараз немає товару в обліку. Поки власник не затвердить початкові залишки, продавайте на папері.`

- held: SECOND no longer opens for him: not offered as the app opens; MAIN does

**The owner's word: SECOND given back to Марко** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000434 --store SECOND --role SELLER --approved-by 700000401
```

```
Container birka-kept-check-api-run-d0993b3324a1 Creating 
 Container birka-kept-check-api-run-d0993b3324a1 Created 
2026-12-12 11:33:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=67d211ad-7657-45e0-866c-4c46145a8171 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**SECOND's own warehouse after** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT sz.code || ':' || sum(b.quantity) FROM inventory b JOIN size sz ON sz.id = b.size_id JOIN stock_location l ON l.id = b.location_id WHERE l.code = 'BOOTSTRAP-CHILD' GROUP BY sz.code ORDER BY sz.code;
SQL
```

```
48:2
50:3
52:2
```

Reopened in SECOND: sent ['POST /api/v1/auth/telegram 200', 'POST /api/v1/inventory/receipts 201']; it says `Продаж Замовлення Каса Ще ← Ще Прийшов товар Магазин у ТЦ · Марко Змінити магазин Приймання записано один раз Зрозуміло Поставка Власний склад другого магазину Спільний склад Пошук у каталозі Як надійшов: Закупівля · ціна не вказана 0 шт. Записати прихід · 0 шт.`

**Deliveries on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM goods_receipt;
SQL
```

```
2
```

- held: given back and reopened there: «Приймання записано один раз»; two Марсель 48 in «Власний склад другого магазину» (48:2 50:3 52:2); his phone keeps nothing

The pages' console errors: {'lina': ['Failed to load resource: the server responded with a status of 403 ()'], 'marko': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()']}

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
 Volume birka-kept-check_web_dist Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_default Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_default Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
