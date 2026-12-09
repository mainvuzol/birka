# Rehearsal: a returned debt erased since the night, a forgotten sign-out, and the old database gone on the same server

One server at main, `115c4055` (schema `0041`); started 2026-12-07 22:40:59 EET. Compose project `birka-restore-check`, Caddy on loopback 58180/58543; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

# Part 1. Installed at main, `115c4055`, and used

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

**Install steps 3, 4 and 8's directory, at `115c4055`** — held (exit 0, 11.8 s)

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
 Container birka-restore-check-api-1 Starting 
 Container birka-restore-check-backup-watch-1 Starting 
 Container birka-restore-check-web-1 Started 
 Container birka-restore-check-web-1 Waiting 
 Container birka-restore-check-api-1 Started 
 Container birka-restore-check-backup-watch-1 Started 
 Container birka-restore-check-web-1 Exited 
 Container birka-restore-check-caddy-1 Starting 
 Container birka-restore-check-caddy-1 Started 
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
115c4055
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `115c4055` on schema `0041`

**Install steps 6 and 7: the owner and the places; Оксана and Ніна, sellers of MAIN; Лариса, its manager** — held (exit 0, 3.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 \
  --store MAIN --role SELLER --name "Оксана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store MAIN --role SELLER --name "Ніна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role MANAGER --name "Лариса"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-8a41266447b8 Creating 
 Container birka-restore-check-api-run-8a41266447b8 Created 
seed complete for organization f5f558d1-8133-450a-9e38-47cc1f2e18f0
 Container birka-restore-check-api-run-8700403f2e25 Creating 
 Container birka-restore-check-api-run-8700403f2e25 Created 
2026-12-07 20:41:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=e88e8a51-d309-4ac7-9d21-5aa0fe7015ca role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-restore-check-api-run-ec01059deee2 Creating 
 Container birka-restore-check-api-run-ec01059deee2 Created 
2026-12-07 20:41:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=9ef9786a-d63c-4e6f-97bd-6e721c6cef7e role=SELLER
granted: 700000407 is SELLER in MAIN
 Container birka-restore-check-api-run-88f00934cf0b Creating 
 Container birka-restore-check-api-run-88f00934cf0b Created 
2026-12-07 20:41:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=44763444-b813-4b09-9dea-7bf4f8c07eda role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-restore-check-api-run-85ae77f7e856 Creating 
 Container birka-restore-check-api-run-85ae77f7e856 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000432  Лариса  [Репетиція]
    MANAGER  MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

Used through the API: an opening list of 7 approved; deliveries; Галина Повернена's sale in parts of 2 000, 500 paid. {'debt': ('Галина Повернена', '1500.00'), 'status': 'OPEN', 'owed': {'owed': '1500.00', 'customers': 1, 'debts': 1}}; on hand: {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 12, 'Лоран бежевий бежевий L': 10, 'Лоран шоколад шоколад M': 13, 'Лоран шоколад шоколад L': 10}

- held: Галина owes 1 500, open; the store is owed 1 500 by one customer; Оксана's and Ніна's phones signed in

# Part 2. The night (cron's command, by hand); the owner's computer collects it

**The night** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-restore-check-db-1 Running 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-cb3a81ed1afd Creating 
 Container birka-restore-check-ops-run-cb3a81ed1afd Created 
{"started_at": "2026-12-07T20:41:18.898972+00:00", "ok": true, "problems": [], "archive": "birka-20261207T204118Z.dump.age", "bytes": 373715, "rows": 173, "drill": {"ok": true, "restore_seconds": 0.204, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-07T20:41:19.442537+00:00"}
{
  "started_at": "2026-12-07T20:41:18.898972+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261207T204118Z.dump.age",
  "bytes": 373715,
  "rows": 173,
  "drill": {
    "ok": true,
    "restore_seconds": 0.204,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-07T20:41:19.442537+00:00"
}
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-gaps-1207/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261207T204118Z

# Part 3. Since the night: Галина's coat returned and her data erased; Оксана's phone lost; access changed; one more sale

- held: Ніна takes the coat back at the till (201): the debt lowered by 1 500, 500 handed back in cash, nothing owed: {'debt_reduced': '1500.00', 'cash_back': '500.00', 'owed_after': '0.00'}

- held: the debt settled by the return; erased on request (erased 1, still open 0); no name on it

**On the owner's word: Оксана's phone lost (sign-out); Ніна given SECOND; Лариса made a seller** — held (exit 0, 3.1 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-1a0a310935f0 Creating 
 Container birka-restore-check-api-run-1a0a310935f0 Created 
2026-12-07 20:41:22 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=60d3a386-2be4-4116-9c94-3bd8322f4c49
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-61cc3faf86df Creating 
 Container birka-restore-check-api-run-61cc3faf86df Created 
2026-12-07 20:41:23 [info     ] people.granted                 [app.modules.identity.people] membership_id=e9a06db4-e7ce-4cbd-9c6d-9d51e79416eb role=SELLER
granted: 700000407 is SELLER in SECOND
 Container birka-restore-check-api-run-b70fd0a7c9b3 Creating 
 Container birka-restore-check-api-run-b70fd0a7c9b3 Created 
2026-12-07 20:41:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=44763444-b813-4b09-9dea-7bf4f8c07eda role=SELLER
granted: 700000432 is SELLER in MAIN
 Container birka-restore-check-api-run-833772a4428c Creating 
 Container birka-restore-check-api-run-833772a4428c Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

- held: on the server being left: Оксана's lost phone refused; Ніна has SECOND; nothing owed; «Покупці» names nobody: {'sales': 2, 'on_hand': {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 12, 'Лоран бежевий бежевий L': 11, 'Лоран шоколад шоколад M': 13, 'Лоран шоколад шоколад L': 9}, 'owed': {'owed': '0.00', 'customers': 0, 'debts': 0}, '«Покупці»': ['—']}

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000402, 700000407) ORDER BY telegram_user_id;
SQL
```

```
700000402|1
700000407|0
```

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-gaps-1207/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's steps 1-2: `birka-20261207T204118Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

# Part 4. Going back, 3, on the same server, to the night: the block as the runbook prints it; at its second `# here` the owner forgets the sign-out

- held: the block has its two `# here` lines (3 parts)

**Going back 3, the block to its first `# here`** — held (exit 0, 4.2 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka checkout 115c4055   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 exporting manifest list sha256:87e34b7a5a9b05aa8d87e278b94708f20a52cf984551850730bd42c1883c8879 0.0s done
#16 naming to docker.io/library/birka-restore-check-ops:latest done
#16 unpacking to docker.io/library/birka-restore-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-restore-check-ops Built 
 Container birka-restore-check-backup-watch-1 Stopping 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-api-1 Stopped
```

**Here, while the database can still be read: restoring for real's step 7, its first query** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-07 20:41:18+00'
ORDER BY created_at;
SQL
```

```
ea7a4689-5d0f-4f46-bcf1-f0055e9bdea0|2026-12-07 20:41:22.068342+00
```

**And step 8's query: the listing the administrator keeps** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-07 20:41:18+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-07 20:41:22.759987+00|people.signed_out||{"session_epoch": 1, "telegram_user_id": 700000402}
2026-12-07 20:41:23.547754+00|people.granted||{"role": "SELLER", "store": "SECOND", "active": true, "telegram_user_id": 700000407}
2026-12-07 20:41:24.296793+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000432}
```

- held: step 7 lists Галина's erasure (1)

- held: step 8 lists the sign-out first, then the two grants: ['people.signed_out', 'people.granted', 'people.granted']

**The block, to its second `# here`: the database removed, restored, its rights** — held (exit 0, 7.1 s)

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
 Container birka-restore-check-ops-run-8d7398103059 Creating 
 Container birka-restore-check-ops-run-8d7398103059 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Here, before the API starts: step 8's people, made again on the owner's word, but not the sign-out: forgotten** — held (exit 0, 2.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000407 \
  --store SECOND --role SELLER
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000432 \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-f19ee8e144f4 Creating 
 Container birka-restore-check-api-run-f19ee8e144f4 Created 
2026-12-07 20:41:37 [info     ] people.granted                 [app.modules.identity.people] membership_id=c42a71f7-e2fa-4ec0-8275-22774cfa0b04 role=SELLER
granted: 700000407 is SELLER in SECOND
 Container birka-restore-check-api-run-61ae905c5ca4 Creating 
 Container birka-restore-check-api-run-61ae905c5ca4 Created 
2026-12-07 20:41:38 [info     ] people.granted                 [app.modules.identity.people] membership_id=44763444-b813-4b09-9dea-7bf4f8c07eda role=SELLER
granted: 700000432 is SELLER in MAIN
 Container birka-restore-check-api-run-c00d22a4ee3e Creating 
 Container birka-restore-check-api-run-c00d22a4ee3e Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

**The block's end: start, readiness** — held (exit 0, 2.8 s)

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
115c4055
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `115c4055` on schema `0041`

- held: the night's ledger: the return and the sale since are gone (1 sales)

## The lost phone, its sign-out forgotten

- held: Оксана's lost phone works again: it reads «Покупці» with the name erased since ((200, ['Галина Повернена'])) and sells (201)

**Whose name the lost phone's sale carries** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT u.display_name FROM sale s JOIN app_user u ON u.id = s.seller_user_id WHERE s.id = '2ec66f01-e474-4b46-9fe3-887aad195755';
SQL
```

```
Оксана
```

The lost phone's sale is recorded as 'Оксана''s.

## Step 7, the rest: Галина's debt, returned since the night, open again

**7. On the restored database, the name of the one listed** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT id, customer_name FROM customer_credit WHERE id = 'ea7a4689-5d0f-4f46-bcf1-f0055e9bdea0';
SQL
```

```
ea7a4689-5d0f-4f46-bcf1-f0055e9bdea0|Галина Повернена
```

- held: the debt is open again with her name, 1 500 owed, and the store owed 1 500 by one customer ({'debt': ('Галина Повернена', '1500.00'), 'status': 'OPEN', 'owed': {'owed': '1500.00', 'customers': 1, 'debts': 1}}); «Стерти дані покупця» refused (422 {"code": "VALIDATION_ERROR", "message": "An open debt keeps its customer until it is closed", "details": {"reason": "STILL_OWED"}}); «Покупці» names her to the owner and to Ніна, a seller: {"the owner's «Покупці»": (200, ['Галина Повернена']), "Ніна's «Покупці»": (200, ['Галина Повернена'])}

- held: the return recorded again at the till by Ніна (201, {'debt_reduced': '1500.00', 'cash_back': '500.00', 'owed_after': '0.00'}): the coat on the rail again, 500 handed back in today's drawer, the debt settled; then one press erases her (erased 1, still open 0); «Покупці» names nobody; nothing owed

## The forgotten sign-out, brought to light

The listing kept from the old database, line by line, against what was made again at the second `# here` (two grants):

```
2026-12-07 20:41:22.759987+00|people.signed_out||{"session_epoch": 1, "telegram_user_id": 700000402}
2026-12-07 20:41:23.547754+00|people.granted||{"role": "SELLER", "store": "SECOND", "active": true, "telegram_user_id": 700000407}
2026-12-07 20:41:24.296793+00|people.granted||{"role": "SELLER", "store": "MAIN", "active": true, "telegram_user_id": 700000432}
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000402, 700000407) ORDER BY telegram_user_id;
SQL
```

```
700000402|0
700000407|0
```

- held: its `people.signed_out` line names Оксана (`session_epoch` 1); on the restored server hers is 0: the sign-out not made again

**The sign-out, made now, with the server running** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
```

```
Container birka-restore-check-api-run-cfcdb9762d7c Creating 
 Container birka-restore-check-api-run-cfcdb9762d7c Created 
2026-12-07 20:41:44 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=60d3a386-2be4-4116-9c94-3bd8322f4c49
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000402) ORDER BY telegram_user_id;
SQL
```

```
700000402|1
```

- held: from its next request the lost phone is refused, «Покупці» too; Оксана signs in again on her new phone

**birka.dump deleted** — held (exit 0, 0.0 s)

```sh
rm backups/birka.dump
```

```

```

# Part 5. A night; since it, Ніна's phone lost twice and Віра given MAIN; then the database's disk fails

**The night (cron's command, by hand)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
```

```
Container birka-restore-check-db-1 Running 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-7fc1ea3569ca Creating 
 Container birka-restore-check-ops-run-7fc1ea3569ca Created 
{"started_at": "2026-12-07T20:41:45.901392+00:00", "ok": true, "problems": [], "archive": "birka-20261207T204145Z.dump.age", "bytes": 377412, "rows": 189, "drill": {"ok": true, "restore_seconds": 0.196, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-07T20:41:46.468895+00:00"}
{
  "started_at": "2026-12-07T20:41:45.901392+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261207T204145Z.dump.age",
  "bytes": 377412,
  "rows": 189,
  "drill": {
    "ok": true,
    "restore_seconds": 0.196,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-07T20:41:46.468895+00:00"
}
```

**The owner's computer collects the night** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-gaps-1207/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
3 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: the owner's computer holds birka-20261207T204145Z

**Ніна's phone lost: signed out** — held (exit 0, 1.1 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-afcaf8045d1b Creating 
 Container birka-restore-check-api-run-afcaf8045d1b Created 
2026-12-07 20:41:49 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=f027cca1-cb34-4fe8-a651-6973e2e96261
signed out: 700000407, every sign-in ended, 2 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Her new phone lost too: signed out again** — held (exit 0, 1.0 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-e1da68f79521 Creating 
 Container birka-restore-check-api-run-e1da68f79521 Created 
2026-12-07 20:41:50 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=2 user_id=f027cca1-cb34-4fe8-a651-6973e2e96261
signed out: 700000407, every sign-in ended, 2 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**Віра given MAIN** — held (exit 0, 1.9 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000431 \
  --store MAIN --role SELLER --name "Віра"
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-a4bd3d561a3e Creating 
 Container birka-restore-check-api-run-a4bd3d561a3e Created 
2026-12-07 20:41:51 [info     ] people.granted                 [app.modules.identity.people] membership_id=77e4691b-2089-47ce-82a8-265bd1ab669b role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-restore-check-api-run-8bc685218275 Creating 
 Container birka-restore-check-api-run-8bc685218275 Created 
700000431  Віра  [Репетиція]
    SELLER   MAIN
700000401  Власниця  [Репетиція]
    OWNER    every store
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|2
```

- held: Ніна's first two phones refused, the third works (her epoch 2); Віра in MAIN; one more sale

**The database's disk fails: its container and its volume gone, the rest of the server as it was; the API and the watcher left running** — held (exit 0, 0.3 s)

```sh
docker compose stop db
docker compose rm -f db
docker volume rm birka-restore-check_db_data
```

```
Container birka-restore-check-db-1 Stopping 
 Container birka-restore-check-db-1 Stopped 
Going to remove birka-restore-check-db-1
 Container birka-restore-check-db-1 Removing 
 Container birka-restore-check-db-1 Removed 
birka-restore-check_db_data
```

## What the administrator checks (server runbook, when the server does not answer)

**1-4: `ps`, `ready` from outside, the logs, the disk; and the volumes** — ran (exit 0, 0.3 s)

```sh
docker compose ps --format '{{.Service}} {{.State}} {{.Status}}'
curl -ksS https://localhost:58543/api/v1/ready; echo
docker compose logs --since 15m api | grep -o '"event": *"[a-z_.]*"' | sort | uniq -c
docker compose logs --since 15m db | tail -3
df -h / | tail -1
docker volume ls --format '{{.Name}}' | grep '^birka-restore-check_' || echo 'no volume of birka-restore-check'
```

```
api running Up 13 seconds (healthy)
backup-watch running Up 13 seconds
caddy running Up 42 seconds
{"status":"not_ready","reason":"database"}
   1 "event": "app.shutdown"
   2 "event": "app.startup"
   2 "event": "credit.customer_erased"
   1 "event": "credit.opened"
   1 "event": "database.unreachable"
   9 "event": "domain_error"
  11 "event": "inventory.movements_applied"
   2 "event": "refund.created"
   4 "event": "sale.created"
  10 "event": "session.issued"
/dev/disk3s1s1   926Gi    12Gi   612Gi     2%    459k  4.3G    0%   /
birka-restore-check_caddy_config
birka-restore-check_caddy_data
birka-restore-check_web_dist
```

- held: `ps` lists no database (['api', 'backup-watch', 'caddy']); readiness and the API's log name the database

- held: restoring for real's step 1 on the owner's computer: the newest night whose drill says ok is ['birka-20261207T204145Z']

- held: restoring for real's steps 1-2: `birka-20261207T204145Z` opened with the owner's key; its SHA-256 equals `archive_sha256`

## Going back, 3, on the same server, the block as printed, the old database gone

**Going back 3, the block to its first `# here`** — ran (exit 1, 7.4 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka/infra
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C ~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka checkout 115c4055   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
Volume birka-restore-check_db_data Creating 
 Volume birka-restore-check_db_data Created 
 Container birka-restore-check-db-1 Creating 
 Container birka-restore-check-db-1 Created 
 Container birka-restore-check-db-1 Starting 
 Container birka-restore-check-db-1 Started 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-c2310c4bd2be Creating 
 Container birka-restore-check-ops-run-c2310c4bd2be Created 
{"started_at": "2026-12-07T20:42:00.582286+00:00", "ok": false, "problems": [{"step": "drill", "checks": [], "detail": "(sqlalchemy.dialects.postgresql.asyncpg.ProgrammingError) <class 'asyncpg.exceptions.UndefinedTableError'>: relation \"organization\" does not exist\n[SQL: SELECT id FROM organization ORDER BY id]\n(Background on this error at: https://sqlalche.me/e/20/f405)"}, {"step": "record", "detail": "(sqlalchemy.dialects.postgresql.asyncpg.ProgrammingError) <class 'asyncpg.exceptions.UndefinedTableError'>: relation \"backup_run\" does not exist\n[SQL: INSERT INTO backup_run (started_at, finished_at, ok, archive, archive_bytes, drill_ok, restore_seconds, problems, id) VALUES ($1::TIMESTAMP WITH TIME ZONE, $2::TIMESTAMP WITH TIME ZONE, $3::BOOLEAN, $4::VARCHAR, $5::BIGINT, $6::BOOLEAN, $7::FLOAT, $8::JSONB, $9::UUID) RETURNING backup_run.created_at]\n[parameters: (datetime.datetime(2026, 12, 7, 20, 42, 0, 582286, tzinfo=datetime.timezone.utc), datetime.datetime(2026, 12, 7, 20, 42, 0, 778530, tzinfo=datetime.timezone.utc), False, 'birka-20261207T204200Z.dump.age', 1088, False, None, '[{\"step\": \"drill\", \"checks\": [], \"detail\": \"(sqlalchemy.dialects.postgresql.asyncpg.ProgrammingError) <class \\'asyncpg.exceptions.UndefinedTableError ... (13 characters truncated) ...  \\\\\"organization\\\\\" does not exist\\\\n[SQL: SELECT id FROM organization ORDER BY id]\\\\n(Background on this error at: https://sqlalche.me/e/20/f405)\"}]', UUID('49903939-8acd-4c63-830a-c0dd982a046b'))]\n(Background on this error at: https://sqlalche.me/e/20/f405)"}], "archive": "birka-20261207T204200Z.dump.age", "bytes": 1088, "rows": 0, "drill": {"ok": false, "restore_seconds": null, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-07T20:42:00.778530+00:00"}
```

The block stopped at a failing line (exit 1). The administrator reads it and runs the rest of this part, without the backup of the state being left:

**Going back 3, its first part, the backup line left out** — held (exit 0, 1.9 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka/infra
git -C ~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka checkout 115c4055   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose stop api backup-watch            # nothing writes while the database goes back
```

```
#16 exporting manifest list sha256:39145a11c312d598e5fe43b7ed549cb6493f541e4490c1ea0c64394ea7a7e8da done
#16 naming to docker.io/library/birka-restore-check-ops:latest done
#16 unpacking to docker.io/library/birka-restore-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-restore-check-ops Built 
 Container birka-restore-check-api-1 Stopping 
 Container birka-restore-check-backup-watch-1 Stopping 
 Container birka-restore-check-backup-watch-1 Stopped 
 Container birka-restore-check-api-1 Stopped
```

The server's `backups/` before the block: ['birka-20261207T204118Z.drill.json', 'birka-20261207T204118Z.dump.age', 'birka-20261207T204118Z.json', 'birka-20261207T204127Z.drill.json', 'birka-20261207T204127Z.dump.age', 'birka-20261207T204127Z.json', 'birka-20261207T204145Z.drill.json', 'birka-20261207T204145Z.dump.age', 'birka-20261207T204145Z.json', 'last-run.json']

and after its first part: ['birka-20261207T204118Z.drill.json', 'birka-20261207T204118Z.dump.age', 'birka-20261207T204118Z.json', 'birka-20261207T204127Z.drill.json', 'birka-20261207T204127Z.dump.age', 'birka-20261207T204127Z.json', 'birka-20261207T204145Z.drill.json', 'birka-20261207T204145Z.dump.age', 'birka-20261207T204145Z.json', 'birka-20261207T204200Z.drill.json', 'birka-20261207T204200Z.dump.age', 'birka-20261207T204200Z.json', 'last-run.json']

`last-run.json` now: {
  "started_at": "2026-12-07T20:42:00.582286+00:00",
  "ok": false,
  "problems": [
    {
      "step": "drill",
      "checks": [],
      "detail": "(sqlalchemy.dialects.postgresql.asyncpg.ProgrammingError) <class 'asyncpg.exceptions.UndefinedTableError'>: relation \"organization\" does not exist\n[SQL: SELECT id FROM organization ORDER BY id]\n(Background on this error at: https://sqlalche.me/e/20/f405)"
    },
    {
      "step": "record",
      "detail": "(sqlalchemy.dialects.postgresql.asyncpg.ProgrammingError) <class 'asyncpg.exceptions.UndefinedTableError'>: relation \"backup_run\" does not exist\n[SQL: INSERT INTO backup_run (started_at, finished_at, ok, archive, archive_bytes, drill_ok, restore_seconds, problems, id) VALUES ($1::TIMESTAMP WITH TIME ZONE, $2::TIMESTAMP WITH TIME ZONE, $3::BOOLEAN, $4::VARCHAR, $5::BIGINT, $6::BOOLEAN, $7::FLOAT, $8::JSONB, $9::UUID) RETURNING backup_run.created_at]\n[parameters: (datetime.datetime(2026, 12, 7, 20, 42, 0, 582286, tzinfo=datetime.timezone.utc), datetime.datetime(2026, 12, 7, 20, 42, 0, 778530, tzinfo=datetime.timezone.utc), False, 'birka-20261207T204200Z.dump.age', 1088, False, None, '[{\"step\": \"drill\", \"checks\": [], \"detail\": \"(sqlalchemy.dialects.postgresql.asyncpg.ProgrammingError) <class \\'asyncpg.exceptions.UndefinedTableError ... (13 characters truncated) ...  \\\\\"organization\\\\\" does not exist\\\\n[SQL: SELECT id FROM organization ORDER BY id]\\\\n(Background on this error at: https://sqlalche.me/

**Here: restoring for real's step 7, its first query, on the database there is now** — ran (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT entity_id AS credit_id, created_at FROM audit_log
WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
  AND created_at > '2026-12-07 20:41:45+00'
ORDER BY created_at;
SQL
```

```
ERROR:  relation "audit_log" does not exist
LINE 1: SELECT entity_id AS credit_id, created_at FROM audit_log
                                                       ^
```

**And step 8's query** — ran (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-07 20:41:45+00'
ORDER BY a.created_at;
SQL
```

```
ERROR:  relation "audit_log" does not exist
LINE 2: FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store...
             ^
```

Step 7's query: exit 0; step 8's: exit 0. Nothing to list from: the owner repeats what they remember.

**The block, to its second `# here`: the database removed, restored, its rights** — held (exit 0, 6.8 s)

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
 Container birka-restore-check-ops-run-4ef44d524254 Creating 
 Container birka-restore-check-ops-run-4ef44d524254 Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

**Here, before the API starts: what the owner remembers (Ніна's phone was lost: signed out once), and the people's list read to them** — held (exit 0, 1.6 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-1743a9a0f474 Creating 
 Container birka-restore-check-api-run-1743a9a0f474 Created 
2026-12-07 20:42:10 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=f027cca1-cb34-4fe8-a651-6973e2e96261
signed out: 700000407, every sign-in ended, 2 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-restore-check-api-run-5870d4197a71 Creating 
 Container birka-restore-check-api-run-5870d4197a71 Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

**The people's list, as read to the owner** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people list
```

```
Container birka-restore-check-api-run-84d6bc8c709d Creating 
 Container birka-restore-check-api-run-84d6bc8c709d Created 
700000401  Власниця  [Репетиція]
    OWNER    every store
700000432  Лариса  [Репетиція]
    SELLER   MAIN
700000407  Ніна  [Репетиція]
    SELLER   MAIN
    SELLER   SECOND
700000402  Оксана  [Репетиція]
    SELLER   MAIN
```

Read: {"Власниця": ["OWNER every store"], "Лариса": ["SELLER MAIN"], "Ніна": ["SELLER MAIN", "SELLER SECOND"], "Оксана": ["SELLER MAIN"]}. Віра has no line: the owner gives her MAIN again. Asked whether any phone was lost since the night, the owner names Ніна's, made already.

**Віра given MAIN again** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000431 \
  --store MAIN --role SELLER --name "Віра"
```

```
Container birka-restore-check-api-run-30d469e9f1dd Creating 
 Container birka-restore-check-api-run-30d469e9f1dd Created 
2026-12-07 20:42:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=c242d460-c661-49b4-891d-7e938aa7f518 role=SELLER
granted: 700000431 is SELLER in MAIN
```

**The block's end: start, readiness** — held (exit 0, 2.8 s)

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
115c4055
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `115c4055` on schema `0041`

- held: the second night's stock and sales are back, the sale since is not: {'sales': 2, 'on_hand': {'Лоран бежевий бежевий S': 1, 'Лоран бежевий бежевий M': 12, 'Лоран бежевий бежевий L': 11, 'Лоран шоколад шоколад M': 12, 'Лоран шоколад шоколад L': 10}}

**Each person's sign-in epoch on this server (`app_user.session_epoch`)** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (700000407) ORDER BY telegram_user_id;
SQL
```

```
700000407|1
```

Ніна signed out once on the restored server (epoch 1): her phones answer {'A': 401, 'B': 200, 'C': 200}

- held: the first lost phone refused, the phone she holds works; Віра in MAIN

**Her second lost phone (B), signed in after the first sign-out, answers 200** (works): one sign-out made again ends only the sign-ins made before the first one.

**Ніна signed out a second time** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-30511c47085c Creating 
 Container birka-restore-check-api-run-30511c47085c Created 
2026-12-07 20:42:17 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=2 user_id=f027cca1-cb34-4fe8-a651-6973e2e96261
signed out: 700000407, every sign-in ended, 2 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

**And a third time, one more than the losses since the night** — held (exit 0, 0.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000407
```

```
Container birka-restore-check-api-run-09c35d909e44 Creating 
 Container birka-restore-check-api-run-09c35d909e44 Created 
2026-12-07 20:42:18 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=3 user_id=f027cca1-cb34-4fe8-a651-6973e2e96261
signed out: 700000407, every sign-in ended, 2 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
```

- held: signed out twice, both lost phones refused and the one she holds works ({'A': 401, 'B': 401, 'C': 200}); a third time, that one too ({'A': 401, 'B': 401, 'C': 401}), and it signs in again at once, with her stores

## Backups on the same server, after

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-restore-gaps-1207/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-restore-gaps-1207/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
4 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

On the owner's computer, each night whose drill says ok: ['birka-20261207T204118Z', 'birka-20261207T204127Z', 'birka-20261207T204145Z']; every manifest: ['birka-20261207T204118Z', 'birka-20261207T204127Z', 'birka-20261207T204145Z', 'birka-20261207T204200Z']

Nights later than the one restored, as their manifests describe them: {'birka-20261207T204200Z': {'alembic_revision': None, 'rows': 0}}

- held: after the block, restoring for real's step 1 on the owner's computer still picks the night restored (['birka-20261207T204145Z'])

**Step 9 on the same server: what the watcher says before a night runs here** — ran (exit 1, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status; echo "exit $?"
```

```
Container birka-restore-check-db-1 Running 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-backup-watch-run-0cd814432f66 Creating 
 Container birka-restore-check-backup-watch-run-0cd814432f66 Created 
{"state": "NOT_SET_UP", "checked_at": "2026-12-07T20:42:19.957204+00:00", "latest": null}
```

**Step 9: the restored server's first night, and the watcher's status** — ran (exit 0, 4.1 s)

```sh
docker compose --profile ops run --rm ops
cat backups/last-run.json; echo
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-restore-check-db-1 Running 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-ops-run-88e6ffedfcd5 Creating 
 Container birka-restore-check-ops-run-88e6ffedfcd5 Created 
{"started_at": "2026-12-07T20:42:21.719817+00:00", "ok": true, "problems": [], "archive": "birka-20261207T204221Z.dump.age", "bytes": 377709, "rows": 195, "drill": {"ok": true, "restore_seconds": 0.206, "failed": [], "dropped_leftovers": []}, "pruned": [], "finished_at": "2026-12-07T20:42:22.248773+00:00"}
{
  "started_at": "2026-12-07T20:42:21.719817+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261207T204221Z.dump.age",
  "bytes": 377709,
  "rows": 195,
  "drill": {
    "ok": true,
    "restore_seconds": 0.206,
    "failed": [],
    "dropped_leftovers": []
  },
  "pruned": [],
  "finished_at": "2026-12-07T20:42:22.248773+00:00"
}
 Container birka-restore-check-db-1 Running 
 Container birka-restore-check-db-1 Waiting 
 Container birka-restore-check-db-1 Healthy 
 Container birka-restore-check-backup-watch-run-18046e7b4364 Creating 
 Container birka-restore-check-backup-watch-run-18046e7b4364 Created 
{"state": "OK", "checked_at": "2026-12-07T20:42:24.041554+00:00", "latest": {"finished_at": "2026-12-07T20:42:22.248773+00:00", "ok": true, "archive": "birka-20261207T204221Z.dump.age", "problems": []}}
```

- held: a sale on the restored server (201)

**birka.dump deleted** — held (exit 0, 0.1 s)

```sh
rm backups/birka.dump
```

```

```

**Removed** — ran (exit 0, 1.0 s)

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
 Volume birka-restore-check_caddy_data Removing 
 Volume birka-restore-check_caddy_config Removing 
 Network birka-restore-check_edge Removing 
 Volume birka-restore-check_web_dist Removing 
 Volume birka-restore-check_db_data Removing 
 Network birka-restore-check_default Removing 
 Volume birka-restore-check_caddy_data Removed 
 Volume birka-restore-check_web_dist Removed 
 Volume birka-restore-check_db_data Removed 
 Volume birka-restore-check_caddy_config Removed 
 Network birka-restore-check_edge Removed 
 Network birka-restore-check_default Removed
```

This project's images removed: ['birka-restore-check-api', 'birka-restore-check-backup-watch', 'birka-restore-check-ops', 'birka-restore-check-web']

## Findings

None.
