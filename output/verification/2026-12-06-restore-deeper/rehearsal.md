# Rehearsal: going back whole with the people first, a customer erased whose debts were then paid, and restoring with the old database gone

From `7d6835db` (main on 2026-10-16, schema `0040`) to main at `1ab38c20` (`0041`), back, forward, and onto a new server; started 2026-12-06 22:07:59 EET. Compose project `birka-restore-check`, Caddy on loopback 58180/58543; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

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

**Install steps 3, 4 and 8's directory, at `7d6835db`** — held (exit 0, 12.9 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready; echo
```

```
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-backup-watch-1 Starting 
 Container birka-restore-check-api-1 Starting 
 Container birka-restore-check-web-1 Started 
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-web-1 Exited 
 Container birka-restore-check-caddy-1 Starting 
 Container birka-restore-check-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58543 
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

- held: the API runs `7d6835db` on schema `0040`

**Install steps 6 and 7: the owner and the places; Оксана, Дарина and Ніна, sellers of MAIN; Лариса, its manager** — held (exit 0, 4.7 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 \
  --store MAIN --role SELLER --name "Оксана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000406 \
  --store MAIN --role SELLER --name "Дарина"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store MAIN --role SELLER --name "Ніна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role MANAGER --name "Лариса"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
 Container birka-restore-check-api-run-6becd3988d2d Created 
seed complete for organization aed681d7-e7ac-49ae-8fd8-2f97f65e8cce
 Container birka-restore-check-api-run-8a88a5c35452 Creating 
 Container birka-restore-check-api-run-8a88a5c35452 Created 
2026-12-06 20:08:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=fae54f56-7c44-40af-81a5-000fa12bb7ac role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-restore-check-api-run-f686ddcd466e Creating 
 Container birka-restore-check-api-run-f686ddcd466e Created 
2026-12-06 20:08:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=612aee3a-1e58-4929-958d-0f04cddb9c85 role=SELLER
granted: 700000406 is SELLER in MAIN
 Container birka-restore-check-api-run-ab1cdfb8f14c Creating 
 Container birka-restore-check-api-run-ab1cdfb8f14c Created 
2026-12-06 20:08:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=a6df1b07-1293-433b-b273-8e6dd4bcec32 role=SELLER
granted: 700000407 is SELLER in MAIN
 Container birka-restore-check-api-run-471bf4fb7596 Creating 
 Container birka-restore-check-api-run-471bf4fb7596 Created 
2026-12-06 20:08:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=3fd51862-903f-4f95-9b37-aa22c6ae2620 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-restore-check-api-run-35c03fe88019 Creating 
 Container birka-restore-check-api-run-35c03fe88019 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

Used at the old release, through the API: an opening list of 7 approved; deliveries; three sales in parts, of 2 000 with 500 paid. Марія Пізня then paid off; Ірина Винна (one phone) owes on both of hers. The debts: {'maria': ('Марія Пізня', '0.00'), 'irina_1': ('Ірина Винна', '1500.00'), 'irina_2': ('Ірина Винна', '1500.00')}

- held: Марія's debt closed; Ірина's two open, 1 500 each; Оксана's phone signed in

# Part 2. A new version (server runbook), the block whole: its first line takes the backup

**A new version: `7d6835db` to `1ab38c20`, the block whole** — held (exit 0, 8.9 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka checkout 1ab38c20
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-web-1 Starting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-backup-watch-1 Starting 
 Container birka-restore-check-api-1 Starting 
 Container birka-restore-check-web-1 Started 
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-web-1 Exited 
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
1ab38c20
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1ab38c20` on schema `0041`

- held: the backup the update took: ['birka-20261206T200820Z']

# Part 3. Since that backup: Ірина's debts paid and her data erased; Марія erased; access changed; one more sale

- held: Ірина's first debt paid off and erased (erased 1, still open 1); her second, still open, keeps her name (('Ірина Винна', '1500.00')); paid off, erased too (erased 1, still open 0); Марія erased (erased 1, still open 0)

**On the owner's word: Оксана's phone lost (sign-out); Дарина taken out of MAIN, the last store Дарина had; Ніна given SECOND; Лариса made a seller** — held (exit 0, 4.0 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 \
  --store MAIN
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-b9aa40ab9148 Creating 
 Container birka-restore-check-api-run-b9aa40ab9148 Created 
2026-12-06 20:08:31 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=409c313c-7b43-4a5f-85de-953d1b783fd9
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-fe2d7d59f26e Creating 
 Container birka-restore-check-api-run-fe2d7d59f26e Created 
2026-12-06 20:08:32 [info     ] people.removed                 [app.modules.identity.people] membership_id=612aee3a-1e58-4929-958d-0f04cddb9c85 sign_ins_ended=True
removed: 700000406 from MAIN
 Container birka-restore-check-api-run-f22458846dae Creating 
 Container birka-restore-check-api-run-f22458846dae Created 
2026-12-06 20:08:32 [info     ] people.granted                 [app.modules.identity.people] membership_id=6e370646-3e53-45ac-9017-23cc1c1ed622 role=SELLER
granted: 700000407 is SELLER in SECOND
 Container birka-restore-check-api-run-0fef12c7726b Creating 
 Container birka-restore-check-api-run-0fef12c7726b Created 
2026-12-06 20:08:33 [info     ] people.granted                 [app.modules.identity.people] membership_id=3fd51862-903f-4f95-9b37-aa22c6ae2620 role=SELLER
granted: 700000432 is SELLER in MAIN
 Container birka-restore-check-api-run-7781d7b516eb Creating 
 Container birka-restore-check-api-run-7781d7b516eb Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

- held: on the server being left: the lost phone refused (401); Дарина cannot sign in; Ніна has SECOND; SECOND blocked; all three debts closed, no name on any: {'debts': {'maria': ('—', '0.00'), 'irina_1': ('—', '0.00'), 'irina_2': ('—', '0.00')}, 'sales': 4, 'on_hand': {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 11, 'Лоран бежевий бежевий L': 10, 'Лоран шоколад шоколад M': 12, 'Лоран шоколад шоколад L': 9}}

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-deeper-1206/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds the backup the update took: birka-20261206T200820Z

- held: restoring for real's steps 1-2: `birka-20261206T200820Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

# Part 4. Going back, 3, on the same server: the block as the runbook prints it, in its three parts

- held: the block has its two `# here` lines (3 parts)

**Going back 3, the block to its first `# here`** — held (exit 0, 5.3 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka checkout 7d6835db   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 naming to docker.io/library/birka-restore-check-ops:latest done
#16 unpacking to docker.io/library/birka-restore-check-ops:latest
#16 unpacking to docker.io/library/birka-restore-check-ops:latest 0.3s done
#16 DONE 0.4s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-restore-check-ops Built 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-backup-watch-1 Stopping 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-api-1 Stopped
```

**Here, while the database can still be read: restoring for real's step 7, its first query** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-06 20:08:20+00'
ORDER BY created_at;
SQL
```

```
60f731b1-dfc5-47f9-b82e-e35e4191ec6e|2026-12-06 20:08:30.463173+00
4dd5ac61-985d-41be-b95b-a5483f2e7082|2026-12-06 20:08:30.486406+00
a78eba5b-6aa8-4cc7-bed5-802c7e2c156b|2026-12-06 20:08:30.491511+00
```

**And step 8's query** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-06 20:08:20+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-06 20:08:31.194933+00|people.signed_out||{"session_epoch": 1, "telegram_user_id": 700000402}
2026-12-06 20:08:32.009663+00|people.removed||{"role": "SELLER", "store": "MAIN", "active": false, "telegram_user_id": 700000406}
2026-12-06 20:08:32.791171+00|people.granted||{"role": "SELLER", "store": "SECOND", "active": true, "telegram_user_id": 700000407}
2026-12-06 20:08:33.588901+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000432}
2026-12-06 20:08:34.498165+00|store.blocked|Магазин у ТЦ|{"state": "BLOCKED"}
```

- held: step 7 lists the three erasures, Ірина's two among them (3)

- held: step 8 lists the sign-out, the removal, the two grants and the block: ['people.signed_out', 'people.removed', 'people.granted', 'people.granted', 'store.blocked']

**The block, to its second `# here`: the database removed, restored, its rights** — held (exit 0, 6.9 s)

```sh
docker compose rm -sf db && docker volume rm birka-restore-check_db_data   # the database, and every row since the backup
docker compose up -d --wait db
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
```

```
 Container birka-restore-check-db-1 Creating 
 Container birka-restore-check-db-1 Created 
 Container birka-restore-check-db-1 Starting 
 Container birka-restore-check-db-1 Started 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-477ce43eff53 Creating 
 Container birka-restore-check-ops-run-477ce43eff53 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Here, before the API starts: step 8's people, the sign-out first (restoring for real's step 6), with `7d6835db`'s `scripts.people`** — held (exit 0, 3.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 \
  --store MAIN
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-67c6cddfe2b0 Creating 
 Container birka-restore-check-api-run-67c6cddfe2b0 Created 
2026-12-06 20:08:47 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=409c313c-7b43-4a5f-85de-953d1b783fd9
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-d46da10d4a40 Creating 
 Container birka-restore-check-api-run-d46da10d4a40 Created 
2026-12-06 20:08:48 [info     ] people.removed                 [app.modules.identity.people] membership_id=612aee3a-1e58-4929-958d-0f04cddb9c85 sign_ins_ended=True
removed: 700000406 from MAIN
 Container birka-restore-check-api-run-62f84c42875a Creating 
 Container birka-restore-check-api-run-62f84c42875a Created 
2026-12-06 20:08:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=c9b7ddde-ed57-4ded-95b4-ff8f0c848d60 role=SELLER
granted: 700000407 is SELLER in SECOND
 Container birka-restore-check-api-run-07950dcdb404 Creating 
 Container birka-restore-check-api-run-07950dcdb404 Created 
2026-12-06 20:08:50 [info     ] people.granted                 [app.modules.identity.people] membership_id=3fd51862-903f-4f95-9b37-aa22c6ae2620 role=SELLER
granted: 700000432 is SELLER in MAIN
 Container birka-restore-check-api-run-21984a0f51fd Creating 
 Container birka-restore-check-api-run-21984a0f51fd Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

**The block's end: start, readiness** — held (exit 0, 2.9 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready
```

```
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-web-1 Exited 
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

- held: the API runs `7d6835db` on schema `0040`

- held: from the first answer the lost phone is refused and the people are as the owner left them; SECOND as the backup had it: {'the lost phone': 401, 'its «Покупці»': 401, 'Дарина signs in': 401, "Ніна's stores": ['MAIN', 'SECOND'], 'SECOND': 'ACTIVE'}

- held: the backup's ledger: Ірина's two debts open again, 1 500 each, with her name; the sale since is gone: {'maria': ('Марія Пізня', '0.00'), 'irina_1': ('Ірина Винна', '1500.00'), 'irina_2': ('Ірина Винна', '1500.00')}

## Step 7, the rest: the names read, each erased again

**7. On the restored database, the names of those listed** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id, customer_name FROM customer_credit WHERE id IN ('60f731b1-dfc5-47f9-b82e-e35e4191ec6e', '4dd5ac61-985d-41be-b95b-a5483f2e7082', 'a78eba5b-6aa8-4cc7-bed5-802c7e2c156b');
SQL
```

```
60f731b1-dfc5-47f9-b82e-e35e4191ec6e|Ірина Винна
4dd5ac61-985d-41be-b95b-a5483f2e7082|Ірина Винна
a78eba5b-6aa8-4cc7-bed5-802c7e2c156b|Марія Пізня
```

- held: 7. three debts, two names, read for the owner

«Стерти дані покупця» pressed on each listed, as step 7 says: {'maria': 'erased 1, still open 0', 'irina_1': '422 {"code": "VALIDATION_ERROR", "message": "An open debt keeps its customer until it is closed", "details": {"reason": "STILL_OWED"}}', 'irina_2': '422 {"code": "VALIDATION_ERROR", "message": "An open debt keeps its customer until it is closed", "details": {"reason": "STILL_OWED"}}'}

- held: Марія erased again; Ірина's two refused, each open again (STILL_OWED: «Борг ще не закрито: дані покупця з нього не стирають. Коли його закриють, стерти можна так само.»)

Until then «Покупці» reads, for the owner: (200, ['Ірина Винна', '—']); and for Ніна, a seller of MAIN: (200, ['Ірина Винна', '—'])

- held: the two payments since the backup recorded again (the owner, through the API); then one press erases both of Ірина's debts (erased 2, still open 0), the second press nothing more (erased 0, still open 0); «Покупці» names nobody

- held: step 8's store: SECOND blocked again on «Магазини» (through its request)

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Part 5. Forward to main again; a night; changes since it; the server lost unread

**Fixed forward: `7d6835db` to `1ab38c20`, the block whole** — held (exit 0, 8.9 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C ~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka checkout 1ab38c20
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready; echo
# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images on this Mac)
```

```
 Container birka-restore-check-web-1 Starting 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-backup-watch-1 Starting 
 Container birka-restore-check-api-1 Starting 
 Container birka-restore-check-web-1 Started 
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-web-1 Exited 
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
1ab38c20
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `1ab38c20` on schema `0041`

**The night (cron's command, by hand)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-restore-check-db-1 Running 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-a2100a936056 Creating 
 Container birka-restore-check-ops-run-a2100a936056 Created 
{"started_at": "2026-12-06T20:09:05.514088+00:00", "ok": true, "problems": [], "archive": "birka-20261206T200905Z.dump.age", "bytes": 379491, "rows": 218, "drill": {"ok": true, "restore_seconds": 0.2, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-06T20:09:05.996043+00:00"}
{
  "started_at": "2026-12-06T20:09:05.514088+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261206T200905Z.dump.age",
  "bytes": 379491,
  "rows": 218,
  "drill": {
    "ok": true,
    "restore_seconds": 0.2,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-06T20:09:05.996043+00:00"
}
```

**Since the night, on the owner's word: Ніна's phone lost (sign-out), Ніна taken out of SECOND; Віра given MAIN; Лариса a manager again** — held (exit 0, 4.0 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store SECOND
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000431 \
  --store MAIN --role SELLER --name "Віра"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role MANAGER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
 Container birka-restore-check-api-run-b71febbc68f2 Created 
2026-12-06 20:09:09 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=616dfaac-fcc7-4b67-84c4-ef862d0e6e2b
signed out: 700000407, every sign-in ended, 2 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-19badf78203d Creating 
 Container birka-restore-check-api-run-19badf78203d Created 
2026-12-06 20:09:09 [info     ] people.removed                 [app.modules.identity.people] membership_id=c9b7ddde-ed57-4ded-95b4-ff8f0c848d60 sign_ins_ended=False
removed: 700000407 from SECOND
 Container birka-restore-check-api-run-382951adb41c Creating 
 Container birka-restore-check-api-run-382951adb41c Created 
2026-12-06 20:09:10 [info     ] people.granted                 [app.modules.identity.people] membership_id=9fafcae3-ef22-4bf6-943f-6577e4ab72bd role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-restore-check-api-run-574a91a2be9b Creating 
 Container birka-restore-check-api-run-574a91a2be9b Created 
2026-12-06 20:09:11 [info     ] people.granted                 [app.modules.identity.people] membership_id=3fd51862-903f-4f95-9b37-aa22c6ae2620 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-restore-check-api-run-ef0adaf22036 Creating 
 Container birka-restore-check-api-run-ef0adaf22036 Created 
700000431  Віра  [Репетиція]
    SELLER   MAIN
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND  (removed)
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

- held: SECOND trades again; Олена Нова erased on request (erased 1, still open 0); Ніна's phone refused; Віра in MAIN; one more sale

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-deeper-1206/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-deeper-1206/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
4 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261206T200905Z

**The server is lost with its database: nothing listed on it** — held (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-restore-check-caddy-1 Stopped 
 Container birka-restore-check-caddy-1 Removing 
 Container birka-restore-check-caddy-1 Removed 
 Container birka-restore-check-web-1 Stopping 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-web-1 Stopped 
 Container birka-restore-check-web-1 Removing 
 Container birka-restore-check-web-1 Removed 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-backup-watch-1 Removing 
 Container birka-restore-check-backup-watch-1 Removed 
 Container birka-restore-check-api-1 Stopped 
 Container birka-restore-check-api-1 Removing 
 Container birka-restore-check-api-1 Removed 
 Container birka-restore-check-db-1 Stopping 
 Container birka-restore-check-db-1 Stopped 
 Container birka-restore-check-db-1 Removing 
 Container birka-restore-check-db-1 Removed 
 Volume birka-restore-check_web_dist Removing 
 Volume birka-restore-check_caddy_data Removing 
 Network birka-restore-check_edge Removing 
 Volume birka-restore-check_db_data Removing 
 Network birka-restore-check_default Removing 
 Volume birka-restore-check_caddy_config Removing 
 Volume birka-restore-check_caddy_config Removed 
 Volume birka-restore-check_db_data Removed 
 Volume birka-restore-check_caddy_data Removed 
 Volume birka-restore-check_web_dist Removed 
 Network birka-restore-check_default Removed 
 Network birka-restore-check_edge Removed
```

# Part 6. Restoring for real on a new server, the old database gone: the owner repeats what they remember

- held: restoring for real's steps 1-2: `birka-20261206T200905Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

**3. Install step 3's build; `birka.dump` in `backups/`; the database alone** — held (exit 0, 6.8 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
```

```
 Container birka-restore-check-db-1 Created 
 Container birka-restore-check-db-1 Starting 
 Container birka-restore-check-db-1 Started 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy
```

**4. The restore, through the database's own container** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump
```

```

```

**5. The schema (nothing to do: the code is the night's) and the app's role** — held (exit 0, 1.4 s)

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
Container birka-restore-check-ops-run-ec29adcb45db Creating 
 Container birka-restore-check-ops-run-ec29adcb45db Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-restore-check-ops-run-e8999d0b4e60 Creating 
 Container birka-restore-check-ops-run-e8999d0b4e60 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**6. Step 8's people the owner remembers, before the start: Ніна's lost phone (sign-out)** — held (exit 0, 1.6 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-558cd1f7c3f7 Creating 
 Container birka-restore-check-api-run-558cd1f7c3f7 Created 
2026-12-06 20:09:24 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=616dfaac-fcc7-4b67-84c4-ef862d0e6e2b
signed out: 700000407, every sign-in ended, 2 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-6a87d52af362 Creating 
 Container birka-restore-check-api-run-6a87d52af362 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

**The people's list, read to the owner line by line** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-7292b20efcbb Creating 
 Container birka-restore-check-api-run-7292b20efcbb Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

**6. Start** — held (exit 0, 3.0 s)

```sh
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58543/api/v1/ready; echo
```

```
 Network birka-restore-check_edge Creating 
 Volume birka-restore-check_caddy_config Creating 
 Container birka-restore-check-backup-watch-1 Creating 
 Volume birka-restore-check_caddy_data Creating 
 Container birka-restore-check-api-1 Creating 
 Volume birka-restore-check_web_dist Creating 
 Volume birka-restore-check_caddy_data Created 
 Volume birka-restore-check_caddy_config Created 
 Volume birka-restore-check_web_dist Created 
 Container birka-restore-check-web-1 Creating 
 Network birka-restore-check_edge Created 
 Container birka-restore-check-backup-watch-1 Created 
 Container birka-restore-check-web-1 Created 
 Container birka-restore-check-api-1 Created 
 Container birka-restore-check-caddy-1 Creating 
 Container birka-restore-check-caddy-1 Created 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-web-1 Starting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-backup-watch-1 Starting 
 Container birka-restore-check-api-1 Starting 
 Container birka-restore-check-web-1 Started 
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-web-1 Exited 
 Container birka-restore-check-caddy-1 Starting 
 Container birka-restore-check-caddy-1 Started 
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

- held: the night's stock and sales are back, the sale since is not: {'sales': 4, 'on_hand': {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 11, 'Лоран бежевий бежевий L': 10, 'Лоран шоколад шоколад M': 11, 'Лоран шоколад шоколад L': 10}}

What the restored server shows of what the owner did not remember: {"Ніна's lost phone": 401, "Ніна's stores, signing in again": ['MAIN', 'SECOND'], 'Віра signs in': 401, '«Магазини»: SECOND': 'BLOCKED', '«Покупці» of MAIN, for the owner': ['Олена Нова', '—', '—', '—']}

The people's list, as read: {"Власниця": ["OWNER every store"], "Дарина": ["SELLER MAIN (removed)"], "Лариса": ["SELLER MAIN"], "Ніна": ["SELLER MAIN", "SELLER SECOND"], "Оксана": ["SELLER MAIN"]}. A sign-out has no line in it.

- held: what was remembered is made again; each forgotten change shows: in the people's list, read before the start, Ніна a seller of SECOND, Лариса a seller, Віра nowhere (and refused at sign-in); after it, SECOND blocked on «Магазини» and Олена Нова's name in «Покупці»

**The rest, once the owner has read the list: Ніна out of SECOND, Віра given MAIN, Лариса a manager** — held (exit 0, 3.2 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store SECOND
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000431 \
  --store MAIN --role SELLER --name "Віра"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role MANAGER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-58bf76425dba Creating 
 Container birka-restore-check-api-run-58bf76425dba Created 
2026-12-06 20:09:30 [info     ] people.removed                 [app.modules.identity.people] membership_id=c9b7ddde-ed57-4ded-95b4-ff8f0c848d60 sign_ins_ended=False
removed: 700000407 from SECOND
 Container birka-restore-check-api-run-4db627b8597a Creating 
 Container birka-restore-check-api-run-4db627b8597a Created 
2026-12-06 20:09:30 [info     ] people.granted                 [app.modules.identity.people] membership_id=065704cb-f831-4da3-9c59-d7c0cf81675e role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-restore-check-api-run-da123f68f374 Creating 
 Container birka-restore-check-api-run-da123f68f374 Created 
2026-12-06 20:09:31 [info     ] people.granted                 [app.modules.identity.people] membership_id=3fd51862-903f-4f95-9b37-aa22c6ae2620 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-restore-check-api-run-a70f16bc9e71 Creating 
 Container birka-restore-check-api-run-a70f16bc9e71 Created 
700000431  Віра  [Репетиція]
    SELLER   MAIN
700000401  Власниця  [Репетиція]
    OWNER    every store
700000406  Дарина  [Репетиція]
    SELLER   MAIN  (removed)
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND  (removed)
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

- held: and the rest made again: SECOND trades; Олена erased (erased 1, still open 0); Ніна in MAIN alone; Віра in MAIN

- held: a sale on the restored server (201)

**birka.dump deleted** — held (exit 0, 0.1 s)

```sh
rm backups/birka.dump
```

```

```

**Removed** — ran (exit 0, 1.2 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-restore-check-caddy-1 Stopped 
 Container birka-restore-check-caddy-1 Removing 
 Container birka-restore-check-caddy-1 Removed 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-web-1 Stopping 
 Container birka-restore-check-web-1 Stopped 
 Container birka-restore-check-web-1 Removing 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-backup-watch-1 Removing 
 Container birka-restore-check-web-1 Removed 
 Container birka-restore-check-backup-watch-1 Removed 
 Container birka-restore-check-api-1 Stopped 
 Container birka-restore-check-api-1 Removing 
 Container birka-restore-check-api-1 Removed 
 Container birka-restore-check-db-1 Stopping 
 Container birka-restore-check-db-1 Stopped 
 Container birka-restore-check-db-1 Removing 
 Container birka-restore-check-db-1 Removed 
 Volume birka-restore-check_caddy_data Removing 
 Volume birka-restore-check_db_data Removing 
 Network birka-restore-check_default Removing 
 Network birka-restore-check_edge Removing 
 Volume birka-restore-check_caddy_config Removing 
 Volume birka-restore-check_web_dist Removing 
 Volume birka-restore-check_db_data Removed 
 Volume birka-restore-check_caddy_data Removed 
 Volume birka-restore-check_caddy_config Removed 
 Volume birka-restore-check_web_dist Removed 
 Network birka-restore-check_edge Removed 
 Network birka-restore-check_default Removed
```

This project's images removed: ['birka-restore-check-api', 'birka-restore-check-backup-watch', 'birka-restore-check-ops', 'birka-restore-check-web']

## Findings

None.
