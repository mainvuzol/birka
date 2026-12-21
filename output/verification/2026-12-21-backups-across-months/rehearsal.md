# Rehearsal: backups across months, by the clock

Main, `58d08e3`; started 2026-12-21 00:30:55 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. Each night after the first runs under a clock of its own (libfaketime in a layer over this stand's ops image); the server's clock, the database's and the watcher's are today's.

# Part 1. Installed at `58d08e3`; the first night, today; a clock of its own for the others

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

**Install step 3, the images, at `58d08e3`** — held (exit 0, 1.6 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.0s done
#16 DONE 0.1s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `58d08e3`** — held (exit 0, 10.4 s)

```sh
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
mkdir -p backups
docker compose up -d
curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:58643/api/v1/ready; echo
```

```
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-1 Starting 
 Container birka-kept-check-api-1 Starting 
 Container birka-kept-check-web-1 Started 
 Container birka-kept-check-web-1 Waiting 
 Container birka-kept-check-backup-watch-1 Started 
 Container birka-kept-check-api-1 Started 
 Container birka-kept-check-web-1 Exited 
 Container birka-kept-check-caddy-1 Starting 
 Container birka-kept-check-caddy-1 Started 
curl: (35) LibreSSL/3.3.6: error:1404B438:SSL routines:ST_CONNECT:tlsv1 alert internal error
{"status":"ready"}
```

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 9.6 s)

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id 700000401 --owner-name "Власниця" --org-name "Репетиція" \
  --main-name "Магазин на Ринку" --second-name "Магазин у ТЦ" --with-child-warehouse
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
  --approved-by 700000401 --telegram-user-id 700000435 --store MAIN --role MANAGER --name "Олена"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000436 --store MAIN --role MANAGER --name "Богдана"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000433 --store SECOND --role SELLER --name "Тетяна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000437 --store SECOND --role SELLER --name "Зоряна"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000434 --store MAIN --role SELLER --name "Марко"
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by 700000401 --telegram-user-id 700000434 --store SECOND --role SELLER

```

```
2026-12-20 22:31:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=1eddc07a-9f94-4699-81d8-bcc31976fe9d role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-64563b4eb031 Creating 
 Container birka-kept-check-api-run-64563b4eb031 Created 
2026-12-20 22:31:12 [info     ] people.granted                 [app.modules.identity.people] membership_id=2833f116-e81c-4d86-a28d-5e8ec48af779 role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-501346197fe7 Creating 
 Container birka-kept-check-api-run-501346197fe7 Created 
2026-12-20 22:31:13 [info     ] people.granted                 [app.modules.identity.people] membership_id=89ba14bc-df1f-4d75-bee9-237bd31a95d0 role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-1d242b4dd9f5 Creating 
 Container birka-kept-check-api-run-1d242b4dd9f5 Created 
2026-12-20 22:31:14 [info     ] people.granted                 [app.modules.identity.people] membership_id=d4754a9c-9d20-4e24-a90d-5752a7c45ed2 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-6740d901a08a Creating 
 Container birka-kept-check-api-run-6740d901a08a Created 
2026-12-20 22:31:15 [info     ] people.granted                 [app.modules.identity.people] membership_id=61c3f682-eb53-4e48-9d28-152025ade9e6 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-28a8a66cc179 Creating 
 Container birka-kept-check-api-run-28a8a66cc179 Created 
2026-12-20 22:31:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=cfdc0f29-2d49-4bb4-b082-97af2f26d98b role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-1e7886f2db99 Creating 
 Container birka-kept-check-api-run-1e7886f2db99 Created 
2026-12-20 22:31:16 [info     ] people.granted                 [app.modules.identity.people] membership_id=119171aa-63d9-43a9-8e82-76091baa4a5f role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-9bd3dbb5cc24 Creating 
 Container birka-kept-check-api-run-9bd3dbb5cc24 Created 
2026-12-20 22:31:17 [info     ] people.granted                 [app.modules.identity.people] membership_id=2f268769-7460-471e-a497-482ab2bbaf7c role=SELLER
granted: 700000434 is SELLER in SECOND
```

**The first night, today** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-43728cda4647 Creating 
 Container birka-kept-check-ops-run-43728cda4647 Created 
{"started_at": "2026-12-20T22:31:19.367122+00:00", "ok": true, "problems": [], "archive": "birka-20261220T223119Z.dump.age", "bytes": 362594, "rows": 123, "drill": {"ok": true, "restore_seconds": 0.19, "failed": [], "dropped_leftovers": []}, "earlier_checked": 0, "pruned": [], "finished_at": "2026-12-20T22:31:19.869683+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T22:31:19.367122+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T223119Z.dump.age",
  "bytes": 362594,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.19,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 0,
  "pruned": [],
  "finished_at": "2026-12-20T22:31:19.869683+00:00"
}
```

**The ops image with libfaketime (this stand only)** — held (exit 0, 4.2 s)

```sh
docker build -q -t birka-kept-check-ops - <<'EOF'
FROM birka-kept-check-ops
USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends libfaketime \
 && rm -rf /var/lib/apt/lists/* \
 && ln -s "$(dpkg -L libfaketime | grep '/libfaketime.so.1$' | head -1)" /usr/local/lib/libfaketime.so.1
USER birka
EOF
```

```
sha256:0c3d97abb16da1afe9d83cfa1627a426f782502653cea41c9b255c1507a05539
```

**The clock a night would read** — held (exit 0, 0.3 s)

```sh
docker compose --profile ops run --rm -e LD_PRELOAD=/usr/local/lib/libfaketime.so.1 -e FAKETIME_DONT_FAKE_MONOTONIC=1 -e 'FAKETIME=@2027-01-30 01:00:00' --entrypoint python ops -c "import datetime; print(datetime.datetime.now(datetime.UTC).isoformat())"
```

```
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-eca56ebb0090 Creating 
 Container birka-kept-check-ops-run-eca56ebb0090 Created 
2027-01-30T01:00:00.005804+00:00
```

**What the API runs (its release, its code's newest migration), and the schema** — held (exit 0, 0.2 s)

```sh
docker compose exec -T api printenv BIRKA_RELEASE
docker compose exec -T api sh -c 'ls migrations/versions | grep -E "^[0-9]{4}_" | sort | tail -1'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At -c "SELECT version_num FROM alembic_version"'
```

```
58d08e3
0041_first_days_mark.py
0041_first_days_mark
```

- held: the API runs `58d08e3`; the first night, today (`birka-20261220T223119Z`), held; a night run with `FAKETIME=@2027-01-30 01:00:00` reads `2027-01-30T01:00:00.005804+00:00`

# Part 2 (M1). Across a month's end: 30 January to 2 February, then 10 February

**The night of 2027-01-30 01:00:00 UTC (its own clock)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm -e LD_PRELOAD=/usr/local/lib/libfaketime.so.1 -e FAKETIME_DONT_FAKE_MONOTONIC=1 -e 'FAKETIME=@2027-01-30 01:00:00' ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-2ee9ac56e25e Creating 
 Container birka-kept-check-ops-run-2ee9ac56e25e Created 
{"started_at": "2027-01-30T01:00:01.261947+00:00", "ok": true, "problems": [], "archive": "birka-20270130T010001Z.dump.age", "bytes": 362708, "rows": 124, "drill": {"ok": true, "restore_seconds": 0.186, "failed": [], "dropped_leftovers": []}, "earlier_checked": 1, "pruned": [], "finished_at": "2027-01-30T01:00:01.789889+00:00"}
the night exited 0
{
  "started_at": "2027-01-30T01:00:01.261947+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20270130T010001Z.dump.age",
  "bytes": 362708,
  "rows": 124,
  "drill": {
    "ok": true,
    "restore_seconds": 0.186,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 1,
  "pruned": [],
  "finished_at": "2027-01-30T01:00:01.789889+00:00"
}
```

2027-01-30 01:00:00: `birka-20270130T010001Z`, exit 0, problems [], read again 1; pruned [] (expected []).

Archives left: ['birka-20261220T223119Z.dump.age', 'birka-20270130T010001Z.dump.age']

**The night of 2027-01-31 01:00:00 UTC (its own clock)** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm -e LD_PRELOAD=/usr/local/lib/libfaketime.so.1 -e FAKETIME_DONT_FAKE_MONOTONIC=1 -e 'FAKETIME=@2027-01-31 01:00:00' ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-563b38859f42 Creating 
 Container birka-kept-check-ops-run-563b38859f42 Created 
{"started_at": "2027-01-31T01:00:01.280029+00:00", "ok": true, "problems": [], "archive": "birka-20270131T010001Z.dump.age", "bytes": 362779, "rows": 125, "drill": {"ok": true, "restore_seconds": 0.194, "failed": [], "dropped_leftovers": []}, "earlier_checked": 2, "pruned": [], "finished_at": "2027-01-31T01:00:01.750557+00:00"}
the night exited 0
{
  "started_at": "2027-01-31T01:00:01.280029+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20270131T010001Z.dump.age",
  "bytes": 362779,
  "rows": 125,
  "drill": {
    "ok": true,
    "restore_seconds": 0.194,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 2,
  "pruned": [],
  "finished_at": "2027-01-31T01:00:01.750557+00:00"
}
```

2027-01-31 01:00:00: `birka-20270131T010001Z`, exit 0, problems [], read again 2; pruned [] (expected []).

Archives left: ['birka-20261220T223119Z.dump.age', 'birka-20270130T010001Z.dump.age', 'birka-20270131T010001Z.dump.age']

**The night of 2027-02-01 01:00:00 UTC (its own clock)** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm -e LD_PRELOAD=/usr/local/lib/libfaketime.so.1 -e FAKETIME_DONT_FAKE_MONOTONIC=1 -e 'FAKETIME=@2027-02-01 01:00:00' ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-92c2757e20c0 Creating 
 Container birka-kept-check-ops-run-92c2757e20c0 Created 
{"started_at": "2027-02-01T01:00:01.265341+00:00", "ok": true, "problems": [], "archive": "birka-20270201T010001Z.dump.age", "bytes": 362833, "rows": 126, "drill": {"ok": true, "restore_seconds": 0.218, "failed": [], "dropped_leftovers": []}, "earlier_checked": 3, "pruned": [], "finished_at": "2027-02-01T01:00:01.781986+00:00"}
the night exited 0
{
  "started_at": "2027-02-01T01:00:01.265341+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20270201T010001Z.dump.age",
  "bytes": 362833,
  "rows": 126,
  "drill": {
    "ok": true,
    "restore_seconds": 0.218,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 3,
  "pruned": [],
  "finished_at": "2027-02-01T01:00:01.781986+00:00"
}
```

2027-02-01 01:00:00: `birka-20270201T010001Z`, exit 0, problems [], read again 3; pruned [] (expected []).

Archives left: ['birka-20261220T223119Z.dump.age', 'birka-20270130T010001Z.dump.age', 'birka-20270131T010001Z.dump.age', 'birka-20270201T010001Z.dump.age']

**The night of 2027-02-02 01:00:00 UTC (its own clock)** — held (exit 0, 2.4 s)

```sh
docker compose --profile ops run --rm -e LD_PRELOAD=/usr/local/lib/libfaketime.so.1 -e FAKETIME_DONT_FAKE_MONOTONIC=1 -e 'FAKETIME=@2027-02-02 01:00:00' ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-112dcd36d682 Creating 
 Container birka-kept-check-ops-run-112dcd36d682 Created 
{"started_at": "2027-02-02T01:00:01.278646+00:00", "ok": true, "problems": [], "archive": "birka-20270202T010001Z.dump.age", "bytes": 362887, "rows": 127, "drill": {"ok": true, "restore_seconds": 0.188, "failed": [], "dropped_leftovers": []}, "earlier_checked": 4, "pruned": [], "finished_at": "2027-02-02T01:00:01.740557+00:00"}
the night exited 0
{
  "started_at": "2027-02-02T01:00:01.278646+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20270202T010001Z.dump.age",
  "bytes": 362887,
  "rows": 127,
  "drill": {
    "ok": true,
    "restore_seconds": 0.188,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 4,
  "pruned": [],
  "finished_at": "2027-02-02T01:00:01.740557+00:00"
}
```

2027-02-02 01:00:00: `birka-20270202T010001Z`, exit 0, problems [], read again 4; pruned [] (expected []).

Archives left: ['birka-20261220T223119Z.dump.age', 'birka-20270130T010001Z.dump.age', 'birka-20270131T010001Z.dump.age', 'birka-20270201T010001Z.dump.age', 'birka-20270202T010001Z.dump.age']

**The night of 2027-02-10 01:00:00 UTC (its own clock)** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm -e LD_PRELOAD=/usr/local/lib/libfaketime.so.1 -e FAKETIME_DONT_FAKE_MONOTONIC=1 -e 'FAKETIME=@2027-02-10 01:00:00' ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-9ddfb925a462 Creating 
 Container birka-kept-check-ops-run-9ddfb925a462 Created 
{"started_at": "2027-02-10T01:00:01.277517+00:00", "ok": true, "problems": [], "archive": "birka-20270210T010001Z.dump.age", "bytes": 362940, "rows": 128, "drill": {"ok": true, "restore_seconds": 0.19, "failed": [], "dropped_leftovers": []}, "earlier_checked": 5, "pruned": ["birka-20270131T010001Z.drill.json", "birka-20270131T010001Z.dump.age", "birka-20270131T010001Z.json", "birka-20270202T010001Z.drill.json", "birka-20270202T010001Z.dump.age", "birka-20270202T010001Z.json"], "finished_at": "2027-02-10T01:00:01.755258+00:00"}
the night exited 0
{
  "started_at": "2027-02-10T01:00:01.277517+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20270210T010001Z.dump.age",
  "bytes": 362940,
  "rows": 128,
  "drill": {
    "ok": true,
    "restore_seconds": 0.19,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 5,
  "pruned": [
    "birka-20270131T010001Z.drill.json",
    "birka-20270131T010001Z.dump.age",
    "birka-20270131T010001Z.json",
    "birka-20270202T010001Z.drill.json",
    "birka-20270202T010001Z.dump.age",
    "birka-20270202T010001Z.json"
  ],
  "finished_at": "2027-02-10T01:00:01.755258+00:00"
}
```

2027-02-10 01:00:00: `birka-20270210T010001Z`, exit 0, problems [], read again 5; pruned ['birka-20270131T010001Z.drill.json', 'birka-20270131T010001Z.dump.age', 'birka-20270131T010001Z.json', 'birka-20270202T010001Z.drill.json', 'birka-20270202T010001Z.dump.age', 'birka-20270202T010001Z.json'] (expected ['birka-20270131T010001Z.drill.json', 'birka-20270131T010001Z.dump.age', 'birka-20270131T010001Z.json', 'birka-20270202T010001Z.drill.json', 'birka-20270202T010001Z.dump.age', 'birka-20270202T010001Z.json']).

Archives left: ['birka-20261220T223119Z.dump.age', 'birka-20270130T010001Z.dump.age', 'birka-20270201T010001Z.dump.age', 'birka-20270210T010001Z.dump.age']

- held: M1: across a month's end nothing left while every night was within 7 days; on 10 February the nights of 31 January and 2 February left (['birka-20270131T010001Z.drill.json', 'birka-20270131T010001Z.dump.age', 'birka-20270131T010001Z.json', 'birka-20270202T010001Z.drill.json', 'birka-20270202T010001Z.dump.age', 'birka-20270202T010001Z.json']); 30 January stays as January's copy, 1 February as February's, and today's (`birka-20261220T223119Z`) as December's

# Part 3 (M2). A month's copy after its 3 months: 2027-03-19, 2027-03-21, 2 May

**The night of 2027-03-19 01:00:00 UTC (its own clock)** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm -e LD_PRELOAD=/usr/local/lib/libfaketime.so.1 -e FAKETIME_DONT_FAKE_MONOTONIC=1 -e 'FAKETIME=@2027-03-19 01:00:00' ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-2929789d5aa1 Creating 
 Container birka-kept-check-ops-run-2929789d5aa1 Created 
{"started_at": "2027-03-19T01:00:01.273867+00:00", "ok": true, "problems": [], "archive": "birka-20270319T010001Z.dump.age", "bytes": 362992, "rows": 129, "drill": {"ok": true, "restore_seconds": 0.185, "failed": [], "dropped_leftovers": []}, "earlier_checked": 4, "pruned": ["birka-20270210T010001Z.drill.json", "birka-20270210T010001Z.dump.age", "birka-20270210T010001Z.json"], "finished_at": "2027-03-19T01:00:01.736967+00:00"}
the night exited 0
{
  "started_at": "2027-03-19T01:00:01.273867+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20270319T010001Z.dump.age",
  "bytes": 362992,
  "rows": 129,
  "drill": {
    "ok": true,
    "restore_seconds": 0.185,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 4,
  "pruned": [
    "birka-20270210T010001Z.drill.json",
    "birka-20270210T010001Z.dump.age",
    "birka-20270210T010001Z.json"
  ],
  "finished_at": "2027-03-19T01:00:01.736967+00:00"
}
```

2027-03-19 01:00:00: `birka-20270319T010001Z`, exit 0, problems [], read again 4; pruned ['birka-20270210T010001Z.drill.json', 'birka-20270210T010001Z.dump.age', 'birka-20270210T010001Z.json'] (expected ['birka-20270210T010001Z.drill.json', 'birka-20270210T010001Z.dump.age', 'birka-20270210T010001Z.json']).

Archives left: ['birka-20261220T223119Z.dump.age', 'birka-20270130T010001Z.dump.age', 'birka-20270201T010001Z.dump.age', 'birka-20270319T010001Z.dump.age']

**The night of 2027-03-21 01:00:00 UTC (its own clock)** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm -e LD_PRELOAD=/usr/local/lib/libfaketime.so.1 -e FAKETIME_DONT_FAKE_MONOTONIC=1 -e 'FAKETIME=@2027-03-21 01:00:00' ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-1aa78ca75fc2 Creating 
 Container birka-kept-check-ops-run-1aa78ca75fc2 Created 
{"started_at": "2027-03-21T01:00:01.266176+00:00", "ok": true, "problems": [], "archive": "birka-20270321T010001Z.dump.age", "bytes": 363046, "rows": 130, "drill": {"ok": true, "restore_seconds": 0.184, "failed": [], "dropped_leftovers": []}, "earlier_checked": 4, "pruned": ["birka-20261220T223119Z.drill.json", "birka-20261220T223119Z.dump.age", "birka-20261220T223119Z.json"], "finished_at": "2027-03-21T01:00:01.726098+00:00"}
the night exited 0
{
  "started_at": "2027-03-21T01:00:01.266176+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20270321T010001Z.dump.age",
  "bytes": 363046,
  "rows": 130,
  "drill": {
    "ok": true,
    "restore_seconds": 0.184,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 4,
  "pruned": [
    "birka-20261220T223119Z.drill.json",
    "birka-20261220T223119Z.dump.age",
    "birka-20261220T223119Z.json"
  ],
  "finished_at": "2027-03-21T01:00:01.726098+00:00"
}
```

2027-03-21 01:00:00: `birka-20270321T010001Z`, exit 0, problems [], read again 4; pruned ['birka-20261220T223119Z.drill.json', 'birka-20261220T223119Z.dump.age', 'birka-20261220T223119Z.json'] (expected ['birka-20261220T223119Z.drill.json', 'birka-20261220T223119Z.dump.age', 'birka-20261220T223119Z.json']).

Archives left: ['birka-20270130T010001Z.dump.age', 'birka-20270201T010001Z.dump.age', 'birka-20270319T010001Z.dump.age', 'birka-20270321T010001Z.dump.age']

**The night of 2027-05-02 01:00:00 UTC (its own clock)** — held (exit 0, 32.3 s)

```sh
docker compose --profile ops run --rm -e LD_PRELOAD=/usr/local/lib/libfaketime.so.1 -e FAKETIME_DONT_FAKE_MONOTONIC=1 -e 'FAKETIME=@2027-05-02 01:00:00' ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-6930da3fa528 Creating 
 Container birka-kept-check-ops-run-6930da3fa528 Created 
{"started_at": "2027-05-02T01:00:01.292811+00:00", "ok": true, "problems": [], "archive": "birka-20270502T010001Z.dump.age", "bytes": 363102, "rows": 131, "drill": {"ok": true, "restore_seconds": 0.185, "failed": [], "dropped_leftovers": []}, "earlier_checked": 4, "pruned": ["birka-20270130T010001Z.drill.json", "birka-20270130T010001Z.dump.age", "birka-20270130T010001Z.json", "birka-20270201T010001Z.drill.json", "birka-20270201T010001Z.dump.age", "birka-20270201T010001Z.json", "birka-20270321T010001Z.drill.json", "birka-20270321T010001Z.dump.age", "birka-20270321T010001Z.json"], "finished_at": "2027-05-02T01:00:01.765572+00:00"}
the night exited 0
{
  "started_at": "2027-05-02T01:00:01.292811+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20270502T010001Z.dump.age",
  "bytes": 363102,
  "rows": 131,
  "drill": {
    "ok": true,
    "restore_seconds": 0.185,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 4,
  "pruned": [
    "birka-20270130T010001Z.drill.json",
    "birka-20270130T010001Z.dump.age",
    "birka-20270130T010001Z.json",
    "birka-20270201T010001Z.drill.json",
    "birka-20270201T010001Z.dump.age",
    "birka-20270201T010001Z.json",
    "birka-20270321T010001Z.drill.json",
    "birka-20270321T010001Z.dump.age",
    "birka-20270321T010001Z.json"
  ],
  "finished_at": "2027-05-02T01:00:01.765572+00:00"
}
```

2027-05-02 01:00:00: `birka-20270502T010001Z`, exit 0, problems [], read again 4; pruned ['birka-20270130T010001Z.drill.json', 'birka-20270130T010001Z.dump.age', 'birka-20270130T010001Z.json', 'birka-20270201T010001Z.drill.json', 'birka-20270201T010001Z.dump.age', 'birka-20270201T010001Z.json', 'birka-20270321T010001Z.drill.json', 'birka-20270321T010001Z.dump.age', 'birka-20270321T010001Z.json'] (expected ['birka-20270130T010001Z.drill.json', 'birka-20270130T010001Z.dump.age', 'birka-20270130T010001Z.json', 'birka-20270201T010001Z.drill.json', 'birka-20270201T010001Z.dump.age', 'birka-20270201T010001Z.json', 'birka-20270321T010001Z.drill.json', 'birka-20270321T010001Z.dump.age', 'birka-20270321T010001Z.json']).

Archives left: ['birka-20270319T010001Z.dump.age', 'birka-20270502T010001Z.dump.age']

- held: M2: on 2027-03-19 December's copy (`birka-20261220T223119Z`) was kept, its 3 months not over; on 2027-03-21 it left (['birka-20261220T223119Z.drill.json', 'birka-20261220T223119Z.dump.age', 'birka-20261220T223119Z.json']); on 2 May January's and February's left with 2027-03-21's (['birka-20270130T010001Z.drill.json', 'birka-20270130T010001Z.dump.age', 'birka-20270130T010001Z.json', 'birka-20270201T010001Z.drill.json', 'birka-20270201T010001Z.dump.age', 'birka-20270201T010001Z.json', 'birka-20270321T010001Z.drill.json', 'birka-20270321T010001Z.dump.age', 'birka-20270321T010001Z.json']); March's first (`birka-20270319T010001Z`) stays

**The watcher's next look (started again)** — ran (exit 0, 20.6 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-20T22:32:13.126309Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-20T22:32:14.774438Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-20T22:32:14.836921Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 0, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-e865e34915f6 Creating 
 Container birka-kept-check-backup-watch-run-e865e34915f6 Created 
{"state": "OK", "checked_at": "2026-12-20T22:32:35.218080+00:00", "latest": {"finished_at": "2027-05-02T01:00:01.765572+00:00", "ok": true, "archive": "birka-20270502T010001Z.dump.age", "problems": []}}
```

The watcher, on today's clock, after the nights of 2027: `OK`

**Removed** — ran (exit 0, 1.3 s)

```sh
docker compose --profile ops down -v --remove-orphans
```

```
 Container birka-kept-check-api-1 Stopping 
 Container birka-kept-check-web-1 Stopped 
 Container birka-kept-check-web-1 Removing 
 Container birka-kept-check-web-1 Removed 
 Container birka-kept-check-backup-watch-1 Stopped 
 Container birka-kept-check-backup-watch-1 Removing 
 Container birka-kept-check-backup-watch-1 Removed 
 Container birka-kept-check-api-1 Stopped 
 Container birka-kept-check-api-1 Removing 
 Container birka-kept-check-api-1 Removed 
 Container birka-kept-check-db-1 Stopping 
 Container birka-kept-check-db-1 Stopped 
 Container birka-kept-check-db-1 Removing 
 Container birka-kept-check-db-1 Removed 
 Volume birka-kept-check_caddy_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_caddy_config Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_edge Removing 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_caddy_data Removed 
 Volume birka-kept-check_db_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_data Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_outside Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
