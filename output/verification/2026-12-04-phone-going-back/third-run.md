# Rehearsal: the phone's side of a new version, and of going back

From `7d6835db` (main on 2026-10-16, just before `0041`, schema `0040_warehouse_stocktake`) to main at `68312e02` (`0041_first_days_mark`) and back; started 2026-12-04 02:08:27 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`), a Pixel 7's screen in Kyiv's time, each with its own storage.

# Part 1. The old release, `7d6835db`, installed and used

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

**Install steps 3, 4 and 8's directory, at `7d6835db`** — held (exit 0, 13.7 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58443 
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
7d6835db
0040_warehouse_stocktake.py
0040_warehouse_stocktake
```

- held: the API runs `7d6835db` on schema `0040_warehouse_stocktake`

**Install steps 6 and 7: the owner, the places, three sellers** — held (exit 0, 3.3 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER --name "Оксана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000406 --store MAIN --role SELLER --name "Дарина"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 --store MAIN --role SELLER --name "Ніна"

```

```
Container birka-edge-check-api-run-1b0e6ce77f91 Creating 
 Container birka-edge-check-api-run-1b0e6ce77f91 Created 
seed complete for organization 24871ffa-c4c5-4ecb-aead-cd4096fb3a17
 Container birka-edge-check-api-run-0908cbc42a2b Creating 
 Container birka-edge-check-api-run-0908cbc42a2b Created 
2026-12-04 00:08:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=6a621164-857d-4749-aefd-75111f6ee67b role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-aa4e4b68dd33 Creating 
 Container birka-edge-check-api-run-aa4e4b68dd33 Created 
2026-12-04 00:08:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=e4e115f3-f594-4a2e-9dad-a024a51daabb role=SELLER
granted: 700000406 is SELLER in MAIN
 Container birka-edge-check-api-run-acaa356e4160 Creating 
 Container birka-edge-check-api-run-acaa356e4160 Created 
2026-12-04 00:08:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=20e82ece-42be-4078-b240-ccde3c37e84d role=SELLER
granted: 700000407 is SELLER in MAIN
```

- held: a return typed from paper during an outage, on the old release (201)

Used at the old release: an opening list of 7 approved; deliveries; Ірина owes 1 500 of 2 000; four cash sales (2 000, 2 300, 2 400, 2 500), the first returned, typed from paper during an outage, yesterday 17:00. On hand: {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 2, 'Лоран бежевий бежевий L': 1, 'Лоран бежевий бежевий XL': 5, 'Лоран шоколад шоколад M': 6, 'Лоран шоколад шоколад L': 8, 'Марсель чорний чорний 48': 1, 'Марсель чорний чорний 50': 1, 'Марсель чорний чорний 52': 2}

**The downgrade to `0038` asked, while a return carries the outage's mark and no stocktake exists** — ran (exit 1, 0.8 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0038_customer_erasure
```

```
            IF returns + payments > 0 THEN
                RAISE EXCEPTION
                    '0038 cannot hold the mark «під час збою» on returns and payments: '
                    '% returns and % payments carry it. Keep this revision.', returns, payments;
            END IF;
        END $$;
        ]
(Background on this error at: https://sqlalche.me/e/20/dbapi)
```

- held: refused by `0039` itself: «0038 cannot hold the mark «під час збою» on returns and payments…»

**The schema after it, and the stocktake's tables (0040)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num, (SELECT count(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_name LIKE 'stocktake%') FROM alembic_version;
SQL
```

```
0040_warehouse_stocktake|3
```

- held: and changes nothing: `0040`'s own step had run before `0039` refused; one transaction (`0040_warehouse_stocktake|3`)

# Part 2. The old release's page, open on Оксана's phone

Оксана opened the app: `['/assets/index-CpO6W6Sr.js']`, the page `7d6835db` serves.

- held: with no network, Оксана's sale (Лоран шоколад L, 1 500 готівкою) is kept on the phone: «Незавершений продаж»; the phone holds it

**Sales, returns and debt payments (all, an outage's paper, the first days')** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|5|0|0
returns|1|1|0
payments|1|0|0
```

# Part 3. A new version, `7d6835db` → `68312e02`, with Оксана's page left open

**A new version (server runbook), the block whole** — held (exit 0, 9.9 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka checkout 68312e02
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
68312e02
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `68312e02` on schema `0041_first_days_mark`

- held: a phone that opens the app now gets the new page: `/assets/index-iXSVZTnJ.js`

- held: Оксана's page left open is still the old one

**The ledger after Оксана's phone came back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|6|0|0
returns|1|1|0
payments|1|0|0
```

- held: Оксана's phone back on the network: the kept sale is sent to the new server once (['POST /api/v1/sales 201']) and recorded, «Продаж підтверджено»; the phone keeps nothing

- held: the old page's paper mode shows the old texts: no question which paper; `- paragraph: Продаж позначать «продано під час збою». Він увійде в сьогоднішні продажі й у касу до наступного закриття.`

**The ledger after Оксана's paper sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|7|1|0
returns|1|1|0
payments|1|0|0
```

- held: it sends an outage's mark as it always did: the paper sale (Лоран бежевий M, 1 900, yesterday 18:00) is taken, an outage's, not «з паперу»

**The ledger after Оксана's paper return** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|7|1|0
returns|2|2|0
payments|1|0|0
```

- held: and a return typed from paper (the 2 300 sale, yesterday 17:30): an outage's, not «з паперу»

- held: reopened, Оксана's phone runs the new page: `['/assets/index-iXSVZTnJ.js']`

# Part 4. The first days' paper on the new page

- held: its paper switch asks which paper it is: «Перші дні, до затвердження залишків» or «Сервер не відповідав»

- held: a first days' sale (Лоран бежевий S, 1 800): «Продано з паперу · за папером 01.12, 15:30»

- held: a first days' return (Марсель 48): «Повернено з паперу · за папером 01.12, 16:00»

- DID NOT HOLD: a first days' payment (Ірина, 200): «Внесок 200,00 грн з паперу записано…»

> **Finding:** a first days' payment (Ірина, 200): «Внесок 200,00 грн з паперу записано…»


**The ledger after the first days' sale, return and payment** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|8|1|1
returns|3|2|1
payments|2|0|1
```

- held: each taken, each «з паперу» (2026-12-01)

- held: Ірина owes 1 300 (1300.00)

Pages of the new version left open, each keeping a first days' operation:

- held: kept on the phone: Дарина's sale, never recorded (no network)

- held: kept on the phone: the owner's payment, recorded, its answer lost

- held: kept on the phone: Оксана's return, never recorded (no network)

**The ledger with the three kept** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|8|1|1
returns|3|2|1
payments|3|0|2
```

- held: the server recorded the payment (201); the sale and the return it never saw

- held: Ірина owes 1 000 (1000.00)

**The first days' sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM sale WHERE outage_first_days ORDER BY created_at LIMIT 1;
SQL
```

```
ed49cb12-855f-4390-af54-d8a359e30317
```

# Part 5. Going back, 1: the code alone, to `7d6835db`

**Going back, 1 (server runbook): the previous commit, the release, the build, `up -d`, the readiness check** — held (exit 0, 6.3 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka checkout 7d6835db
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
7d6835db
0040_warehouse_stocktake.py
0041_first_days_mark
```

- held: the old code runs (`7d6835db`) on the schema left at `0041_first_days_mark`

- held: the old code reads the first days' sale as an outage's, «продано під час збою»: {'sold_by_user_id': None, 'sold_by': None, 'sold_at': '2026-12-01T13:30:00Z'}

- held: the page left open resends Дарина's sale, never recorded (no network): refused before the lookup (['POST /api/v1/sales 422']), still kept: `- alert: "Продаж ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі він не запишеться."`

- held: the page left open resends the owner's payment, recorded, its answer lost: refused before the lookup (['POST /api/v1/credits/8cb2076c-7d65-44e5-b789-9bcee260fa28/payments 422']), still kept: `- alert: "Внесок ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі він не запишеться."`

- held: the page left open resends Оксана's return, never recorded (no network): refused before the lookup (['POST /api/v1/sales/f8485918-6ba4-4b27-a755-29e5326e58db/refunds 422']), still kept: `- alert: "Повернення ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі воно не запишеться."`

**The ledger on the old code** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|8|1|1
returns|3|2|1
payments|3|0|2
```

- held: nothing recorded: the ledger as before going back

- held: daryna, reopened on the old build as going back asks: `- alert: Не вдалося прочитати збережений продаж. Не очищайте дані застосунку; зверніться до менеджера.`; selling stopped; its kept operation still on the phone

- held: owner, reopened on the old build as going back asks: `- alert: Не вдалося прочитати збережений внесок. Не очищайте дані застосунку; зверніться до менеджера.`; selling stopped; its kept operation still on the phone

- held: oksana, reopened on the old build as going back asks: `- alert: Не вдалося прочитати збережене повернення. Не очищайте дані застосунку; зверніться до менеджера.`; selling stopped; its kept operation still on the phone

- held: Ніна, who keeps nothing, sells on the old code; its paper mode knows only the outage's mark

**The ledger after Ніна's sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|9|1|1
returns|3|2|1
payments|3|0|2
```

- held: Ніна's sale recorded, nothing else

# Part 6. Fixed forward

**Fixed forward: the block whole** — held (exit 0, 9.6 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka checkout 68312e02
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
68312e02
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `68312e02` again; nothing to migrate

- held: daryna, reopened: «Продаж записано один раз», «Продано з паперу…»; the phone keeps nothing (['POST /api/v1/sales 201'])

- held: owner, reopened: «Внесок записано один раз», «Внесок з паперу 300,00 грн…»; the phone keeps nothing (['POST /api/v1/credits/8cb2076c-7d65-44e5-b789-9bcee260fa28/payments 201'])

- held: oksana, reopened: «Повернення записано один раз», «Повернено з паперу…»; the phone keeps nothing (['POST /api/v1/sales/f8485918-6ba4-4b27-a755-29e5326e58db/refunds 201'])

**The ledger, fixed forward** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|10|1|2
returns|4|2|2
payments|3|0|2
```

- held: Дарина's sale and Оксана's return recorded now, «з паперу»; the owner's payment not again

- held: Ірина owes 1 000, the payment counted once (1000.00)

The pages' console errors: {'oksana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 422 ()'], 'daryna': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 422 ()'], 'owner': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 422 ()'], 'nina': []}

**Removed** — ran (exit 0, 1.1 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-edge-check-caddy-1 Stopped 
 Container birka-edge-check-caddy-1 Removing 
 Container birka-edge-check-caddy-1 Removed 
 Container birka-edge-check-api-1 Stopping 
 Container birka-edge-check-web-1 Stopping 
 Container birka-edge-check-web-1 Stopped 
 Container birka-edge-check-web-1 Removing 
 Container birka-edge-check-web-1 Removed 
 Container birka-edge-check-backup-watch-1 Stopped 
 Container birka-edge-check-backup-watch-1 Removing 
 Container birka-edge-check-backup-watch-1 Removed 
 Container birka-edge-check-api-1 Stopped 
 Container birka-edge-check-api-1 Removing 
 Container birka-edge-check-api-1 Removed 
 Container birka-edge-check-db-1 Stopping 
 Container birka-edge-check-db-1 Stopped 
 Container birka-edge-check-db-1 Removing 
 Container birka-edge-check-db-1 Removed 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_web_dist Removing 
 Network birka-edge-check_edge Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

**The kept images built at main again** — ran (exit 0, 1.5 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka checkout -q 68312e02
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-phone-1204/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
```

```
#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built
```

## Findings

- a first days' payment (Ірина, 200): «Внесок 200,00 грн з паперу записано…»
