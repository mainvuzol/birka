# Rehearsal: returns, debt payments and counts kept on phones while the server goes back; a store archived while phones keep operations there

From `7d6835db` (main on 2026-10-16, schema `0040_warehouse_stocktake`) to main at `3a45e9a2` (`0041_first_days_mark`) and back; started 2026-12-05 01:34:02 EET. Compose project `birka-edge-check`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.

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

**Install steps 3, 4 and 8's directory, at `7d6835db`** — held (exit 0, 14.1 s)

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

**Install steps 6 and 7: the owner, the places; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, its manager; Тетяна, a seller of SECOND alone; Марко, a seller of both** — held (exit 0, 6.9 s)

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
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000431 --store MAIN --role SELLER --name "Віра"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 --store MAIN --role MANAGER --name "Лариса"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000433 --store SECOND --role SELLER --name "Тетяна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000434 --store MAIN --role SELLER --name "Марко"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000434 --store SECOND --role SELLER

```

```
2026-12-04 23:34:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=1b586851-f9b9-4155-b7d9-b993408ff515 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-eb06ec1d289a Creating 
 Container birka-edge-check-api-run-eb06ec1d289a Created 
2026-12-04 23:34:19 [info     ] people.granted                 [app.modules.identity.people] membership_id=62d2f05c-358e-474b-b7cd-c77d892d2f4b role=SELLER
granted: 700000406 is SELLER in MAIN
 Container birka-edge-check-api-run-1ce42fe0148a Creating 
 Container birka-edge-check-api-run-1ce42fe0148a Created 
2026-12-04 23:34:20 [info     ] people.granted                 [app.modules.identity.people] membership_id=306512fa-32f4-4bd6-bcb3-4638d5701ad8 role=SELLER
granted: 700000407 is SELLER in MAIN
 Container birka-edge-check-api-run-4e2701d075ba Creating 
 Container birka-edge-check-api-run-4e2701d075ba Created 
2026-12-04 23:34:21 [info     ] people.granted                 [app.modules.identity.people] membership_id=9962ff67-cda0-4b10-a726-afee93453c66 role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-edge-check-api-run-dbb576086a17 Creating 
 Container birka-edge-check-api-run-dbb576086a17 Created 
2026-12-04 23:34:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=1ef832c4-82dd-4e65-8fe0-8deb26de571b role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-edge-check-api-run-5f69d10b184c Creating 
 Container birka-edge-check-api-run-5f69d10b184c Created 
2026-12-04 23:34:22 [info     ] people.granted                 [app.modules.identity.people] membership_id=04a241f5-7ffb-4daa-854e-8edba8083e42 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-edge-check-api-run-839819e9ac82 Creating 
 Container birka-edge-check-api-run-839819e9ac82 Created 
2026-12-04 23:34:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=57693f47-fdad-411c-85a6-613cb1a72a5c role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-edge-check-api-run-70fa757ef422 Creating 
 Container birka-edge-check-api-run-70fa757ef422 Created 
2026-12-04 23:34:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=0114d99b-4c12-48de-ab80-b6f5d8375c7e role=SELLER
granted: 700000434 is SELLER in SECOND
```

Used at the old release, through the API: an opening list of 7 approved; deliveries; two cash sales (Лоран бежевий XL 2 000, Лоран шоколад M 2 300); Ірина Винна owes 1500.00 of 2 000 for Лоран бежевий L. On hand: {'Лоран бежевий бежевий S': 7, 'Лоран бежевий бежевий M': 10, 'Лоран бежевий бежевий L': 6, 'Лоран бежевий бежевий XL': 11, 'Лоран шоколад шоколад M': 14, 'Лоран шоколад шоколад L': 20, 'Марсель чорний чорний 48': 4, 'Марсель чорний чорний 50': 4, 'Марсель чорний чорний 52': 4}

# Part 2. A new version, `7d6835db` → `3a45e9a2`; the pages opened

**A new version (server runbook), the block whole** — held (exit 0, 14.3 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka checkout 3a45e9a2
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka rev-parse --short HEAD)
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

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
3a45e9a2
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `3a45e9a2` on schema `0041_first_days_mark`

Оксана, Дарина and Лариса opened the app: the new page, `/assets/index-DByoh-CC.js`.

# Part 3. Going back, 2: the downgrade, with a return, a payment and a count kept

- held: with no network, Оксана's phone keeps a return it never sent (Лоран бежевий XL, 2 000): «Повернення ще не підтверджено»

- held: Дарина's payment (Ірина, 300) recorded, its answer lost (201); the phone keeps it, then loses its network; Ірина owes 1 200

- held: Лариса starts a stocktake; with no network, a count of Лоран шоколад L (19 of 20) kept: «Підрахунок ще не підтверджено»

**The open stocktake** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stocktake WHERE finished_at IS NULL;
SQL
```

```
9364c952-dc56-4c76-be1c-fd6cf2734be2
```

**The ledger before going back (sales, returns, payments: all, outage, first days')** — held (exit 0, 0.1 s)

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
payments|2|0|0
```

**Counts recorded** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
0
```

- held: the server has the payment, not the return nor the count

**Going back, 2 (server runbook), the block whole** — held (exit 0, 9.5 s)

```sh
docker compose --profile ops run --rm ops       # a backup first
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0040_warehouse_stocktake   # if this refuses, stop here
git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka checkout 7d6835db
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka rev-parse --short HEAD)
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
0040_warehouse_stocktake
```

- held: its first line took a backup; the old code runs (`7d6835db`) on schema `0040_warehouse_stocktake`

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
sales|3|0|0
returns|0|0|0
payments|2|0|0
```

- held: nothing lost by the downgrade

Оксана's page left open, back on the network: ['POST /api/v1/sales/caa26b0c-9c45-4c1a-ae3a-b04956af5bc6/refunds 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Повернення записано один раз" [level=3]', '- heading "Сьогодні" [level=3]']; keeps []

Дарина's page left open, back on the network: ['POST /api/v1/credits/82bfbb0c-4477-422b-b389-6970eadcb222/payments 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Внесок записано один раз" [level=3]']; keeps []

Лариса's page left open, back on the network: ['POST /api/v1/stocktakes/9364c952-dc56-4c76-be1c-fd6cf2734be2/counts 201']; it says ['- heading "Інвентаризація · «Спільний склад»" [level=1]', '- status:', '- heading "Підрахунок записано один раз" [level=3]']; keeps []

**The ledger after the three came back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|3|0|0
returns|1|0|0
payments|2|0|0
```

**Counts recorded** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
1
```

- held: the pages left open resend all three to the old code: the return recorded, the payment answered as recorded and not again (Ірина still owes 1 200), the count recorded; none kept

- held: the count applied: Лоран шоколад L holds 19

Лариса's stocktake finished through the API (its page left open is the new version's).

- held: Оксана, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

- held: Дарина, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

- held: Лариса, reopened as going back asks: the old page, `['/assets/index-CpO6W6Sr.js']`

# Part 4. Forward again, `7d6835db` → `3a45e9a2`

**Forward again: a new version, the block whole** — held (exit 0, 9.7 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka checkout 3a45e9a2
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka rev-parse --short HEAD)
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

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
3a45e9a2
0041_first_days_mark.py
0041_first_days_mark
```

- held: the update's first line took a backup (['birka-20261204T233510Z']); the API runs `3a45e9a2` on `0041_first_days_mark`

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
sales|3|0|0
returns|1|0|0
payments|2|0|0
```

**Counts the backup holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
1
```

Оксана, Дарина, Ніна, Віра and Лариса open the app: the new page.

# Part 5. Going back, 3: everything, from the backup the update took, with kept work

- held: after the backup, Ніна sells Лоран бежевий S (1 800)

After the backup, through the API: Марта Пізня owes 1500.00 of 2 100 for Лоран шоколад L.

**The open stocktake** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id FROM stocktake WHERE finished_at IS NULL;
SQL
```

```
19e7be4c-2722-45de-b25d-3187aa08196c
```

After the backup, Лариса starts another stocktake on the page (19e7be4c).

- held: kept on the phones: Оксана's return of Лоран шоколад M (sold before the backup) recorded, its answer lost; Дарина's payment of 200 on Ірина's debt (before the backup) never sent; Ніна's return of the Лоран бежевий S sold after the backup, never sent; Віра's payment of 500 on Марта's debt (after the backup) recorded, its answer lost; Лариса's count of Лоран бежевий M (7 of 8) in the stocktake started after the backup, recorded, its answer lost: [('Оксана', ['return-pending']), ('Дарина', ['credit-pending']), ('Ніна', ['return-pending']), ('Віра', ['credit-pending']), ('Лариса', ['stocktake-count-pending'])]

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
sales|5|0|0
returns|2|0|0
payments|4|0|0
```

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-kept-work-1205/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
3 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds the backup the update took: birka-20261204T233510Z

- held: restoring for real's steps 1-2: opened with the owner's key; its SHA-256 equals `archive_sha256`

**Restoring's step 7, its first query, while the database being left can be read** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-04 23:35:10+00'
ORDER BY created_at;
SQL
```

```

```

**Restoring's step 8, its query, the same** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-04 23:35:10+00'
ORDER BY a.created_at;
SQL
```

```

```

- held: nobody erased and no access changed since the backup

**Going back, 3, on the same server (server runbook), the block** — held (exit 0, 15.5 s)

```sh
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka checkout 7d6835db   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka rev-parse --short HEAD)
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
sales|3|0|0
returns|1|0|0
payments|2|0|0
```

**Counts restored** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake_count;
SQL
```

```
1
```

- held: the backup's: lost since it, {'sales': (2, 0, 0), 'returns': (1, 0, 0), 'payments': (2, 0, 0)} (all, an outage's paper, the first days'); the stocktake started since and its count are gone; Ірина owes 1 200

**Марта's debt** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM customer_credit WHERE id = '6dbb134a-7db5-4c36-8f75-32f4dc2c628f';
SQL
```

```
0
```

**The stocktake started after the backup** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT count(*) FROM stocktake WHERE id = '19e7be4c-2722-45de-b25d-3187aa08196c';
SQL
```

```
0
```

- held: what was made after the backup is gone: {"Марта's debt": '0', 'the second stocktake': '0'}

Оксана's page left open, back on the network: ['POST /api/v1/sales/604f3227-43a1-44d0-b8a1-f5711eeae0c5/refunds 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Повернення записано один раз" [level=3]', '- heading "Сьогодні" [level=3]']; keeps []

Дарина's page left open, back on the network: ['POST /api/v1/credits/82bfbb0c-4477-422b-b389-6970eadcb222/payments 201']; it says ['- heading "Продаж" [level=1]', '- status:', '- heading "Внесок записано один раз" [level=3]']; keeps []

Ніна's page left open, back on the network: ['POST /api/v1/sales/46e83f76-5557-4669-977d-e5f3cd4befb7/refunds 404']; it says ['- heading "Повернення" [level=1]', '- heading "Повернення ще не підтверджено" [level=3]', '- alert: "Повернення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться."', '- heading "Лоран бежевий бежевий · S" [level=3]', '- status: "Цілі: 1"', '- status: "Пошкоджені: 0"']; keeps ['return-pending']

Віра's page left open, back on the network: ['POST /api/v1/credits/6dbb134a-7db5-4c36-8f75-32f4dc2c628f/payments 404']; it says ['- heading "Лоран шоколад шоколад × 1" [level=1]', '- heading "Внесок ще не підтверджено" [level=3]', '- alert: "Внесок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться."']; keeps ['credit-pending']

Лариса's page left open, back on the network: ['POST /api/v1/stocktakes/19e7be4c-2722-45de-b25d-3187aa08196c/counts 404']; it says ['- heading "Інвентаризація · «Спільний склад»" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться."', '- alert:']; keeps ['stocktake-count-pending']

**The ledger after the phones came back** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND true), count(*) FILTER (WHERE false) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|3|0|0
returns|2|0|0
payments|3|0|0
```

- held: of what the backup holds: Оксана's return recorded again, the restore having taken it; Дарина's payment recorded, Ірина owes 1 000; neither phone keeps anything

Of what was made after the backup, still kept: ['Віра', 'Лариса', 'Ніна'].

Ніна presses «Перевірити результат повернення» three times: ['POST /api/v1/sales/46e83f76-5557-4669-977d-e5f3cd4befb7/refunds 404'] → «- heading "Повернення" [level=1] | - heading "Повернення ще не підтверджено" [level=3] | - alert: "Повернення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться." | - heading "Лоран бежевий бежевий · S" [level=3] | - status: "Цілі: 1" | - status: "Пошкоджені: 0"»; ['POST /api/v1/sales/46e83f76-5557-4669-977d-e5f3cd4befb7/refunds 404'] → «- heading "Повернення" [level=1] | - heading "Повернення ще не підтверджено" [level=3] | - alert: "Повернення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - heading "Лоран бежевий бежевий · S" [level=3] | - status: "Цілі: 1" | - status: "Пошкоджені: 0"»; ['POST /api/v1/sales/46e83f76-5557-4669-977d-e5f3cd4befb7/refunds 404'] → «- heading "Повернення" [level=1] | - heading "Повернення ще не підтверджено" [level=3] | - alert: "Повернення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - heading "Лоран бежевий бежевий · S" [level=3] | - status: "Цілі: 1" | - status: "Пошкоджені: 0"»

Ніна, reopened from the bot: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales/46e83f76-5557-4669-977d-e5f3cd4befb7/refunds 404']; it says «- heading "Магазин на Ринку · Ніна" [level=1] | - heading "Незавершене повернення" [level=3] | - alert: Не вдалося виконати операцію. Спробуйте ще раз. | - heading "Повернення" [level=2]»; the menu is there; keeps ['return-pending']

Віра presses «Перевірити результат внеску» three times: ['POST /api/v1/credits/6dbb134a-7db5-4c36-8f75-32f4dc2c628f/payments 404'] → «- heading "Лоран шоколад шоколад × 1" [level=1] | - heading "Внесок ще не підтверджено" [level=3] | - alert: "Внесок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться."»; ['POST /api/v1/credits/6dbb134a-7db5-4c36-8f75-32f4dc2c628f/payments 404'] → «- heading "Лоран шоколад шоколад × 1" [level=1] | - heading "Внесок ще не підтверджено" [level=3] | - alert: "Внесок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."»; ['POST /api/v1/credits/6dbb134a-7db5-4c36-8f75-32f4dc2c628f/payments 404'] → «- heading "Лоран шоколад шоколад × 1" [level=1] | - heading "Внесок ще не підтверджено" [level=3] | - alert: "Внесок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."»

Віра, reopened from the bot: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/credits/6dbb134a-7db5-4c36-8f75-32f4dc2c628f/payments 404']; it says «- heading "Магазин на Ринку · Віра" [level=1] | - heading "Незавершений внесок" [level=3] | - alert: Не вдалося виконати операцію. Спробуйте ще раз. | - heading "Борги" [level=2]»; the menu is there; keeps ['credit-pending']

Лариса presses «Перевірити результат підрахунку» three times: ['POST /api/v1/stocktakes/19e7be4c-2722-45de-b25d-3187aa08196c/counts 404'] → «- heading "Інвентаризація · «Спільний склад»" [level=1] | - heading "Підрахунок ще не підтверджено" [level=3] | - alert: "Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться." | - alert:»; ['POST /api/v1/stocktakes/19e7be4c-2722-45de-b25d-3187aa08196c/counts 404'] → «- heading "Інвентаризація · «Спільний склад»" [level=1] | - heading "Підрахунок ще не підтверджено" [level=3] | - alert: "Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - alert:»; ['POST /api/v1/stocktakes/19e7be4c-2722-45de-b25d-3187aa08196c/counts 404'] → «- heading "Інвентаризація · «Спільний склад»" [level=1] | - heading "Підрахунок ще не підтверджено" [level=3] | - alert: "Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - alert:»

Лариса, reopened from the bot: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/stocktakes/19e7be4c-2722-45de-b25d-3187aa08196c/counts 404']; it says «- heading "Магазин на Ринку · Лариса" [level=1] | - heading "Незавершений підрахунок" [level=3] | - alert: Не вдалося виконати операцію. Спробуйте ще раз. | - heading "Залишки" [level=2]»; the menu is there; keeps ['stocktake-count-pending']

Ніна's till: nina click: locator.click: Timeout 15000ms exceeded.
Call log:
  - waiting for getByRole('navigation', { name: 'Розділи', exact: true }).getByRole('button', { name: 'Продаж', exact: true })
    - loca

Ніна, with the return kept, cannot open a sale at the till.

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Part 6. Fixed forward; what is still kept, resent to main

**Fixed forward: a new version, the block whole** — held (exit 0, 9.8 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka checkout 3a45e9a2
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka rev-parse --short HEAD)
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

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
3a45e9a2
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `3a45e9a2` on `0041_first_days_mark`

Ніна, reopened on main: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales/46e83f76-5557-4669-977d-e5f3cd4befb7/refunds 404']; it says ['- heading "Продаж" [level=1]', '- heading "Повернення ще не підтверджено" [level=3]', '- alert: "Повернення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."', '- heading "Сьогодні" [level=3]']; keeps ['return-pending']

Ніна presses «Перевірити результат повернення»: [(['POST /api/v1/sales/46e83f76-5557-4669-977d-e5f3cd4befb7/refunds 404'], '- heading "Продаж" [level=1] | - heading "Повернення ще не підтверджено" [level=3] | - alert: "Повернення ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі воно не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - heading "Сьогодні" [level=3]')]

Віра, reopened on main: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/credits/6dbb134a-7db5-4c36-8f75-32f4dc2c628f/payments 404']; it says ['- heading "Продаж" [level=1]', '- heading "Внесок ще не підтверджено" [level=3]', '- alert: "Внесок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."']; keeps ['credit-pending']

Віра presses «Перевірити результат внеску»: [(['POST /api/v1/credits/6dbb134a-7db5-4c36-8f75-32f4dc2c628f/payments 404'], '- heading "Продаж" [level=1] | - heading "Внесок ще не підтверджено" [level=3] | - alert: "Внесок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."')]

Лариса, reopened on main: ['POST /api/v1/auth/telegram 200', 'POST /api/v1/stocktakes/19e7be4c-2722-45de-b25d-3187aa08196c/counts 404']; it says ['- heading "Інвентаризація" [level=1]', '- heading "Підрахунок ще не підтверджено" [level=3]', '- alert: "Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Зверніться до менеджера: нехай перевірить, чи записано."', '- heading "Попередні" [level=2]']; keeps ['stocktake-count-pending']

Лариса presses «Перевірити результат підрахунку»: [(['POST /api/v1/stocktakes/19e7be4c-2722-45de-b25d-3187aa08196c/counts 404'], '- heading "Інвентаризація" [level=1] | - heading "Підрахунок ще не підтверджено" [level=3] | - alert: "Підрахунок ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі він не запишеться. Зверніться до менеджера: нехай перевірить, чи записано." | - heading "Попередні" [level=2]')]

Still kept on main: ['Віра', 'Лариса', 'Ніна'].

# Part 7. «Магазин у ТЦ» archived while phones keep operations there

- held: Тетяна sells Марсель 48 at SECOND (2 400)

- held: with no network, Тетяна's phone keeps its return, never sent

- held: Марко sells Марсель 50 at SECOND (2 500): recorded, its answer lost (201); the phone keeps it, then loses its network

**The ledger before the archive** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|5|0|0
returns|2|0|0
payments|3|0|0
```

- held: the owner archives SECOND on «Магазини»: nothing in its own warehouses (it sells from the shared one), no open order

Тетяна's page back on the network: ['POST /api/v1/sales/d304be43-9c0b-49ff-afc4-68ebe8b7302d/refunds 403']; it says ['- heading "Повернення" [level=1]', '- heading "Повернення ще не підтверджено" [level=3]', '- alert: "Магазин закрито, він в архіві: операції в ньому не проводяться."', '- heading "Марсель чорний чорний · 48" [level=3]', '- status: "Цілі: 1"', '- status: "Пошкоджені: 0"']; keeps ['return-pending']

Марко's page back on the network: ['POST /api/v1/sales 403']; it says ['- heading "Продаж" [level=1]', '- heading "Продаж ще не підтверджено" [level=3]', '- alert: "Магазин закрито, він в архіві: операції в ньому не проводяться."', '- alert:', '- alert:']; keeps ['sale-pending']

**The ledger after the archive** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
\set ON_ERROR_STOP on
SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM sale
UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM refund
UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';
SQL
```

```
sales|5|0|0
returns|2|0|0
payments|3|0|0
```

- held: the store archived, both resends refused, nothing recorded; both phones keep theirs

Тетяна, reopened from the bot: ['POST /api/v1/auth/telegram 200']; it says ['- heading "Магазин закрито, в архіві з 05.12.2026" [level=1]', '- status: Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.']; the menu is not; keeps ['return-pending']

- held: Марко works in MAIN meanwhile (Марсель 52, 2 600); the phone still keeps SECOND's sale

- held: the owner opens SECOND again

**The ledger when it trades again** — held (exit 0, 0.1 s)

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
returns|2|0|0
payments|3|0|0
```

- held: Тетяна, reopened in SECOND: settled once (['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales/d304be43-9c0b-49ff-afc4-68ebe8b7302d/refunds 201']); ['- heading "Продаж" [level=1]', '- status:', '- heading "Повернення записано один раз" [level=3]', '- heading "Сьогодні" [level=3]']

- held: Марко, reopened in SECOND: settled once (['POST /api/v1/auth/telegram 200', 'POST /api/v1/sales 201']); ['- heading "Продаж" [level=1]', '- status:', '- heading "Продаж записано один раз" [level=3]']

**The ledger after both settled** — held (exit 0, 0.1 s)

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
returns|3|0|0
payments|3|0|0
```

- held: Тетяна's return recorded once; Марко's sale answered as recorded, not again

The pages' console errors: {'oksana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'daryna': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED'], 'nina': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()'], 'vira': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()'], 'larysa': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()', 'Failed to load resource: the server responded with a status of 404 ()'], 'owner': [], 'tetiana': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()'], 'marko': ['Failed to load resource: net::ERR_INTERNET_DISCONNECTED', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()', 'Failed to load resource: the server responded with a status of 403 ()']}

**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-edge-check-caddy-1 Stopped 
 Container birka-edge-check-caddy-1 Removing 
 Container birka-edge-check-caddy-1 Removed 
 Container birka-edge-check-web-1 Stopping 
 Container birka-edge-check-api-1 Stopping 
 Container birka-edge-check-web-1 Stopped 
 Container birka-edge-check-web-1 Removing 
 Container birka-edge-check-backup-watch-1 Stopped 
 Container birka-edge-check-backup-watch-1 Removing 
 Container birka-edge-check-web-1 Removed 
 Container birka-edge-check-backup-watch-1 Removed 
 Container birka-edge-check-api-1 Stopped 
 Container birka-edge-check-api-1 Removing 
 Container birka-edge-check-api-1 Removed 
 Container birka-edge-check-db-1 Stopping 
 Container birka-edge-check-db-1 Stopped 
 Container birka-edge-check-db-1 Removing 
 Container birka-edge-check-db-1 Removed 
 Network birka-edge-check_edge Removing 
 Network birka-edge-check_default Removing 
 Volume birka-edge-check_web_dist Removing 
 Volume birka-edge-check_caddy_data Removing 
 Volume birka-edge-check_caddy_config Removing 
 Volume birka-edge-check_db_data Removing 
 Volume birka-edge-check_web_dist Removed 
 Volume birka-edge-check_caddy_data Removed 
 Volume birka-edge-check_caddy_config Removed 
 Volume birka-edge-check_db_data Removed 
 Network birka-edge-check_edge Removed 
 Network birka-edge-check_default Removed
```

**The kept images built at main again** — ran (exit 0, 1.5 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka checkout -q 3a45e9a2
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-kept-work-1205/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
```

```
#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built
```

## Findings

None.
