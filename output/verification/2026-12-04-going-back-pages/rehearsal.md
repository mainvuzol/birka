# Rehearsal: going back by the downgrade and whole, and a session's end, with pages left open

From `7d6835db` (main on 2026-10-16, schema `0040_warehouse_stocktake`) to main at `385188b4` (`0041_first_days_mark`) and back; started 2026-12-04 22:59:15 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own storage.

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

**Install steps 3, 4 and 8's directory, at `7d6835db`** — held (exit 0, 12.8 s)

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
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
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

**Install steps 6 and 7: the owner, the places, three sellers** — held (exit 0, 3.1 s)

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
Container birka-edge-check-api-run-3bbc53f5f032 Creating 
 Container birka-edge-check-api-run-3bbc53f5f032 Created 
seed complete for organization 252b5220-e5c5-4060-a5eb-0165a05ec558
 Container birka-edge-check-api-run-c73696dfcae5 Creating 
 Container birka-edge-check-api-run-c73696dfcae5 Created 
2026-12-04 20:59:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=c9a2f0f2-5515-4cd1-8e7f-fa72c6d3eb06 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-c67668df6fac Creating 
 Container birka-edge-check-api-run-c67668df6fac Created 
2026-12-04 20:59:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=e69fce82-949c-4530-8952-3c1fd565026e role=SELLER
granted: 700000406 is SELLER in MAIN
 Container birka-edge-check-api-run-fdd62a408f46 Creating 
 Container birka-edge-check-api-run-fdd62a408f46 Created 
2026-12-04 20:59:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=1cbc44d6-e50c-48e0-8e4b-cfdba425756b role=SELLER
granted: 700000407 is SELLER in MAIN
```

Used at the old release: an opening list of 7 approved; deliveries; two cash sales. On hand: {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 10, 'Лоран бежевий бежевий L': 1, 'Лоран бежевий бежевий XL': 11, 'Лоран шоколад шоколад M': 14, 'Лоран шоколад шоколад L': 20}

# Part 2. A new version, `7d6835db` → `385188b4`; the pages opened

**A new version (server runbook), the block whole** — held (exit 0, 10.0 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka checkout 385188b4
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Starting 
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
385188b4
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `385188b4` on schema `0041_first_days_mark`

Оксана, Дарина and Ніна opened the app: the new page, `/assets/index-BmytgMIQ.js`.

- held: Ніна sells on it (Лоран бежевий XL, 2 000)

**Sales, returns and debt payments (all, an outage's paper, the first days')** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|3|0|0
returns|0|0|0
payments|0|0|0
```

# Part 3. Going back, 2: the downgrade, with the pages left open

- held: with no network, Оксана's phone keeps a sale it never sent (Лоран шоколад L, 1 500): «Продаж ще не підтверджено»

- held: Дарина's sale (Лоран шоколад M, 2 100) recorded, its answer lost on the way back (201); the phone keeps it, then loses its network

**The ledger before going back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|4|0|0
returns|0|0|0
payments|0|0|0
```

- held: the server has Дарина's sale, not Оксана's

**Going back, 2 (server runbook), the block whole** — held (exit 0, 9.3 s)

```sh
docker compose --profile ops run --rm ops       # a backup first
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0040_warehouse_stocktake   # if this refuses, stop here
git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka checkout 7d6835db
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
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

- held: its first line took a backup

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

- held: the old code runs (`7d6835db`) on schema `0040_warehouse_stocktake`

**The ledger on the old code** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|4|0|0
returns|0|0|0
payments|0|0|0
```

- held: nothing lost by the downgrade

- held: a phone that opens the app now gets the old page: `/assets/index-CpO6W6Sr.js`

Оксана's page left open, back on the network: ['POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']

Дарина's page left open, back on the network: ['POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']

**The ledger after the two phones came back** — held (exit 0, 0.1 s)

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
returns|0|0|0
payments|0|0|0
```

- held: the pages left open resend both to the old code: Оксана's recorded now, Дарина's answered as recorded, not again; neither phone keeps anything

**The ledger after Ніна's sale on the page left open** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|6|0|0
returns|0|0|0
payments|0|0|0
```

- held: Ніна's page left open sells on the old code (Лоран бежевий M, 1 900): ['POST /api/v1/sales 201']

- held: and keeps a first days' sale typed with no network (Лоран бежевий M, 1 800)

**The ledger after Ніна's first days' sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|6|0|0
returns|0|0|0
payments|0|0|0
```

- held: back on the network, the old code refuses it (['POST /api/v1/sales failed (net::ERR_INTERNET_DISCONNECTED)', 'POST /api/v1/sales 422']), nothing recorded, the phone still keeps it; it says ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: "Продаж ще не підтверджено: сервер не прийняв запит. Перевірте результат ще раз — двічі він не запишеться."']

- held: Оксана, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

- held: Дарина, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

Ніна's page stays open, its first days' sale kept, the phone off the network until the update is done: reopened on the old build the sale could not be read (the phone rehearsal); it waits for the upgrade.

# Part 4. Forward again, `7d6835db` → `385188b4`, the pages left open

**Forward again: a new version, the block whole** — held (exit 0, 9.7 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka checkout 385188b4
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka rev-parse --short HEAD)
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

- held: the update's first line took a backup: ['birka-20261204T210019Z']

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
385188b4
0041_first_days_mark.py
0041_first_days_mark
```

- held: the backup names `0040_warehouse_stocktake`; the API runs `385188b4` on `0041_first_days_mark`

**The ledger the backup holds, read just after the update** — held (exit 0, 0.1 s)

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
returns|0|0|0
payments|0|0|0
```

Ніна's page back on the network: nothing sent by itself in 45 s, the sale refused once before; Ніна taps «Перевірити результат продажу», as its alert asks.

**The ledger after Ніна's page came back** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|7|0|1
returns|0|0|0
payments|0|0|0
```

- held: Ніна's page left open sends its first days' sale to the new code: recorded once, «з паперу» (['POST /api/v1/sales 201']); it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']

**The ledger after Оксана's old page sold** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|8|0|1
returns|0|0|0
payments|0|0|0
```

- held: Оксана's old page left open sells on the new code (Лоран шоколад L, 1 600)

Оксана, Дарина and Ніна reopen: the new page.

# Part 5. Going back, 2, asked once a «з паперу» sale exists

**The ledger before the downgrade is asked** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|8|0|1
returns|0|0|0
payments|0|0|0
```

**Going back, 2, asked again** — ran (exit 1, 3.0 s)

```sh
docker compose --profile ops run --rm ops       # a backup first
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0040_warehouse_stocktake   # if this refuses, stop here
git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka checkout 7d6835db
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
            SELECT (SELECT count(*) FROM sale WHERE outage_first_days)
                 + (SELECT count(*) FROM refund WHERE outage_first_days)
                 + (SELECT count(*) FROM credit_entry WHERE outage_first_days)
            INTO marked;
            IF marked > 0 THEN
                RAISE EXCEPTION
                    '0040 cannot hold the mark «з паперу»: % rows carry it. '
                    'Keep this revision.', marked;
            END IF;
        END $$;
        ]
(Background on this error at: https://sqlalche.me/e/20/dbapi)
```

- held: refused by `0041`: «0040 cannot hold the mark «з паперу»: 1 rows carry it. Keep this revision.»

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
385188b4
0041_first_days_mark.py
0041_first_days_mark
```

- held: nothing changed; the new code runs

**The ledger after Оксана's sale** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|9|0|1
returns|0|0|0
payments|0|0|0
```

- held: the pages left open sell on: Оксана's sale recorded (Лоран шоколад L, 1 700)

# Part 6. Going back, 3: everything, from the backup the last update took, the pages left open

- held: Оксана's phone keeps a sale never sent; Дарина's a sale recorded, its answer lost; Ніна's sale is answered, recorded, and kept nowhere

**The ledger being left** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|11|0|1
returns|0|0|0
payments|0|0|0
```

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-goback-pages-1204/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
4 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds the backup the update took: birka-20261204T210019Z

- held: restoring for real's steps 1-2: opened with the owner's key; its SHA-256 equals `archive_sha256`

**Restoring's step 7, its first query, while the database being left can be read** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-04 21:00:19+00'
ORDER BY created_at;
SQL
```

```

```

- held: no customer erased on request since the backup

**Going back, 3, on the same server (server runbook), the block** — held (exit 0, 15.8 s)

```sh
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka checkout 7d6835db   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
docker compose rm -sf db && docker volume rm birka-edge-check_db_data   # birka_db_data on a server
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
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
0040_warehouse_stocktake
```

- held: the API runs `7d6835db` on schema `0040_warehouse_stocktake`

**The ledger restored** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|6|0|0
returns|0|0|0
payments|0|0|0
```

- held: the ledger is the backup's: lost since it, {'sales': (5, 0, 1), 'returns': (0, 0, 0), 'payments': (0, 0, 0)} (all, an outage's paper, the first days'): Ніна's first days' sale, Оксана's two old- and new-page sales, Дарина's sale whose answer was lost, Ніна's last sale

Ніна's page left open reads the restored server: ['GET /api/v1/stock-locations 200', 'GET /api/v1/catalog/stock-options 200']; it says ['- heading "Продаж записано" [level=1]', '- status: Сьогодні ви продали 4 шт.']

Оксана's page left open reads the restored server: ['GET /api/v1/ready failed (net::ERR_INTERNET_DISCONNECTED)', 'GET /api/v1/stock-locations failed (net::ERR_INTERNET_DISCONNECTED)', 'GET /api/v1/catalog/stock-options failed (net::ERR_INTERNET_DISCONNECTED)']; it says ['- status "Сервер не відповідає":', '- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert:', '- alert:']

- held: the sessions hold across the restore: no session is stored on the server, and the secret is the .env's

Оксана's page left open, back on the network: ['POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']

Дарина's page left open, back on the network: ['POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']

**The ledger after the two phones came back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|8|0|0
returns|0|0|0
payments|0|0|0
```

- held: both kept sales sent to the restored server and recorded: Оксана's for the first time, Дарина's again, the restore having taken the first; neither phone keeps anything

Ніна's last sale, answered before going back, is gone with the rest since the backup; the page kept nothing that could send it again.

- held: reopened, the old page; Ніна sells on it

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Part 7. Fixed forward; then pages left open past their session

**Fixed forward: a new version, the block whole** — held (exit 0, 9.6 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka checkout 385188b4
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka rev-parse --short HEAD)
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
385188b4
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `385188b4` on `0041_first_days_mark`

The rehearsal's own Compose file now ends with:

```yaml
  api:
    environment:
      BIRKA_SESSION_TTL_SECONDS: "180"
```

**The rehearsal's own Compose file gives the API a session of 180 s, standing in for 12 hours** — held (exit 0, 3.4 s)

```sh
docker compose up -d
docker compose exec -T api printenv BIRKA_SESSION_TTL_SECONDS
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-web-1 Exited 
180
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

- held: Оксана's phone keeps a sale never sent, Дарина's a sale recorded whose answer was lost; Ніна keeps nothing, at the till

**The ledger before the sessions end** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|10|0|0
returns|0|0|0
payments|0|0|0
```

The pages left open 192 s more, past the sessions' 180 s.

Оксана's page back on the network: ['POST /api/v1/sales 401']; it says ['- heading "Вхід через Telegram" [level=1]', '- alert: Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.']

Дарина's page back on the network: ['POST /api/v1/sales 401']; it says ['- heading "Вхід через Telegram" [level=1]', '- alert: Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.']

Ніна sells on the page left open: ['POST /api/v1/sales 401']; it says ['- heading "Вхід через Telegram" [level=1]', '- alert: Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.']; keeps True

- held: Оксана's page: the session over (['GET /api/v1/cash/drawer 401', 'GET /api/v1/stock-locations 401']); «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.»; the sale still kept

- held: Дарина's page: the session over (['GET /api/v1/catalog/stock-options 401', 'GET /api/v1/stock-locations 401']); «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.»; the sale still kept

- held: Ніна's page: the session over (['POST /api/v1/sales 401']); «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті.» Незавершене збережено.» — the sale kept

**The ledger after the sessions ended** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|10|0|0
returns|0|0|0
payments|0|0|0
```

- held: no page signs in again with its old launch data, and nothing is recorded

Оксана, reopened from the bot: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']; keeps False

- held: Оксана, reopened: «Продаж записано один раз»; the phone keeps nothing

Дарина, reopened from the bot: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']; keeps False

- held: Дарина, reopened: «Продаж записано один раз»; the phone keeps nothing

Ніна, reopened from the bot: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']; keeps False

- held: Ніна, reopened: «Продаж записано один раз»; the phone keeps nothing

**The ledger, reopened** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|12|0|0
returns|0|0|0
payments|0|0|0
```

- held: Оксана's sale recorded once now, and Ніна's; Дарина's not again (2 new)

The pages' console errors: {'oksana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()'], 'daryna': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()', 'Failed to load resource: the server responded with a status of 401 ()'], 'nina': ['Failed to load resource: the server responded with a status of 422 ()', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 422 ()', 'Failed to load resource: the server responded with a status of 401 ()'], 'owner': []}

**Removed** — ran (exit 0, 1.3 s)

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
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Network birka-edge-check_edge Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_db_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Network birka-edge-check_default Removed 
 Network birka-edge-check_edge Removed
```

**The kept images built at main again** — ran (exit 0, 2.3 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka checkout -q 385188b4
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-goback-pages-1204/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
```

```
#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built
```

## Findings

None.
