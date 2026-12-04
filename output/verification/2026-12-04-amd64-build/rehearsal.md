# Rehearsal: the install built from nothing for linux/amd64, an update with its prune, and going back after it

Main at `385188b4`; started 2026-12-04 23:38:39 EET. The new server: `docker:29-dind@sha256:788c403e819858c41171119a6fa32ac79431d3ea5b50596a9712a5a7db5a1679` as the container `birka-edge-check-fresh-server` (Compose project `birka-edge-check`), its own Docker engine with nothing pulled or built, every image in it `linux/amd64` under emulation; this Mac's Docker 29.9.3 on aarch64. Test secrets, the tests' fake bot token; inside the server, no way out of the compose network but Caddy's ports, published on this Mac's loopback only.

This Mac's images before: 12; the dind image not here: pulled for this run, removed after.

The pins, as the repository names them:

- `postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24`
- `caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028`
- `python:3.12.14-slim@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f`
- `node:24-alpine@sha256:ebfe2f90462722a7a4de65e91990e97fe0d401c70e0e762c5b53302f905ec1c1`
- `alpine:3.22@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8`

Docker Hub, before anything: limit `100;w=3600`, left `79;w=3600`.

# Part 1. The install from nothing at main, every image amd64

`git clone` of this checkout stands for the clone from GitHub into /srv/birka (mounted into the server); `git checkout 385188b4`.

The clone's origin is this checkout's history, mounted read-only into the server at /srv/origin.git, for the update's `git fetch`.

The server started (14 s).

**The server's own: git, curl and openssl; its Docker; the platform every command asks for** — held (exit 0, 0.8 s).

```sh
apk add --no-cache git curl openssl > /dev/null
git config --global --add safe.directory /srv/birka
git config --global --add safe.directory /srv/origin.git
docker version --format 'Docker {{.Server.Version}}'
docker compose version
docker info --format '{{.Architecture}}, storage: {{.Driver}}'
echo "DOCKER_DEFAULT_PLATFORM=$DOCKER_DEFAULT_PLATFORM"
```

```
Docker 29.10.1
Docker Compose version v5.8.0
aarch64, storage: overlayfs
DOCKER_DEFAULT_PLATFORM=linux/amd64
```

**Nothing pulled or built yet** — held (exit 0, 0.1 s).

```sh
echo "images: $(docker images -aq | wc -l)"
docker system df --format '{{.Type}}: {{.TotalCount}} ({{.Size}})'
```

```
images: 0
Images: 0 (0B)
Containers: 0 (0B)
Local Volumes: 0 (0B)
Build Cache: 0 (0B)
```

- held: the server's Docker holds no image and no build cache

**amd64 under emulation: the pinned Alpine (the ops image's base) runs here** — held (exit 0, 2.6 s).

```sh
docker run --rm alpine:3.22@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8 uname -m
```

```
Unable to find image 'alpine:3.22@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8' locally
docker.io/library/alpine@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8: Pulling from library/alpine
53f8f5e03afd: Pulling fs layer
0629b44bdb87: Download complete
b2e1ce860133: Download complete
53f8f5e03afd: Download complete
53f8f5e03afd: Pull complete
Digest: sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8
Status: Downloaded newer image for alpine@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8
x86_64
```

- held: an amd64 container runs on this arm64 engine: `uname -m` says x86_64

Docker Hub, after the server's engine started and ran the pinned Alpine: limit `100;w=3600`, left `76;w=3600`; 3 counted since the last mark.

**2. .env from the example** — held (exit 0, 0.1 s).

```sh
cp .env.example .env && chmod 600 .env
```

```

```

**2. POSTGRES_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.1 s).

```sh
openssl rand -base64 32
```

```
(not logged)
```

**2. BIRKA_APP_DB_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.0 s).

```sh
openssl rand -base64 32
```

```
(not logged)
```

**2. BIRKA_SESSION_SECRET: `openssl rand -base64 48`** — held (exit 0, 0.0 s).

```sh
openssl rand -base64 48
```

```
(not logged)
```

**3. `docker compose build`: web, api, backup-watch** — held (exit 0, 29.7 s). The whole output: [build-main.log](build-main.log).

```sh
docker compose build
```

```
#32 exporting manifest list sha256:f880c30993cf04066dfedd84566348f67a501425e9f0ae25918b3a162ff26ff7 done
#32 naming to docker.io/library/birka-edge-check-backup-watch:latest done
#32 DONE 1.9s

#33 [api] resolving provenance for metadata file
#33 DONE 0.0s

#34 [backup-watch] resolving provenance for metadata file
#34 DONE 0.0s
 Image birka-edge-check-web Built 
 Image birka-edge-check-api Built 
 Image birka-edge-check-backup-watch Built
```

**3. `docker compose --profile ops build ops`** — held (exit 0, 51.7 s). The whole output: [build-ops-main.log](build-ops-main.log).

```sh
docker compose --profile ops build ops
```

```
#16 exporting layers
#16 exporting layers 1.2s done
#16 exporting manifest sha256:1d246be909bd48a6e0de3fdfd951c8994cd12225f37ba2b08d2f21d3ae30e21a done
#16 exporting config sha256:1c5a02c714c07b473eec907eaceaf621cba6e7c93877b87f5a99f99560325e76 done
#16 exporting attestation manifest sha256:28a4432eb776ed3669e868991ced8696300cee17531cc44abaec3ccaeb7857a2 done
#16 exporting manifest list sha256:6991d090b9e8db0321d6d8d40cc863fc1cea83e4b9da9519b308be54c6956ac3 done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 DONE 1.2s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built
```

**3. `docker compose up -d --wait db`: PostgreSQL pulled** — held (exit 0, 20.7 s).

```sh
docker compose up -d --wait db
```

```
 f3b07e8a357c Pull complete 0B
 Image postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24 Pulled 
 Network birka-edge-check_default Creating 
 Volume birka-edge-check_db_data Creating 
 Volume birka-edge-check_db_data Created 
 Network birka-edge-check_default Created 
 Container birka-edge-check-db-1 Creating 
 Container birka-edge-check-db-1 Created 
 Container birka-edge-check-db-1 Starting 
 Container birka-edge-check-db-1 Started 
 Container birka-edge-check-db-1 Waiting 
 Container birka-edge-check-db-1 Healthy
```

**3. Migration, check, the app's role** — held (exit 0, 4.8 s).

```sh
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops alembic check
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
```

```
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.tables
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.types
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.constraints
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.defaults
INFO  [alembic.runtime.plugins] setting up autogenerate plugin alembic.autogenerate.comments
No new upgrade operations detected.
 Container birka-edge-check-ops-run-60608ffe09bb Creating 
 Container birka-edge-check-ops-run-60608ffe09bb Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

- held: `alembic check` finds nothing; `scripts.app_role` creates birka_app

**8. The backups' directory** — held (exit 0, 0.0 s).

```sh
mkdir -p backups   # `&& sudo chown 10001 backups` on a server; Docker Desktop's sharing needs none
```

```

```

**4. `docker compose up -d`: Caddy pulled** — held (exit 0, 5.6 s).

```sh
docker compose up -d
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
 Container birka-edge-check-caddy-1 Starting 
 Container birka-edge-check-caddy-1 Started
```

**4. The health and readiness checks (`-k`: the local certificate)** — held (exit 0, 4.3 s).

```sh
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/health; echo
curl -kfsS https://localhost:58443/api/v1/ready; echo
```

```
curl: (35) Send failure: Broken pipe
curl: (22) The requested URL returned error: 502
{"status":"ok","environment":"production"}
{"status":"ready"}
```

- held: healthy and ready

**Every image the server built, its platform; the API's and the database's machine** — held (exit 0, 0.1 s).

```sh
for i in birka-edge-check-api birka-edge-check-web birka-edge-check-backup-watch birka-edge-check-ops; do
  echo "$i $(docker image inspect --format '{{.Os}}/{{.Architecture}}' $i)"
done
docker compose exec -T api uname -m
docker compose exec -T db uname -m
```

```
birka-edge-check-api linux/amd64
birka-edge-check-web linux/amd64
birka-edge-check-backup-watch linux/amd64
birka-edge-check-ops linux/amd64
x86_64
x86_64
```

- held: every image built is linux/amd64; the API and PostgreSQL run as x86_64

**What the server pulled, by digest** — held (exit 0, 0.1 s).

```sh
docker images --digests --format '{{.Repository}}:{{.Tag}} {{.Digest}} {{.Size}}'
```

```
birka-edge-check-ops:latest sha256:6991d090b9e8db0321d6d8d40cc863fc1cea83e4b9da9519b308be54c6956ac3 435MB
birka-edge-check-api:latest sha256:db206da881c65ccbd8cff8c7938243c6461d0bc20cf1500f1fc4d550349456be 337MB
birka-edge-check-backup-watch:latest sha256:f880c30993cf04066dfedd84566348f67a501425e9f0ae25918b3a162ff26ff7 337MB
birka-edge-check-web:latest sha256:18eb85c1950180f11febe2bed138ff319e70be3e6adc5e9bfdc03f360026e8c0 14.3MB
caddy:<none> sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028 93MB
postgres:<none> sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24 424MB
alpine:<none> sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8 12.8MB
```

- held: PostgreSQL and Caddy held by their pinned digests

Docker Hub, after the install from nothing: limit `100;w=3600`, left `71;w=3600`; 5 counted since the last mark.

**6-7. The owner and the places; Оксана and Дарина, sellers of MAIN** — held (exit 0, 3.6 s).

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000402 --store MAIN --role SELLER --name "Оксана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000406 --store MAIN --role SELLER --name "Дарина"
```

```
Container birka-edge-check-api-run-437162824ed9 Creating 
 Container birka-edge-check-api-run-437162824ed9 Created 
seed complete for organization fb945d70-36fb-4394-b487-0ea420bfaa5d
 Container birka-edge-check-api-run-cea6493701b4 Creating 
 Container birka-edge-check-api-run-cea6493701b4 Created 
2026-12-04 21:41:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=c766535c-e53e-4794-9454-794637fd37ef role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-a71f1c7c09b6 Creating 
 Container birka-edge-check-api-run-a71f1c7c09b6 Created 
2026-12-04 21:41:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=e634ed31-7df0-465c-83ec-de2b7f6317ee role=SELLER
granted: 700000406 is SELLER in MAIN
```

- held: the owner signs in through Caddy on this Mac's loopback and adds a model on the amd64 API (200, 201)

# Part 2. Going back by the code alone to `7d6835db`, so an update has an old release to leave

**Going back, 1: the code alone, to `7d6835db` (its own locks, amd64)** — held (exit 0, 84.8 s). The whole output: [build-old.log](build-old.log).

```sh
git -C /srv/birka checkout -q 7d6835db
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
```

```
 Container birka-edge-check-web-1 Starting 
 Container birka-edge-check-db-1 Healthy 
 Container birka-edge-check-api-1 Starting 
 Container birka-edge-check-backup-watch-1 Starting 
 Container birka-edge-check-web-1 Started 
 Container birka-edge-check-web-1 Waiting 
 Container birka-edge-check-api-1 Started 
 Container birka-edge-check-backup-watch-1 Started 
 Container birka-edge-check-web-1 Exited 
curl: (22) The requested URL returned error: 502
curl: (22) The requested URL returned error: 502
{"status":"ready"}
```

**What the API runs, and the schema** — held (exit 0, 0.2 s).

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
7d6835db
0041_first_days_mark
```

- held: the API runs `7d6835db`

Docker Hub, after `7d6835db` was built: limit `100;w=3600`, left `71;w=3600`; 0 counted since the last mark.

# Part 3. A new version, the block whole, its prune run

**The server's images and disk before the update** — held (exit 0, 0.2 s).

```sh
echo "images: $(docker images -q | wc -l), dangling: $(docker images -qf dangling=true | wc -l)"
docker images --format '{{.Repository}}:{{.Tag}} {{.ID}} {{.Size}}'
docker system df --format '{{.Type}}: {{.TotalCount}} ({{.Size}}, reclaimable {{.Reclaimable}})'
```

```
images: 7, dangling: 0
birka-edge-check-ops:latest c772ab8f8786 95.7MB
birka-edge-check-backup-watch:latest fc7b36f29ae6 336MB
birka-edge-check-api:latest c70a50c3acba 336MB
birka-edge-check-web:latest 04379657ac73 13.6MB
caddy:<none> 881bbc60f998 93MB
postgres:<none> b0f9560a2de0 424MB
alpine:<none> 5291449c3df7 12.8MB
Images: 7 (887.4MB, reclaimable -2.329e+08B (-26%))
Containers: 5 (36.86kB, reclaimable 8.192kB (22%))
Local Volumes: 4 (54.73MB, reclaimable 0B (0%))
Build Cache: 55 (1.287GB, reclaimable 840.8MB)
```

**A new version, `7d6835db` → `385188b4`, the block whole** — held (exit 0, 15.5 s). The whole output: [update-prune.log](update-prune.log).

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C /srv/birka fetch && git -C /srv/birka checkout 385188b4
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
docker image prune -f && docker builder prune -f --filter until=720h   # what the old images left
```

```
#16 exporting manifest list sha256:6db5ebe444b0683880f82908e22825fb7ae33d88594d87b45106e22ffdc8a652 done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Container birka-edge-check-ops-run-8b0bec3a6021 Creating 
 Container birka-edge-check-ops-run-8b0bec3a6021 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
 Container birka-edge-check-ops-run-a73554c6565a Creating 
 Container birka-edge-check-ops-run-a73554c6565a Created 
birka_app: password set
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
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
curl: (22) The requested URL returned error: 502
curl: (22) The requested URL returned error: 502
{"status":"ready"}
Total reclaimed space: 0B
Total:	0B
```

**The server's images and disk after it** — held (exit 0, 0.1 s).

```sh
echo "images: $(docker images -q | wc -l), dangling: $(docker images -qf dangling=true | wc -l)"
docker images --format '{{.Repository}}:{{.Tag}} {{.ID}} {{.Size}}'
docker system df --format '{{.Type}}: {{.TotalCount}} ({{.Size}}, reclaimable {{.Reclaimable}})'
```

```
images: 7, dangling: 0
birka-edge-check-ops:latest 6db5ebe444b0 435MB
birka-edge-check-backup-watch:latest 26bb45ff0c11 337MB
birka-edge-check-api:latest 449e223b32e9 337MB
birka-edge-check-web:latest 7433bc068118 14.3MB
caddy:<none> 881bbc60f998 93MB
postgres:<none> b0f9560a2de0 424MB
alpine:<none> 5291449c3df7 12.8MB
Images: 7 (973.7MB, reclaimable 105.8MB (10%))
Containers: 5 (36.86kB, reclaimable 8.192kB (22%))
Local Volumes: 4 (71.57MB, reclaimable 0B (0%))
Build Cache: 55 (1.292GB, reclaimable 844MB)
```

**What the API runs, and the schema** — held (exit 0, 0.1 s).

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
385188b4
0041_first_days_mark
```

- held: the API runs `385188b4`; the update's backup `['birka-20261204T214246Z']`; the prune ran: the rebuilt images replaced the old ones and left none dangling (`images: 7, dangling: 0` → `images: 7, dangling: 0`), so the image prune deleted nothing (['0B']); the build cache, none of it 30 days old, stays (`Build Cache: 55 (1.287GB, reclaimable 840.8MB)` → `Build Cache: 55 (1.292GB, reclaimable 844MB)`)

- held: PostgreSQL and Caddy, in use, stay

Docker Hub, after the update and its prune: limit `100;w=3600`, left `71;w=3600`; 0 counted since the last mark.

# Part 4. After the backup the update took: a lost phone's sign-ins ended, a seller taken out, a store blocked

- held: Оксана's phone and Дарина's signed in, after the backup

**Оксана's phone lost: every sign-in of Оксана's ended; Дарина taken out of MAIN, the last store Дарина had** — held (exit 0, 2.4 s).

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 --store MAIN
```

```
Container birka-edge-check-api-run-f6b05a35ed42 Creating 
 Container birka-edge-check-api-run-f6b05a35ed42 Created 
2026-12-04 21:43:01 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=89cf32b3-692a-43cb-ba89-33b910bd65ef
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-edge-check-api-run-a322f8317bf1 Creating 
 Container birka-edge-check-api-run-a322f8317bf1 Created 
2026-12-04 21:43:02 [info     ] people.removed                 [app.modules.identity.people] membership_id=e634ed31-7df0-465c-83ec-de2b7f6317ee sign_ins_ended=True
removed: 700000406 from MAIN
```

- held: the lost phone's token is refused (401); Дарина cannot sign in (401)

- held: the owner blocks «Магазин у ТЦ» (`POST /stores/{id}/state`, what «Магазини» sends): BLOCKED

# Part 5. Going back whole, after the prune: the backup `birka-20261204T214246Z`, on the same server

**The owner's computer collects the nights** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-amd64-1204/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-amd64-1204/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
1 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

- held: restoring for real's steps 1-2: collected, opened with the owner's key, its SHA-256 equals `archive_sha256`; it names `0041_first_days_mark`

**Access changed since the backup, listed while the database being left can be read (proposed beside restoring's step 7)** — held (exit 0, 0.1 s).

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT a.created_at, a.action, s.name AS store_changed, a.after
FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '2026-12-04 21:42:46+00'
ORDER BY a.created_at;
SQL
```

```
2026-12-04 21:43:01.587102+00|people.signed_out||{"session_epoch": 1, "telegram_user_id": 700000402}
2026-12-04 21:43:02.748307+00|people.removed||{"role": "SELLER", "store": "MAIN", "active": false, "telegram_user_id": 700000406}
2026-12-04 21:43:02.963501+00|store.blocked|Магазин у ТЦ|{"state": "BLOCKED"}
```

- held: the audit log names the three changes since the backup: Оксана's sign-out, Дарина's removal, «Магазин у ТЦ» blocked, by its name

**Going back, 3, on the same server (server runbook), the block, after the update's prune** — held (exit 0, 18.8 s). The whole output: [goback-whole.log](goback-whole.log).

```sh
docker compose --profile ops run --rm ops       # the state being left, kept too
git -C /srv/birka checkout -q 7d6835db   # the code the backup was taken with
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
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
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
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
curl: (22) The requested URL returned error: 502
curl: (22) The requested URL returned error: 502
{"status":"ready"}
```

**What the API runs, and the schema** — held (exit 0, 0.2 s).

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
7d6835db
0041_first_days_mark
```

- held: the API runs `7d6835db` on the backup's schema, `0041` (the code alone had left it there)

- held: the previous release built again from the build cache the prune kept: each of its 8 RUN steps CACHED (19 s for the whole block)

Docker Hub, after going back whole: limit `100;w=3600`, left `71;w=3600`; 0 counted since the last mark.

The lost phone's token after the restore: 200; Дарина signing in: 200; «Магазин у ТЦ»: ACTIVE.

- held: the restore brings back what the backup held: the lost phone's sign-in works again, Дарина signs in again, and «Магазин у ТЦ» trades again — the three changes since the backup are undone

**Each change listed, made again with the owner's word: the people's two** — held (exit 0, 2.4 s).

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by 700000401 --telegram-user-id 700000402
docker compose run --rm --no-deps api python -m scripts.people remove \
  --approved-by 700000401 --telegram-user-id 700000406 --store MAIN
```

```
Container birka-edge-check-api-run-4242b6e49b48 Creating 
 Container birka-edge-check-api-run-4242b6e49b48 Created 
2026-12-04 21:43:24 [info     ] people.signed_out              [app.modules.identity.people] session_epoch=1 user_id=89cf32b3-692a-43cb-ba89-33b910bd65ef
signed out: 700000402, every sign-in ended, 1 role(s) kept; for a lost phone, also end its Telegram session (Telegram > Settings > Devices)
 Container birka-edge-check-api-run-3eb34b175ebb Creating 
 Container birka-edge-check-api-run-3eb34b175ebb Created 
2026-12-04 21:43:25 [info     ] people.removed                 [app.modules.identity.people] membership_id=e634ed31-7df0-465c-83ec-de2b7f6317ee sign_ins_ended=True
removed: 700000406 from MAIN
```

- held: made again: the lost phone refused, Дарина out, «Магазин у ТЦ» blocked on «Магазини» (BLOCKED)

**birka.dump deleted** — held (exit 0, 0.0 s).

```sh
rm backups/birka.dump
```

```

```

# Part 6. Fixed forward, the block whole, its prune again

**A new version, `7d6835db` → `385188b4`, the block whole** — held (exit 0, 14.9 s). The whole output: [update-again.log](update-again.log).

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C /srv/birka fetch && git -C /srv/birka checkout 385188b4
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
docker image prune -f && docker builder prune -f --filter until=720h   # what the old images left
```

```
the database: connect only, no temporary tables
 Container birka-edge-check-caddy-1 Running 
 Container birka-edge-check-db-1 Running 
 Container birka-edge-check-api-1 Recreate 
 Container birka-edge-check-backup-watch-1 Recreate 
 Container birka-edge-check-web-1 Recreate 
 Container birka-edge-check-web-1 Recreated 
 Container birka-edge-check-backup-watch-1 Recreated 
 Container birka-edge-check-api-1 Recreated 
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
curl: (22) The requested URL returned error: 502
curl: (22) The requested URL returned error: 502
{"status":"ready"}
Total reclaimed space: 0B
Total:	0B
```

**The server's images and disk at the end** — held (exit 0, 0.1 s).

```sh
echo "images: $(docker images -q | wc -l), dangling: $(docker images -qf dangling=true | wc -l)"
docker images --format '{{.Repository}}:{{.Tag}} {{.ID}} {{.Size}}'
docker system df --format '{{.Type}}: {{.TotalCount}} ({{.Size}}, reclaimable {{.Reclaimable}})'
```

```
images: 7, dangling: 0
birka-edge-check-ops:latest beecc40d8a80 435MB
birka-edge-check-backup-watch:latest f7f6dd4110d2 337MB
birka-edge-check-api:latest 7e9a3fc3d2c0 337MB
birka-edge-check-web:latest 7a545b297067 14.3MB
caddy:<none> 881bbc60f998 93MB
postgres:<none> b0f9560a2de0 424MB
alpine:<none> 5291449c3df7 12.8MB
Images: 7 (973.7MB, reclaimable 105.8MB (10%))
Containers: 5 (36.86kB, reclaimable 8.192kB (22%))
Local Volumes: 4 (71.65MB, reclaimable 0B (0%))
Build Cache: 55 (1.292GB, reclaimable 844MB)
```

**What the API runs, and the schema** — held (exit 0, 0.1 s).

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
385188b4
0041_first_days_mark
```

- held: the API runs `385188b4`; nothing dangling (`images: 7, dangling: 0`)

Docker Hub, at the end: limit `100;w=3600`, left `71;w=3600`; 0 counted since the last mark.

## Docker Hub's count, at each mark

| Mark | Limit | Left | Counted since the mark before |
|---|---|---|---|
| before anything | `100;w=3600` | `79;w=3600` | — |
| after the server's engine started and ran the pinned Alpine | `100;w=3600` | `76;w=3600` | 3 |
| after the install from nothing | `100;w=3600` | `71;w=3600` | 5 |
| after `7d6835db` was built | `100;w=3600` | `71;w=3600` | 0 |
| after the update and its prune | `100;w=3600` | `71;w=3600` | 0 |
| after going back whole | `100;w=3600` | `71;w=3600` | 0 |
| at the end | `100;w=3600` | `71;w=3600` | 0 |

Removed: the server, its engine's volume and everything in it, and the dind image.

- held: this Mac's images exactly as before

## Findings

None.
