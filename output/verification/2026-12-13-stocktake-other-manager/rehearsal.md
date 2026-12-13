# Rehearsal: a stocktake left open when its manager is made a seller, finished by another manager of the store

One server at main, `1a8a2bb`; started 2026-12-13 02:35:02 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

# Part 1. Installed at main, `1a8a2bb`; SECOND's goods in its own warehouse; Ліна and Ярина managers of SECOND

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

**Install step 3, the images, at `1a8a2bb`** — held (exit 0, 1.2 s)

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

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.2 s)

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
2026-12-13 00:35:18 [info     ] people.granted                 [app.modules.identity.people] membership_id=c8b282ae-1d36-4916-97c7-2968be7e66ff role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-6cb7e8276b12 Creating 
 Container birka-kept-check-api-run-6cb7e8276b12 Created 
2026-12-13 00:35:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=0f49f894-ec75-417f-b5ec-54cb7e62a232 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-47bf525ec22e Creating 
 Container birka-kept-check-api-run-47bf525ec22e Created 
2026-12-13 00:35:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=f79437d0-e54e-47ae-9851-eaeb62c94b90 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-258858c7883b Creating 
 Container birka-kept-check-api-run-258858c7883b Created 
2026-12-13 00:35:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=bbacae5d-ceff-49c1-9744-16227efc2328 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-4fd08aa9b5dd Creating 
 Container birka-kept-check-api-run-4fd08aa9b5dd Created 
2026-12-13 00:35:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=d354b7a9-206d-448f-89ea-c0213f03eb56 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-5732e17092b7 Creating 
 Container birka-kept-check-api-run-5732e17092b7 Created 
2026-12-13 00:35:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=5d4645c6-d015-49ab-8845-c9e011d03c3c role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-8b4ca5a81ed0 Creating 
 Container birka-kept-check-api-run-8b4ca5a81ed0 Created 
2026-12-13 00:35:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=9c3513c6-0ea5-4092-86ad-9c6f1a3a23d0 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-69c0ff9bf231 Creating 
 Container birka-kept-check-api-run-69c0ff9bf231 Created 
2026-12-13 00:35:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=456611ce-ae04-49b2-93fd-730f22e316ef role=SELLER
granted: 700000434 is SELLER in SECOND
```

**Install step 7 again: Ліна, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role MANAGER --name "Ліна" --approved-by 700000401
```

```
Container birka-kept-check-api-run-c1f3d74d76fc Creating 
 Container birka-kept-check-api-run-c1f3d74d76fc Created 
2026-12-13 00:35:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=f6993fa4-b7c0-490d-8d1b-3b797d026015 role=MANAGER
granted: 700000405 is MANAGER in SECOND
```

**Install step 7 again: Ярина, a manager of SECOND** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000497 --store SECOND --role MANAGER --name "Ярина" --approved-by 700000401
```

```
Container birka-kept-check-api-run-03ed16042fa2 Creating 
 Container birka-kept-check-api-run-03ed16042fa2 Created 
2026-12-13 00:35:25 [info     ] people.granted                 [app.modules.identity.people] membership_id=537ac02e-22bb-46c0-b968-d759d105563d role=MANAGER
granted: 700000497 is MANAGER in SECOND
```

**The second store's own warehouse** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';
SQL
```

```
d62d43e9-d4c1-4baf-a99e-1cd4c481d75b
```

- held: Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «Власний склад другого магазину»

# Part 2. Ліна begins a stocktake of SECOND's own warehouse and counts Марсель 50: 2 of 3

Ліна's page sent ['POST /api/v1/stocktakes/f13dc2cc-6ae4-4918-843b-0004cab20cfb/counts 201']

**The stocktake's counts on the server** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
1
```

- held: 02:35:35 the stocktake begun on her page; her count of Марсель 50 (2 of 3) recorded

# Part 3. The owner makes Ліна a seller of SECOND

**The owner's word: Ліна a seller of SECOND (a grant takes the old role away)** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant --telegram-user-id 700000405 --store SECOND --role SELLER --approved-by 700000401
```

```
Container birka-kept-check-api-run-258b9b7a568e Creating 
 Container birka-kept-check-api-run-258b9b7a568e Created 
2026-12-13 00:35:36 [info     ] people.granted                 [app.modules.identity.people] membership_id=f6993fa4-b7c0-490d-8d1b-3b797d026015 role=SELLER
granted: 700000405 is SELLER in SECOND
```

**Stocktakes open** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake WHERE finished_at IS NULL;
SQL
```

```
1
```

- held: the stocktake stays open

# Part 4. Ярина opens «Інвентаризація», SECOND's own warehouse; continues, counts Марсель 52: 2, and finishes

Ярина's «Інвентаризація»: `Сьогодні Продаж Замовлення Гроші Ще ← Ще Інвентаризація Магазин у ТЦ · Ярина Власний склад другого магазину Спільний склад Триває з 02:35 · Ліна Пораховано 1 · нестача 1 шт. Продовжити Знайшли товар, якого немає в списку`

The stocktake on her page: `← Інвентаризація Інвентаризація · «Власний склад другого магазину» Завершити Почато о 02:35 · Ліна Не пораховані 1 Пораховані 1 Завантажуємо позиції… Знайшли товар, якого немає в списку`

- held: the open stocktake offered to Ярина («Продовжити») and opened

It sent ['POST /api/v1/stocktakes/f13dc2cc-6ae4-4918-843b-0004cab20cfb/counts 201', 'POST /api/v1/stocktakes/f13dc2cc-6ae4-4918-843b-0004cab20cfb/finish 200']

Asked before finishing: `Завершити інвентаризацію складу «Власний склад другого магазину»? НЕСТАЧА 1 шт. Після завершення рахувати в цій інвентаризації вже не можна. Бот надішле підсумок власнику мережі, якщо завершує не власник. Так, завершити Скасувати`

The result: `Сьогодні Продаж Замовлення Гроші Ще Інвентаризацію завершено Склад «Власний склад другого магазину» · Ярина Пораховано позицій: 2 Нестача 1 шт. · 1 позиція Марсель чорний чорний · 50 — −1 шт. (пораховано 2, Ліна) До інвентаризації`

- held: Ярина's count of Марсель 52 recorded once; she finished it: «Інвентаризацію завершено»

# Part 5. The stocktake as recorded

**The stocktake: begun by, finished by, its frozen sums** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT us.display_name || ' / ' || uf.display_name || ' / ' || st.counted_positions || ' counted, ' || st.unchecked_positions || ' unchecked, ' || st.shortage_units || ' short in ' || st.shortage_positions || ', ' || st.surplus_units || ' over' FROM stocktake st JOIN app_user us ON us.id = st.started_by_user_id JOIN app_user uf ON uf.id = st.finished_by_user_id;
SQL
```

```
Ліна / Ярина / 2 counted, 0 unchecked, 1 short in 1, 0 over
```

**Its counts, by whom** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT string_agg(u.display_name || ' ' || c.counted_quantity, ', ' ORDER BY c.created_at) FROM stocktake_count c JOIN app_user u ON u.id = c.counted_by_user_id;
SQL
```

```
Ліна 2, Ярина 2
```

The stocktake: `Ліна / Ярина / 2 counted, 0 unchecked, 1 short in 1, 0 over`; its counts: `Ліна 2, Ярина 2`

- held: begun by Ліна, finished by Ярина; Ліна's count made before her change stands beside Ярина's; two positions counted, one short by one

The pages' console errors: {'lina': [], 'yaryna': []}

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
 Volume birka-kept-check_db_data Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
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
