# Rehearsal: the install built from nothing for linux/amd64, an update with its prune, and going back after it

Main at `385188b4`; started 2026-12-04 23:22:23 EET. The new server: `docker:29-dind@sha256:788c403e819858c41171119a6fa32ac79431d3ea5b50596a9712a5a7db5a1679` as the container `birka-edge-check-fresh-server` (Compose project `birka-edge-check`), its own Docker engine with nothing pulled or built, every image in it `linux/amd64` under emulation; this Mac's Docker 29.9.3 on aarch64. Test secrets, the tests' fake bot token; inside the server, no way out of the compose network but Caddy's ports, published on this Mac's loopback only.

This Mac's images before: 12; the dind image not here: pulled for this run, removed after.

The pins, as the repository names them:

- `postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24`
- `caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028`
- `python:3.12.14-slim@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f`
- `node:24-alpine@sha256:ebfe2f90462722a7a4de65e91990e97fe0d401c70e0e762c5b53302f905ec1c1`
- `alpine:3.22@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8`

Docker Hub, before anything: limit `100;w=3600`, left `100;w=3600`.

# Part 1. The install from nothing at main, every image amd64

`git clone` of this checkout stands for the clone from GitHub into /srv/birka (mounted into the server); `git checkout 385188b4`.

The server started (14 s).

**The server's own: git, curl and openssl; its Docker; the platform every command asks for** — held (exit 0, 0.8 s).

```sh
apk add --no-cache git curl openssl > /dev/null
git config --global --add safe.directory /srv/birka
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

**amd64 under emulation: the pinned Alpine (the ops image's base) runs here** — held (exit 0, 2.4 s).

```sh
docker run --rm alpine:3.22@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8 uname -m
```

```
Unable to find image 'alpine:3.22@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8' locally
docker.io/library/alpine@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8: Pulling from library/alpine
53f8f5e03afd: Pulling fs layer
53f8f5e03afd: Download complete
0629b44bdb87: Download complete
b2e1ce860133: Download complete
53f8f5e03afd: Pull complete
Digest: sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8
Status: Downloaded newer image for alpine@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8
x86_64
```

- held: an amd64 container runs on this arm64 engine: `uname -m` says x86_64

Docker Hub, after the server's engine started and ran the pinned Alpine: limit `100;w=3600`, left `97;w=3600`; 3 counted since the last mark.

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

**3. `docker compose build`: web, api, backup-watch** — held (exit 0, 33.7 s). The whole output: [build-main.log](first-run-build-main.log).

```sh
docker compose build
```

```
#32 exporting manifest list sha256:ddae962da3aa5cfcc57ad533e4c314859983d2280e6afebbd7c96d31168b3a65 done
#32 naming to docker.io/library/birka-edge-check-api:latest done
#32 DONE 1.8s

#33 [backup-watch] resolving provenance for metadata file
#33 DONE 0.0s

#34 [api] resolving provenance for metadata file
#34 DONE 0.0s
 Image birka-edge-check-api Built 
 Image birka-edge-check-backup-watch Built 
 Image birka-edge-check-web Built
```

**3. `docker compose --profile ops build ops`** — held (exit 0, 53.4 s). The whole output: [build-ops-main.log](first-run-build-ops-main.log).

```sh
docker compose --profile ops build ops
```

```
#16 exporting layers
#16 exporting layers 1.2s done
#16 exporting manifest sha256:648fab462e76bc729ec98866f45ffb63f26ec6b4e77e1dd094c443f7147a7bd1 done
#16 exporting config sha256:1bf4c1c1abe6a499ebccad83e216c4673f2a3068407faf7b79af82fc1f332318 done
#16 exporting attestation manifest sha256:ad263bde617187e41dc1d88a404ad0adde26c2abf1a4d0077d671f323293d988 done
#16 exporting manifest list sha256:10ea07219f165ea3013dee811f595b38aa89578edc62e29d312d192b72df5eae done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 DONE 1.2s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built
```

**3. `docker compose up -d --wait db`: PostgreSQL pulled** — held (exit 0, 19.5 s).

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

**3. Migration, check, the app's role** — held (exit 0, 4.9 s).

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
 Container birka-edge-check-ops-run-f01c3ef7350f Creating 
 Container birka-edge-check-ops-run-f01c3ef7350f Created 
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

**4. `docker compose up -d`: Caddy pulled** — held (exit 0, 6.4 s).

```sh
docker compose up -d
```

```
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

**Every image the server built, its platform; the API's and the database's machine** — held (exit 0, 0.2 s).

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
birka-edge-check-ops:latest sha256:10ea07219f165ea3013dee811f595b38aa89578edc62e29d312d192b72df5eae 435MB
birka-edge-check-backup-watch:latest sha256:667b51cbd7365e8f91b01d3b87b1dbee97e36606231473ecef4f2e8ae2584a6b 337MB
birka-edge-check-api:latest sha256:ddae962da3aa5cfcc57ad533e4c314859983d2280e6afebbd7c96d31168b3a65 337MB
birka-edge-check-web:latest sha256:1c5c0f0b5845cdffb4d49bfa8b9dda091a94836e0b61dcbfe7424d3cd40dc7fc 14.3MB
caddy:<none> sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028 93MB
postgres:<none> sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24 424MB
alpine:<none> sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8 12.8MB
```

- held: PostgreSQL and Caddy held by their pinned digests

Docker Hub, after the install from nothing: limit `100;w=3600`, left `92;w=3600`; 5 counted since the last mark.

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
Container birka-edge-check-api-run-cec32369794e Creating 
 Container birka-edge-check-api-run-cec32369794e Created 
seed complete for organization ca1b53dd-d877-44b9-8db6-3c3dddf63981
 Container birka-edge-check-api-run-c0e561e97ef5 Creating 
 Container birka-edge-check-api-run-c0e561e97ef5 Created 
2026-12-04 21:25:06 [info     ] people.granted                 [app.modules.identity.people] membership_id=8ade3ca2-cf26-4d1e-b3c8-e7f77bfb90b4 role=SELLER
granted: 700000402 is SELLER in MAIN
 Container birka-edge-check-api-run-fea83331fbe7 Creating 
 Container birka-edge-check-api-run-fea83331fbe7 Created 
2026-12-04 21:25:07 [info     ] people.granted                 [app.modules.identity.people] membership_id=629412fb-a703-40b2-93fe-ed60ef8e0712 role=SELLER
granted: 700000406 is SELLER in MAIN
```

- held: the owner signs in through Caddy on this Mac's loopback and adds a model on the amd64 API (200, 201)

# Part 2. Going back by the code alone to `7d6835db`, so an update has an old release to leave

**Going back, 1: the code alone, to `7d6835db` (its own locks, amd64)** — held (exit 0, 82.9 s). The whole output: [build-old.log](first-run-build-old.log).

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

- held: the API runs `7d6835db`

Docker Hub, after `7d6835db` was built: limit `100;w=3600`, left `92;w=3600`; 0 counted since the last mark.

# Part 3. A new version, the block whole, its prune run

**The server's images and disk before the update** — held (exit 0, 0.2 s).

```sh
echo "images: $(docker images -q | wc -l), dangling: $(docker images -qf dangling=true | wc -l)"
docker images --format '{{.Repository}}:{{.Tag}} {{.ID}} {{.Size}}'
docker system df --format '{{.Type}}: {{.TotalCount}} ({{.Size}}, reclaimable {{.Reclaimable}})'
```

```
images: 7, dangling: 0
birka-edge-check-ops:latest 66a03a2a2631 95.7MB
birka-edge-check-api:latest 141141b734b9 336MB
birka-edge-check-backup-watch:latest 9a8cc839a21f 336MB
birka-edge-check-web:latest 299c9a1b8d9b 13.6MB
caddy:<none> 881bbc60f998 93MB
postgres:<none> b0f9560a2de0 424MB
alpine:<none> 5291449c3df7 12.8MB
Images: 7 (887.4MB, reclaimable -2.329e+08B (-26%))
Containers: 5 (36.86kB, reclaimable 8.192kB (22%))
Local Volumes: 4 (54.73MB, reclaimable 0B (0%))
Build Cache: 55 (1.287GB, reclaimable 840.8MB)
```

**A new version, `7d6835db` → `385188b4`, the block whole** — DID NOT HOLD (exit 255, 6.2 s). The whole output: [update-prune.log](first-run-update-prune.log).

```sh
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C /srv/birka fetch -q && git -C /srv/birka checkout -q 385188b4
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/ready; echo
docker image prune -f && docker builder prune -f --filter until=720h   # what the old images left
```

```

#9 [ops 2/6] COPY app ./app
#9 CACHED

#10 [base 2/4] WORKDIR /app
#10 CACHED

#11 [ops 4/6] COPY scripts ./scripts
#11 CACHED

#12 [ops 1/6] RUN apt-get update  && apt-get install -y --no-install-recommends ca-certificates postgresql-common  && /usr/share/postgresql-common/pgdg/apt.postgresql.org.sh -y  && apt-get install -y --no-install-recommends postgresql-client-17 age  && rm -rf /var/lib/apt/lists/*
#12 CACHED

#13 [ops 3/6] COPY migrations ./migrations
#13 CACHED

#14 [base 3/4] COPY requirements.lock ./
#14 CACHED

#15 [ops 6/6] RUN useradd --create-home --uid 10001 birka && chown -R birka:birka /app
#15 CACHED

#16 exporting to image
#16 exporting layers done
#16 exporting manifest sha256:6fc780d23cc584fe37300b3a483ddc85dae16c1855385c5ce95b74d462bcb22f done
#16 exporting config sha256:299b3ca926a5e367449d76922e07577cc0c749f091c5028b71c7a5b9e4ab8d57 done
#16 exporting attestation manifest sha256:2a8ba38496964d349f2a16d1901ca28a1b054bca9cc583278e2b5a8cdee7e769 done
#16 exporting manifest list sha256:3e6574d7efa315560ad611ab93fb4156106b6f003f1818691c7a410eba66556c done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 DONE 0.0s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built 
 Container birka-edge-check-ops-run-cb55e68d1528 Creating 
 Container birka-edge-check-ops-run-cb55e68d1528 Created 
INFO  [alembic.runtime.migration] Context impl PostgresqlImpl.
INFO  [alembic.runtime.migration] Will assume transactional DDL.
ERROR [alembic.util.messaging] Can't locate revision identified by '0041_first_days_mark'
FAILED: Can't locate revision identified by '0041_first_days_mark'
```

> **Finding:** the rehearsal stopped: RuntimeError('A new version, `7d6835db` → `385188b4`, the block whole exited 255')


Removed: the server, its engine's volume and everything in it, and the dind image.

- held: this Mac's images exactly as before

## Findings

- the rehearsal stopped: RuntimeError('A new version, `7d6835db` → `385188b4`, the block whole exited 255')
