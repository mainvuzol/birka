# Rehearsal: the first install, built from nothing

Main at `68312e02`; started 2026-12-04 02:34:04 EET. The new server: `docker:29-dind@sha256:788c403e819858c41171119a6fa32ac79431d3ea5b50596a9712a5a7db5a1679` as the container `birka-edge-check-fresh-server` (Compose project `birka-edge-check`), its own Docker engine with nothing pulled or built; this Mac's Docker 29.9.3 on aarch64. Test secrets, the tests' fake bot token; inside the server, no way out of the compose network but Caddy's loopback.

This Mac's images before: 12; the dind image not here: pulled for this run, removed after.

The pins, as the repository names them:

- `postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24`
- `caddy:2-alpine@sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028`
- `python:3.12.14-slim@sha256:f77ac9e44ae96ef2c90b8053ea08c31f8be030f824196b0ae4db6d462c84e51f`
- `node:24-alpine@sha256:ebfe2f90462722a7a4de65e91990e97fe0d401c70e0e762c5b53302f905ec1c1`
- `alpine:3.22@sha256:5291449c3df73caf6ed85e649dec1b9e818b39a5d8c871e97afc13e9cd5e8fa8`

## 1. The new server, and the code

`git clone` of this checkout stands for the clone from GitHub into /srv/birka (mounted into the server); `git checkout 68312e02`.

The server started (12 s, its image pulled by this Mac's Docker).

**The server's own: git, curl and openssl, as a server has them; its Docker** — held (exit 0, 1.9 s).

```sh
apk add --no-cache git curl openssl > /dev/null
git config --global --add safe.directory /srv/birka
docker version --format 'Docker {{.Server.Version}}'
docker compose version
docker info --format '{{.Architecture}}, storage: {{.Driver}}'
```

```
Docker 29.10.1
Docker Compose version v5.8.0
aarch64, storage: overlayfs
```

**Nothing pulled or built yet** — held (exit 0, 0.0 s).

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

## 2. The settings

**2. .env from the example** — held (exit 0, 0.0 s).

```sh
cp .env.example .env && chmod 600 .env
```

```

```

**2. POSTGRES_PASSWORD: `openssl rand -base64 32`** — held (exit 0, 0.0 s).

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

## 3. Build, and the database — each command alone, timed

**3. `docker compose build`: web, api, backup-watch** — held (exit 0, 26.6 s). The whole output: [build-main.log](build-main.log).

```sh
docker compose build
```

```
#32 naming to docker.io/library/birka-edge-check-backup-watch:latest done
#32 unpacking to docker.io/library/birka-edge-check-backup-watch:latest 0.5s done
#32 DONE 2.3s

#33 [api] resolving provenance for metadata file
#33 DONE 0.0s

#34 [backup-watch] resolving provenance for metadata file
#34 DONE 0.0s
 Image birka-edge-check-backup-watch Built 
 Image birka-edge-check-web Built 
 Image birka-edge-check-api Built
```

**3. `docker compose --profile ops build ops`** — held (exit 0, 11.2 s). The whole output: [build-ops-main.log](build-ops-main.log).

```sh
docker compose --profile ops build ops
```

```
#16 exporting manifest sha256:ec256ab1cd51e5938e8cf656e4e87ada08a653bdbdd3cb43f3784afc59f98a90 done
#16 exporting config sha256:9abfa1be5cdfa2e629d6ce43d4d4565dc80ba44d245ff667245f6e460f943419 done
#16 exporting attestation manifest sha256:e64629363dc2b293e0a03516ff9405efe85171b0a839e42e3c19a9a498dfe6de done
#16 exporting manifest list sha256:9e5c0556264d0c71e597d2ec20dba07d2b53ce8512e7810371939aec511b56d0 done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 unpacking to docker.io/library/birka-edge-check-ops:latest
#16 unpacking to docker.io/library/birka-edge-check-ops:latest 0.3s done
#16 DONE 1.4s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built
```

- held: each base pulled by its pinned digest and unpacked: `python:3.12.14-slim`, `node:24-alpine`, `alpine:3.22`

- held: the API's libraries installed from the lock, each file checked against its hash (`pip check`: no broken requirements); the bundle's packages by `npm ci`

**3. `docker compose up -d --wait db`: PostgreSQL pulled** — held (exit 0, 15.5 s). The whole output: [pull-db.log](pull-db.log).

```sh
docker compose up -d --wait db
```

```
 2561c1a92c32 Pull complete 0B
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

**3. Migration, check, the app's role** — held (exit 0, 2.2 s).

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
 Container birka-edge-check-ops-run-9b4ee093485a Creating 
 Container birka-edge-check-ops-run-9b4ee093485a Created 
birka_app: created
75 tables: read and write
alembic_version: read only
the database: connect only, no temporary tables
```

- held: `alembic check` finds nothing; `scripts.app_role` creates birka_app

## 4. Start it

**4. `docker compose up -d`: Caddy pulled** — held (exit 0, 4.2 s). The whole output: [pull-up.log](pull-up.log).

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

**4. The health and readiness checks (`-k`: the local certificate; the server's loopback port)** — held (exit 0, 2.2 s).

```sh
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58443/api/v1/health; echo
curl -kfsS https://localhost:58443/api/v1/ready; echo
```

```
curl: (22) The requested URL returned error: 502
{"status":"ok","environment":"production"}
{"status":"ready"}
```

- held: healthy, in production, and ready

**Who api is to the database** — held (exit 0, 0.4 s).

```sh
docker compose exec -T api python -c 'import asyncio
from sqlalchemy import text
from app.core.config import get_settings
from app.core.db import create_engine
async def main():
    engine = create_engine(get_settings())
    async with engine.connect() as c:
        row = (await c.execute(text("SELECT current_user, rolsuper FROM pg_roles WHERE rolname = current_user"))).one()
    await engine.dispose()
    print(*row)
asyncio.run(main())'
```

```
birka_app False
```

- held: the API connects as birka_app, no superuser

## 5. What the server fetched

**The server's images and cache now** — held (exit 0, 0.1 s).

```sh
docker images --digests --format '{{.Repository}}:{{.Tag}} {{.Digest}} {{.Size}}'
docker system df
```

```
birka-edge-check-ops:latest sha256:9e5c0556264d0c71e597d2ec20dba07d2b53ce8512e7810371939aec511b56d0 466MB
birka-edge-check-backup-watch:latest sha256:ffc35b302888927a8ba3166dd5bade937d69efe70718e5f08aedf0ead49060d2 365MB
birka-edge-check-api:latest sha256:ab02eb51fb4f1763c3a405f1530de839caceaf8191244e295c463645ee7e5e36 365MB
birka-edge-check-web:latest sha256:6738449c90b80b95caedf20bf97cfb063fab8b128d8d3bc1f2fb4320c5a3fc48 14.8MB
caddy:<none> sha256:881bbc60f9986d5ab8e7cfd6cf7e4ef3c9c0439fef2429d035d065577882f028 89.2MB
postgres:<none> sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24 415MB
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          6         5         992.7MB   108.6MB (10%)
Containers      5         4         36.86kB   8.192kB (22%)
Local Volumes   4         4         53.29MB   0B (0%)
Build Cache     36        0         899.8MB   411.3MB
```

- held: PostgreSQL and Caddy held by their pinned digests

**What the API runs** — held (exit 0, 0.1 s).

```sh
docker compose exec -T api printenv BIRKA_RELEASE
```

```
68312e02
```

- held: the API runs `68312e02`

## 6. The release of 2026-10-16, `7d6835db`, built on the same server

Its Dockerfiles and pins are main's; its locks are older. Going back to it would fetch them.

**`7d6835db`: the build, as going back by the code alone builds it** — held (exit 0, 26.4 s). The whole output: [build-old.log](build-old.log).

```sh
git -C /srv/birka checkout -q 7d6835db
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
docker compose build
docker compose --profile ops build ops
```

```
#16 exporting manifest sha256:f2e6f1bea94485b5463b87c815ef391f8be95a7636796aa620fc6594e121ecdc done
#16 exporting config sha256:a0320ec3417cfa88945916c07f024e9092243e024892f3c160237449a3c6e588 done
#16 exporting attestation manifest sha256:4d2af5b690b2c2d264ff6bb57ca3a25e30f3834480b51167069f0acbc739b6a5 done
#16 exporting manifest list sha256:bed1efea58ee64bb4619179c5720f154d0eb636d520d224c245c751255ebad98 done
#16 naming to docker.io/library/birka-edge-check-ops:latest done
#16 unpacking to docker.io/library/birka-edge-check-ops:latest
#16 unpacking to docker.io/library/birka-edge-check-ops:latest 0.3s done
#16 DONE 1.5s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-edge-check-ops Built
```

- held: `7d6835db`'s own locks installed: the API's libraries by hash, the bundle's packages

Removed: the server, its engine's volume and everything in it, and the dind image.

- held: this Mac's images exactly as before

## Findings

None.
