# A harder update, by the Ukrainian page — next

Started 2026-12-23 00:39:18 EET. Releases: {'base': 'd085b0d', 'next': '4cb50bc', 'broken': '6667e8a'}. Test secrets, the tests' fake bot token; no way out but Caddy's loopback.

# The shop, installed and used on `d085b0d`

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

**Install steps 3, 4 and 8's directory** — held (exit 0, 12.5 s)

```sh
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready; echo
```

```
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-backup-watch-1 Started 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-web-1 Exited 
 Container birka-harder-updates-caddy-1 Starting 
 Container birka-harder-updates-caddy-1 Started 
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58444 
{"status":"ready"}
```

**Install steps 6 and 7** — held (exit 0, 1.8 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER
```

```
 Container birka-harder-updates-api-run-0e855575a424 Created 
seed complete for organization 22a16218-371d-4eee-ab17-9464e261ff65
 Container birka-harder-updates-api-run-4e5226babba2 Creating 
 Container birka-harder-updates-api-run-4e5226babba2 Created 
2026-12-22 22:39:34 [info     ] people.granted                 [app.modules.identity.people] membership_id=a7e5fbb4-f0f4-42e4-b349-465f2085acfa role=SELLER
granted: 700000402 is SELLER in MAIN
```

- held: a sale before anything moves (201)

# An update whose migration fails: `d085b0d` → `6667e8a`

**Блок «Нова версія», до рядка, де він зупиняється** — ran (exit 1, 12.4 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # копія, перш ніж щось змінити
git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka checkout 6667e8a   # не вдалося — зупиніться
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # образи релізу; не вдалося — зупиніться
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # не вдалося — зупиніться
```

```
    ret = self._execute_context(
          ^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py", line 1848, in _execute_context
    return self._exec_single_context(
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py", line 1988, in _exec_single_context
    self._handle_dbapi_exception(
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py", line 2365, in _handle_dbapi_exception
    raise sqlalchemy_exception.with_traceback(exc_info[2]) from e
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/base.py", line 1969, in _exec_single_context
    self.dialect.do_execute(
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/engine/default.py", line 952, in do_execute
    cursor.execute(statement, parameters)
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 585, in execute
    self._adapt_connection.await_(
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py", line 132, in await_only
    return current.parent.switch(awaitable)  # type: ignore[no-any-return,attr-defined] # noqa: E501
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py", line 196, in greenlet_spawn
    value = await result
            ^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 563, in _prepare_and_execute
    self._handle_exception(error)
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 513, in _handle_exception
    self._adapt_connection._handle_exception(error)
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/dialects/postgresql/asyncpg.py", line 797, in _handle_exception
    raise translated_error from error
sqlalchemy.exc.DBAPIError: (sqlalchemy.dialects.postgresql.asyncpg.Error) <class 'asyncpg.exceptions.DivisionByZeroError'>: division by zero
[SQL: SELECT 1 / 0]
(Background on this error at: https://sqlalche.me/e/20/dbapi)
```

- held: the migration fails, and says why

**The database's revision** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

- held: the database is unchanged

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
d085b0d
```

- held: the old version runs on

- held: a sale after the failed update (201)

**Повернути код: блок «Лише код»** — held (exit 0, 3.2 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka checkout d085b0d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready
```

```
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-harder-updates-ops Built 
 Container birka-harder-updates-backup-watch-1 Running 
 Container birka-harder-updates-caddy-1 Running 
 Container birka-harder-updates-db-1 Running 
 Container birka-harder-updates-api-1 Running 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-web-1 Exited 
{"status":"ready"}
```

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
d085b0d
```

- held: the code put back; nothing lost

# The next release, with its migration: `d085b0d` → `4cb50bc`

**Блок «Нова версія»** — held (exit 0, 18.3 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # копія, перш ніж щось змінити
git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka checkout 4cb50bc   # не вдалося — зупиніться
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # образи релізу; не вдалося — зупиніться
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # не вдалося — зупиніться
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # права, і на нові таблиці
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready   # поки API стартує — 502
```

```
 Container birka-harder-updates-web-1 Recreated 
 Container birka-harder-updates-backup-watch-1 Recreated 
 Container birka-harder-updates-api-1 Recreated 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-backup-watch-1 Started 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-web-1 Exited 
curl: (56) The requested URL returned error: 502
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
4cb50bc
```

**The database's revision** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0042_next_release
```

- held: updated, the schema at `0042`

- held: nothing lost

- held: a sale on the next release (201)

# Back by the code alone: the schema stays ahead

**Блок «Лише код»** — held (exit 0, 7.0 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka checkout d085b0d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready
```

```
 Container birka-harder-updates-backup-watch-1 Recreate 
 Container birka-harder-updates-web-1 Recreated 
 Container birka-harder-updates-backup-watch-1 Recreated 
 Container birka-harder-updates-api-1 Recreated 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-backup-watch-1 Started 
 Container birka-harder-updates-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
d085b0d
```

**The database's revision** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0042_next_release
```

- held: `d085b0d` runs on `0042`

**Ready?** — ran (exit 0, 0.0 s)

```sh
curl -ks https://localhost:58444/api/v1/ready; echo
```

```
{"status":"ready"}
```

- held: and is ready: `{"status":"ready"}`

- held: nothing lost

- held: a sale by the old code on the new schema (201)

# Forward again, then back by code and schema

**Блок «Нова версія» ще раз** — held (exit 0, 11.2 s)

```sh
cd ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka/infra
docker compose --profile ops run --rm ops                 # копія, перш ніж щось змінити
git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka checkout 4cb50bc   # не вдалося — зупиніться
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # образи релізу; не вдалося — зупиніться
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # не вдалося — зупиніться
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # права, і на нові таблиці
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready   # поки API стартує — 502
```

```
 Container birka-harder-updates-web-1 Recreate 
 Container birka-harder-updates-web-1 Recreated 
 Container birka-harder-updates-backup-watch-1 Recreated 
 Container birka-harder-updates-api-1 Recreated 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-backup-watch-1 Started 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**Де записано міграцію** — held (exit 0, 0.0 s)

```sh
grep -H alembic_revision backups/birka-*Z.json
```

```
backups/birka-20261222T223936Z.json:  "alembic_revision": "0041_first_days_mark",
backups/birka-20261222T223952Z.json:  "alembic_revision": "0041_first_days_mark",
backups/birka-20261222T224019Z.json:  "alembic_revision": "0042_next_release",
```

The nights beside the copies name: ['0041_first_days_mark', '0041_first_days_mark', '0042_next_release']

The newest night before this update names `0042_next_release`: after going back by the code alone the schema had stayed at `0042`, so the page's «the newest before the update» is not the old release's own. The old release's is `0041_first_days_mark`, from the first update's night.

- held: the first update's own night names `0041`

**Something only `0042` holds** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
UPDATE store SET rehearsed_note = 'only 0042 holds it' WHERE code = 'MAIN';
SQL
```

```
UPDATE 1
```

**Блок «Код і схема», до рядка, де він відмовляє** — ran (exit 1, 3.2 s)

```sh
docker compose --profile ops run --rm ops       # спершу копія
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0041_first_days_mark   # відмовляє — зупиніться
```

```
    run_migrations_online()
  File "/app/migrations/env.py", line 70, in run_migrations_online
    asyncio.run(_run_async_migrations())
  File "/usr/local/lib/python3.12/asyncio/runners.py", line 195, in run
    return runner.run(main)
           ^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/asyncio/runners.py", line 118, in run
    return self._loop.run_until_complete(task)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/asyncio/base_events.py", line 691, in run_until_complete
    return future.result()
           ^^^^^^^^^^^^^^^
  File "/app/migrations/env.py", line 65, in _run_async_migrations
    await connection.run_sync(_do_run_migrations)
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/ext/asyncio/engine.py", line 888, in run_sync
    return await greenlet_spawn(
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/sqlalchemy/util/_concurrency_py3k.py", line 203, in greenlet_spawn
    result = context.switch(value)
             ^^^^^^^^^^^^^^^^^^^^^
  File "/app/migrations/env.py", line 55, in _do_run_migrations
    context.run_migrations()
  File "<string>", line 8, in run_migrations
  File "/usr/local/lib/python3.12/site-packages/alembic/runtime/environment.py", line 970, in run_migrations
    self.get_context().run_migrations(**kw)
  File "/usr/local/lib/python3.12/site-packages/alembic/runtime/migration.py", line 616, in run_migrations
    step.migration_fn(**kw)
  File "/app/migrations/versions/0042_next_release.py", line 18, in downgrade
    raise RuntimeError("0041 cannot hold a store's note: going back would lose it")
RuntimeError: 0041 cannot hold a store's note: going back would lose it
```

- held: the downgrade refuses, and says why

**The database's revision** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0042_next_release
```

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
4cb50bc
```

- held: nothing changed: the new version runs on, as the page says

- held: a sale after the refusal (201)

**It is let go** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
UPDATE store SET rehearsed_note = NULL;
SQL
```

```
UPDATE 2
```

**Блок «Код і схема»** — held (exit 0, 9.5 s)

```sh
docker compose --profile ops run --rm ops       # спершу копія
docker compose --profile ops run --rm --no-deps ops alembic downgrade 0041_first_days_mark   # відмовляє — зупиніться
git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka checkout d085b0d
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-harder-1223/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # не вдалося — повторюйте: доти новий код працює на старій схемі
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58444/api/v1/ready
```

```
 Container birka-harder-updates-api-1 Recreate 
 Container birka-harder-updates-web-1 Recreated 
 Container birka-harder-updates-backup-watch-1 Recreated 
 Container birka-harder-updates-api-1 Recreated 
 Container birka-harder-updates-db-1 Waiting 
 Container birka-harder-updates-web-1 Starting 
 Container birka-harder-updates-db-1 Healthy 
 Container birka-harder-updates-api-1 Starting 
 Container birka-harder-updates-backup-watch-1 Starting 
 Container birka-harder-updates-web-1 Started 
 Container birka-harder-updates-web-1 Waiting 
 Container birka-harder-updates-api-1 Started 
 Container birka-harder-updates-backup-watch-1 Started 
 Container birka-harder-updates-web-1 Exited 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

**The release that runs** — held (exit 0, 0.1 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
d085b0d
```

**The database's revision** — held (exit 0, 0.1 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT version_num FROM alembic_version;
SQL
```

```
0041_first_days_mark
```

- held: `d085b0d` on `0041` again

- held: nothing lost

- held: a sale at the end (201)

**Removed** — ran (exit 0, 1.4 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Network birka-harder-updates_outside Removed 
 Network birka-harder-updates_data Removed 
 Network birka-harder-updates_edge Removed
```

## Findings

None.
