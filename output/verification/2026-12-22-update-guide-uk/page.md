# The Ukrainian page, followed — page

Started 2026-12-22 23:26:07 EET. Test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

# The shop, installed and used on `5a07375`

**Install step 2** — held (exit 0, 0.0 s)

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

**Install steps 3, 4 and 8's directory** — held (exit 0, 15.2 s)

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

**Install steps 6 and 7** — held (exit 0, 1.7 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER
```

```
 Container birka-edge-check-api-run-a86b0b21b6e2 Created 
seed complete for organization 30ed1a68-197d-4e71-a9db-177718ef5f92
 Container birka-edge-check-api-run-bddcb0ac9051 Creating 
 Container birka-edge-check-api-run-bddcb0ac9051 Created 
2026-12-22 21:26:26 [info     ] people.granted                 [app.modules.identity.people] membership_id=a3c4de72-2e01-4922-b48c-47c7524b4fc0 role=SELLER
granted: 700000402 is SELLER in MAIN
```

- held: a sale before anything moves (201)

# 1. Нова версія: `5a07375` → `5427c94`

**Блок «Нова версія»** — held (exit 0, 15.2 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # копія, перш ніж щось змінити
git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka checkout 5427c94   # не вдалося — зупиніться
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # образи релізу; не вдалося — зупиніться
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # не вдалося — зупиніться
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # права, і на нові таблиці
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready   # поки API стартує — 502
```

```
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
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

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
5427c94
```

- held: the release that runs is `5427c94`

- held: nothing lost

**Правила впорядкування** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -Atc "SELECT datcollversion = pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database()"'   # t
```

```
t
```

- held: the question answers `t`

**Індекси заново (не було потреби, але блок має працювати)** — held (exit 0, 1.5 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka/infra
docker compose stop api backup-watch
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -v ON_ERROR_STOP=1 -c "REINDEX DATABASE" -c "ALTER DATABASE \"$POSTGRES_DB\" REFRESH COLLATION VERSION"'
docker compose up -d
```

```
 Container birka-edge-check-api-1 Stopped 
REINDEX
ALTER DATABASE
NOTICE:  version has not changed
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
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
```

**Правила впорядкування ще раз** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -Atc "SELECT datcollversion = pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database()"'   # t
```

```
t
```

- held: `t` after it too

- held: a sale on the new version (201)

# 2. Назад, лише код: `5427c94` → `5a07375`

**Блок «Лише код»** — held (exit 0, 6.3 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka/infra
git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka checkout 5a07375
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready
```

```
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Starting 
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

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
5a07375
```

- held: the release that runs is `5a07375`

- held: nothing lost

- held: a sale on the old version (201)

# Знову нова версія, тоді назад кодом і схемою

**Блок «Нова версія» ще раз** — held (exit 0, 9.9 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # копія, перш ніж щось змінити
git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka checkout 5427c94   # не вдалося — зупиніться
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # образи релізу; не вдалося — зупиніться
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # не вдалося — зупиніться
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # права, і на нові таблиці
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready   # поки API стартує — 502
```

```
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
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

**Де записано міграцію** — held (exit 0, 0.1 s)

```sh
grep -H alembic_revision backups/birka-*Z.json
```

```
backups/birka-20261222T212628Z.json:  "alembic_revision": "0041_first_days_mark",
backups/birka-20261222T212654Z.json:  "alembic_revision": "0041_first_days_mark",
```

- held: the page's `grep` names the revision: `0041_first_days_mark`

**Блок «Код і схема»** — held (exit 0, 8.8 s)

```sh
docker compose --profile ops run --rm ops       # спершу копія
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0041_first_days_mark   # відмовляє — зупиніться
git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka checkout 5a07375
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-guide-1222/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # не вдалося — повторюйте: доти новий код працює на старій схемі
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready
```

```
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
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

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
5a07375
```

- held: the release that runs is `5a07375`

- held: nothing lost

- held: a sale after it (201)

**Removed** — ran (exit 0, 1.4 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Network birka-edge-check_default Removed 
 Network birka-edge-check_outside Removed 
 Network birka-edge-check_edge Removed
```

## Findings

None.
