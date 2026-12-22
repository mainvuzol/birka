# Rehearsal: images moved under a shop's data — fetch-first

Started 2026-12-22 22:33:06 EET. Test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.

# The shop, installed and used on `ae19a2e`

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

**Install steps 3, 4 and 8's directory** — held (exit 0, 14.6 s)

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
 Container birka-edge-check-api-run-5aa3204f3755 Created 
seed complete for organization 1b32202d-38db-4c05-b2a4-9dd90e6d2c1d
 Container birka-edge-check-api-run-f1e40ec5eebf Creating 
 Container birka-edge-check-api-run-f1e40ec5eebf Created 
2026-12-22 20:33:24 [info     ] people.granted                 [app.modules.identity.people] membership_id=acf8835d-3c6b-4e7e-a526-6c609fb26046 role=SELLER
granted: 700000402 is SELLER in MAIN
```

- held: a sale before anything moves (201)

**What runs before the update** — held (exit 0, 0.3 s)

```sh
for s in db api caddy backup-watch; do echo $s $(docker compose ps -q $s); done
```

```
db e9214707afe55de1065270ff5c0af056cf1b72afcae59da8b0e479cfbc44b0cf
api 709a18406eba2a28f969d5b671a9f3e081793bf55dab3361a839b20a3d7788b5
caddy 0d5682e6d95e3cfff964dd639c00729d4c32c582fcadb036dbdb5029bd75ac10
backup-watch 6f52727cd0cfdde5200a67b7843ec19f80806b7f6a581877eff9bc36d17f6bb5
```

- held: before the update, as on a server: `postgres:17-alpine@sha256:84962f84a57fd2e6333d…` is not on this machine

- held: before the update, as on a server: `caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2…` is not on this machine

# The block as the runbook has it now, the registry not answering

**Its first line: a backup now** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops
```

```
 Container birka-edge-check-ops-run-832b173f62cf Creating 
 Container birka-edge-check-ops-run-832b173f62cf Created 
{"started_at": "2026-12-22T20:33:26.661701+00:00", "ok": true, "problems": [], "archive": "birka-20261222T203326Z.dump.age", "bytes": 372454, "rows": 170, "drill": {"ok": true, "restore_seconds": 0.191, "failed": [], "dropped_leftovers": []}, "earlier_checked": 0, "pruned": [], "finished_at": "2026-12-22T20:33:27.171695+00:00"}
```

**The rest of it** — ran (exit 1, 0.5 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka checkout 5a07375
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
Previous HEAD position was ae19a2e fix(lists, backup): four more lists read past 10 000 rows; re-check and months of keeping rehearsed (#323)
HEAD is now at 5a07375 ci, docs(release): CI's actions on Node 24, the journeys' database in memory; speed, install and restore on the refreshed images (#325)
 Image caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 Pulling 
 Image 127.0.0.1:9/postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325 Pulling 
 Image 127.0.0.1:9/postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325 Error failed to resolve reference "127.0.0.1:9/postgres@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": failed to do request: Head "https://127.0.0.1:9/v2/postgres/manifests/sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": dial tcp 127.0.0.1:9: connect: connection refused
 Image caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0 Interrupted 
Error response from daemon: failed to resolve reference "127.0.0.1:9/postgres@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": failed to do request: Head "https://127.0.0.1:9/v2/postgres/manifests/sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": dial tcp 127.0.0.1:9: connect: connection refused
Error response from daemon: failed to resolve reference "127.0.0.1:9/postgres@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": failed to do request: Head "https://127.0.0.1:9/v2/postgres/manifests/sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325": dial tcp 127.0.0.1:9: connect: connection refused
```

- held: it stops (exit 1)

- held: at the fetch: nothing was built, no migration and no change of the role ran

**What runs after it** — held (exit 0, 0.3 s)

```sh
for s in db api caddy backup-watch; do echo $s $(docker compose ps -q $s); done
```

```
db e9214707afe55de1065270ff5c0af056cf1b72afcae59da8b0e479cfbc44b0cf
api 709a18406eba2a28f969d5b671a9f3e081793bf55dab3361a839b20a3d7788b5
caddy 0d5682e6d95e3cfff964dd639c00729d4c32c582fcadb036dbdb5029bd75ac10
backup-watch 6f52727cd0cfdde5200a67b7843ec19f80806b7f6a581877eff9bc36d17f6bb5
```

- held: not one container was touched

- held: the shops noticed nothing: away for 0.0 s

- held: stock, sales and the debt are as they were

- held: a sale meanwhile, on the old version (201)

# The same block again, the registry back; then back by code alone

**A new version (server runbook), whole** — held (exit 0, 34.2 s)

```sh
docker compose --profile ops run --rm ops                 # a backup now
git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka checkout 5a07375
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
#16 exporting manifest sha256:27f5a1e574f9d39b9acde58913dbecd8021114c06c056d1f7ef2dc4f3b4fd2d0 done
#16 exporting config sha256:33305733204513105dda2d6ac985b3dce440fd447eee77db52f3a90edf651f63 done
#16 exporting attestation manifest sha256:bd94808fc2aa30aea21c70745dedc5afb427e5e8d470ec4ba8bd270e668de8f5 done
#16 exporting manifest list sha256:4b38cf7c8a061534ec21a8fe553a1b3c065d15bcfec79092f35dad49d6346253 done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 unpacking to docker.io/library/birka-edge-check-ops:latest
#16 unpacking to docker.io/library/birka-edge-check-ops:latest 0.3s done
#16 DONE 0.4s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Container birka-edge-check-ops-run-13b3c27d8a82 Creating 
 Container birka-edge-check-ops-run-13b3c27d8a82 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-edge-check-ops-run-e59733adf604 Creating 
 Container birka-edge-check-ops-run-e59733adf604 Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-caddy-1 Recreate 
 Container birka-edge-check-caddy-1 Recreated 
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
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

A phone asking every quarter of a second was refused or unanswered for 18.7 s (11 of 133 times).

- held: both new images were fetched

**The image db runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q db)
```

```
postgres:17-alpine@sha256:84962f84a57fd2e6333de040999ad81cb6497e10bbf428579955fec06c5db325
```

- held: db runs `5a07375`'s image: `postgres:17-alpine@sha256:84962f84a57fd2e6333d…`

**The image caddy runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q caddy)
```

```
caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0
```

- held: caddy runs `5a07375`'s image: `caddy:2-alpine@sha256:003a97808e781aa9f7e75cc2…`

**The versions, said from inside** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db postgres --version
docker compose exec -T caddy caddy version
docker compose exec -T api python --version
docker compose exec -T api printenv BIRKA_RELEASE
```

```
postgres (PostgreSQL) 17.12
v2.11.9 h1:bhZtcRKQOq0fuLvEgCdPYvUxXyGn9kzjG4lh2332DTE=
Python 3.12.16
5a07375
```

- held: PostgreSQL 17.12, Caddy v2.11.9, Python 3.12.16, release `5a07375`

- held: updated, nothing lost

- held: a sale on the new version (201)

- held: as the update's `docker image prune` leaves it: `postgres:17-alpine@sha256:b0f9560a2de083e2cc73…` is not on this machine

- held: as the update's `docker image prune` leaves it: `caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6…` is not on this machine

**Going back, 1 (server runbook)** — held (exit 0, 27.8 s)

```sh
git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka fetch && git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka checkout ae19a2e
export BIRKA_RELEASE=$(git -C ~/.cache/birka-runtime/rehearsal-images-1222/server/srv/birka rev-parse --short HEAD)
docker compose pull db caddy
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
#14 CACHED

#15 [ops 6/6] RUN useradd --create-home --uid 10001 birka && chown -R birka:birka /app
#15 CACHED

#16 exporting to image
#16 exporting layers done
#16 exporting manifest sha256:40d057f6c17559bf564479d328ecc40cca0165d69f11ed3a6dffe1dbc6034101 done
#16 exporting config sha256:0ad90077340a509afba1ba24987d59f2227f5119f3b54c1db6bdfb2ea2d06e61 done
#16 exporting attestation manifest sha256:c7df6b6f4c370de2d1a86b0bc45af82b202fb97db004a829ef58b6a3151ca17a done
#16 exporting manifest list sha256:e5ee720b75c021d43d24e8f5c6f1504de8cd796a66d7de55bbccceb394a07e89 done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 unpacking to docker.io/library/birka-edge-check-ops:latest
#16 unpacking to docker.io/library/birka-edge-check-ops:latest 0.4s done
#16 DONE 0.4s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-db-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-db-1 Recreated 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
 Container birka-edge-check-caddy-1 Recreate 
 Container birka-edge-check-caddy-1 Recreated 
 Container birka-edge-check-db-1 Starting 
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-db-1 Started 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-web-1 Exited 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started 
curl: (56) The requested URL returned error: 502
{"status":"ready"}
```

A phone asking every quarter of a second was refused or unanswered for 8.4 s (34 of 109 times).

**The image db runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q db)
```

```
postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24
```

- held: db runs `ae19a2e`'s image: `postgres:17-alpine@sha256:b0f9560a2de083e2cc73…`

**The image caddy runs** — held (exit 0, 0.1 s)

```sh
docker inspect -f '{{.Config.Image}}' $(docker compose ps -q caddy)
```

```
caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028
```

- held: caddy runs `ae19a2e`'s image: `caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6…`

**The versions, said from inside** — held (exit 0, 0.3 s)

```sh
docker compose exec -T db postgres --version
docker compose exec -T caddy caddy version
docker compose exec -T api python --version
docker compose exec -T api printenv BIRKA_RELEASE
```

```
postgres (PostgreSQL) 17.11
v2.11.6 h1:sWxeamdlCZvcH4qeDz8bB0mdxgfYTeqV7HxOjXyIRas=
Python 3.12.14
ae19a2e
```

- held: PostgreSQL 17.11, Caddy v2.11.6, Python 3.12.14, release `ae19a2e`

- held: back, nothing lost

- held: a sale on the old version again (201)

The app was away for 18.7 s for the update and 8.4 s for going back.

**Removed** — ran (exit 0, 1.3 s)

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
