# Rehearsal: the night's re-check of its kept copies, on a stand

Main, `58d08e3`; started 2026-12-21 00:28:17 Kyiv. Compose project `birka-kept-check`, Caddy on 127.0.0.1:58280/58643; `edge` and `data` internal; test secrets. The owner's computer is a folder on this Mac; `age` runs in the ops image. The owner's phone: a headless Chromium page (`phones.mjs`, on 127.0.0.1:58992), a Pixel 7's screen in Kyiv's time, opened without a Telegram version. Public keys are logged (not secret); no private key is.

# Part 1. Installed at `58d08e3`; three good nights, the second collected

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

**Install step 3, the images, at `58d08e3`** — held (exit 0, 8.2 s)

```sh
docker compose build
docker compose --profile ops build ops
```

```
#16 unpacking to docker.io/library/birka-kept-check-ops:latest 0.0s done
#16 DONE 0.2s

#17 resolving provenance for metadata file
#17 DONE 0.0s
 Image birka-kept-check-ops Built
```

The owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, `--network none`); its public half in `.env`.

**Install step 4 and 8's directory, at `58d08e3`** — held (exit 0, 11.0 s)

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
curl: (35) LibreSSL SSL_connect: SSL_ERROR_SYSCALL in connection to localhost:58643 
{"status":"ready"}
```

**Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and Зоряна, sellers of SECOND alone; Марко, a seller of both** — held (exit 0, 11.6 s)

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
2026-12-20 22:28:43 [info     ] people.granted                 [app.modules.identity.people] membership_id=dc66ca16-4bb2-4107-a71b-0b62d6a2ca1d role=SELLER
granted: 700000431 is SELLER in MAIN
 Container birka-kept-check-api-run-b15ad968a4af Creating 
 Container birka-kept-check-api-run-b15ad968a4af Created 
2026-12-20 22:28:44 [info     ] people.granted                 [app.modules.identity.people] membership_id=206d04f4-8d1e-400c-bd46-f31e004bc68a role=MANAGER
granted: 700000432 is MANAGER in MAIN
 Container birka-kept-check-api-run-c9678236c72a Creating 
 Container birka-kept-check-api-run-c9678236c72a Created 
2026-12-20 22:28:45 [info     ] people.granted                 [app.modules.identity.people] membership_id=07f303a4-cf6e-4c30-ae26-c1cd4444159c role=MANAGER
granted: 700000435 is MANAGER in MAIN
 Container birka-kept-check-api-run-a34f7b5ac2e7 Creating 
 Container birka-kept-check-api-run-a34f7b5ac2e7 Created 
2026-12-20 22:28:46 [info     ] people.granted                 [app.modules.identity.people] membership_id=e9af770d-77f6-4512-8a70-2dc7880554f8 role=MANAGER
granted: 700000436 is MANAGER in MAIN
 Container birka-kept-check-api-run-e3e526aaef55 Creating 
 Container birka-kept-check-api-run-e3e526aaef55 Created 
2026-12-20 22:28:47 [info     ] people.granted                 [app.modules.identity.people] membership_id=bd8654ff-ffb3-4236-ae78-02d56ead09f2 role=SELLER
granted: 700000433 is SELLER in SECOND
 Container birka-kept-check-api-run-d5d4e0d44ead Creating 
 Container birka-kept-check-api-run-d5d4e0d44ead Created 
2026-12-20 22:28:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=b8c7f87b-5fd1-4e42-b6e2-9deef88073ea role=SELLER
granted: 700000437 is SELLER in SECOND
 Container birka-kept-check-api-run-39727a5f5409 Creating 
 Container birka-kept-check-api-run-39727a5f5409 Created 
2026-12-20 22:28:48 [info     ] people.granted                 [app.modules.identity.people] membership_id=c7d4905b-5f05-49ac-b2ce-24b270d84170 role=SELLER
granted: 700000434 is SELLER in MAIN
 Container birka-kept-check-api-run-8635cd94723d Creating 
 Container birka-kept-check-api-run-8635cd94723d Created 
2026-12-20 22:28:49 [info     ] people.granted                 [app.modules.identity.people] membership_id=843a7b9a-d3d0-4d91-a897-c98a2b62bef6 role=SELLER
granted: 700000434 is SELLER in SECOND
```

**A night to be moved back 100 days** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-91e2530a9090 Creating 
 Container birka-kept-check-ops-run-91e2530a9090 Created 
{"started_at": "2026-12-20T22:28:51.546502+00:00", "ok": true, "problems": [], "archive": "birka-20261220T222851Z.dump.age", "bytes": 362600, "rows": 123, "drill": {"ok": true, "restore_seconds": 0.187, "failed": [], "dropped_leftovers": []}, "earlier_checked": 0, "pruned": [], "finished_at": "2026-12-20T22:28:52.065465+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T22:28:51.546502+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T222851Z.dump.age",
  "bytes": 362600,
  "rows": 123,
  "drill": {
    "ok": true,
    "restore_seconds": 0.187,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 0,
  "pruned": [],
  "finished_at": "2026-12-20T22:28:52.065465+00:00"
}
```

**A good night, to be collected** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-2b68433b3af7 Creating 
 Container birka-kept-check-ops-run-2b68433b3af7 Created 
{"started_at": "2026-12-20T22:28:53.834702+00:00", "ok": true, "problems": [], "archive": "birka-20261220T222853Z.dump.age", "bytes": 362714, "rows": 124, "drill": {"ok": true, "restore_seconds": 0.184, "failed": [], "dropped_leftovers": []}, "earlier_checked": 1, "pruned": [], "finished_at": "2026-12-20T22:28:54.278372+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T22:28:53.834702+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T222853Z.dump.age",
  "bytes": 362714,
  "rows": 124,
  "drill": {
    "ok": true,
    "restore_seconds": 0.184,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 1,
  "pruned": [],
  "finished_at": "2026-12-20T22:28:54.278372+00:00"
}
```

**The owner's computer collects `birka-20261220T222853Z`** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-recheck-on-stand-1221/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-recheck-on-stand-1221/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
2 encrypted backups here are whole; 0 damaged or missing
0 nights older than 3 months deleted here
```

**Another good night** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-28472aec66d3 Creating 
 Container birka-kept-check-ops-run-28472aec66d3 Created 
{"started_at": "2026-12-20T22:28:56.371035+00:00", "ok": true, "problems": [], "archive": "birka-20261220T222856Z.dump.age", "bytes": 362770, "rows": 125, "drill": {"ok": true, "restore_seconds": 0.184, "failed": [], "dropped_leftovers": []}, "earlier_checked": 2, "pruned": [], "finished_at": "2026-12-20T22:28:56.834692+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T22:28:56.371035+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T222856Z.dump.age",
  "bytes": 362770,
  "rows": 125,
  "drill": {
    "ok": true,
    "restore_seconds": 0.184,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 2,
  "pruned": [],
  "finished_at": "2026-12-20T22:28:56.834692+00:00"
}
```

The nights: old `birka-20261220T222851Z` (exit 0), first `birka-20261220T222853Z` (exit 0, checked 1), second `birka-20261220T222856Z` (exit 0, checked 2)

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

- held: the API runs `58d08e3`; three good nights (`birka-20261220T222851Z`; `birka-20261220T222853Z`, collected; and `birka-20261220T222856Z`, which read 2 earlier nights again and found nothing wrong)

# Part 2 (R1). The first night moved 100 days back, `birka-20260911T222858Z`; one byte of `birka-20261220T222853Z.dump.age` changed on the server's disk

**The next night** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-486ed6ccfe92 Creating 
 Container birka-kept-check-ops-run-486ed6ccfe92 Created 
{"started_at": "2026-12-20T22:28:59.832414+00:00", "ok": false, "problems": [{"step": "kept_damaged", "nights": ["2026-12-20T22:28:53+00:00"], "detail": "birka-20261220T222853Z.dump.age: its SHA-256 is no longer the one its night wrote"}], "archive": "birka-20261220T222859Z.dump.age", "bytes": 362815, "rows": 126, "drill": {"ok": true, "restore_seconds": 0.199, "failed": [], "dropped_leftovers": []}, "earlier_checked": 3, "pruned": [], "finished_at": "2026-12-20T22:29:00.331312+00:00"}
the night exited 1
{
  "started_at": "2026-12-20T22:28:59.832414+00:00",
  "ok": false,
  "problems": [
    {
      "step": "kept_damaged",
      "nights": [
        "2026-12-20T22:28:53+00:00"
      ],
      "detail": "birka-20261220T222853Z.dump.age: its SHA-256 is no longer the one its night wrote"
    }
  ],
  "archive": "birka-20261220T222859Z.dump.age",
  "bytes": 362815,
  "rows": 126,
  "drill": {
    "ok": true,
    "restore_seconds": 0.199,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 3,
  "pruned": [],
  "finished_at": "2026-12-20T22:29:00.331312+00:00"
}
```

**The watcher's next look (started again)** — ran (exit 0, 20.5 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-20T22:29:00.708277Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-20T22:29:02.357070Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-20T22:29:02.421911Z"}
backup-watch-1  | {"logger": "__main__", "queued": 1, "sent": 0, "event": "backup_watch.told", "level": "info", "timestamp": "2026-12-20T22:29:02.692395Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 1, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-79ef8cf89759 Creating 
 Container birka-kept-check-backup-watch-run-79ef8cf89759 Created 
{"state": "FAILED", "checked_at": "2026-12-20T22:29:22.683585+00:00", "latest": {"finished_at": "2026-12-20T22:29:00.331312+00:00", "ok": false, "archive": "birka-20261220T222859Z.dump.age", "problems": [{"step": "kept_damaged", "detail": "birka-20261220T222853Z.dump.age: its SHA-256 is no longer the one its night wrote", "nights": ["2026-12-20T22:28:53+00:00"]}]}}
```

**The owner's backup messages** — held (exit 0, 0.2 s)

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -At' <<'SQL'
SELECT kind || ' | ' || status || ' | ' || replace(text, E'\n', ' / ') FROM backup_alert ORDER BY kind, key;
SQL
```

```
FAILED | PENDING | ⚠️ Нічна резервна копія не вдалася. / Копія за 21.12.2026 на сервері пошкоджена: з неї вже не відновитися. Видаліть її з сервера за інструкцією з резервних копій. / Попередні копії не видалено. Подробиці — у застосунку, розділ «Резервні копії».
```

The night: exit 1, problems [{'step': 'kept_damaged', 'nights': ['2026-12-20T22:28:53+00:00'], 'detail': 'birka-20261220T222853Z.dump.age: its SHA-256 is no longer the one its night wrote'}], checked 3, pruned []; its own: `birka-20261220T222859Z` ['birka-20261220T222859Z.drill.json', 'birka-20261220T222859Z.dump.age', 'birka-20261220T222859Z.json'], drill True.

The watcher: `FAILED`. «Резервні копії» through the API: {'state': 'FAILED', 'latest ok': False, 'reasons': ['Копія за 21.12.2026 на сервері пошкоджена: з неї вже не відновитися. Видаліть її з сервера за інструкцією з резервних копій.'], 'last good': 'birka-20261220T222856Z.dump.age'}.

The bot's queued message: ['FAILED | PENDING | ⚠️ Нічна резервна копія не вдалася. / Копія за 21.12.2026 на сервері пошкоджена: з неї вже не відновитися. Видаліть її з сервера за інструкцією з резервних копій. / Попередні копії не видалено. Подробиці — у застосунку, розділ «Резервні копії».'].

The owner's phone, «Ще» › «Резервні копії»: `Сьогодні Продаж Замовлення Гроші Ще — є що перевірити ← Ще Резервні копії Магазин на Ринку · Власниця Змінити магазин Остання нічна копія не вдалася Остання вдала копія: 21.12.26, 00:28. Копія за 21.12.2026 на сервері пошкоджена: з неї вже не відновитися. Видаліть її з сервера за інструкцією з резервних копій. Попередні копії не видалено. Стан сервера · проблем не помічено · сторож перевіряв щойно Сповіщення в Telegram · повідомлення надсилається · Telegram поки недоступний, бот спробує ще ОСТАННІ НОЧІ 21.12 Не вдалася 00:29 · 0,3 МБ Копія за 21.12.2026 на сервері пошкоджена: з неї вже не відновитися. Видаліть її з сервера за інструкцією з резервних копій. 21.12 Перевірена 00:28 · 0,3 МБ 21.12 Перевірена 00:28 · 0,3 МБ 21.12 Перевірена 00:28 · 0,3 МБ Щоночі сервер робить копію бази, перевіряє її відновленням і шифрує вашим ключем. Цей розділ бачить лише власник.`

- held: the next night failed (exit 1), `kept_damaged` naming `birka-20261220T222853Z` (birka-20261220T222853Z.dump.age: its SHA-256 is no longer the one its night wrote); its own copy `birka-20261220T222859Z` made, proven and kept; nothing deleted, the night 100 days old `birka-20260911T222858Z` kept

- held: the owner hears it that night, in Kyiv's date: «Копія за 21.12.2026 на сервері пошкоджена: з неї вже не відновитися. Видаліть її з сервера за інструкцією з резервних копій.» — the watcher `FAILED`, «Резервні копії» through the API (last good `birka-20261220T222856Z.dump.age`), the bot's queued message, and the owner's phone (shown: True)

**The owner's computer collects, the server's copy damaged** — exit 0

```sh
BIRKA_BACKUP_SOURCE=~/.cache/birka-runtime/rehearsal-recheck-on-stand-1221/server/srv/birka/infra/backups/ BIRKA_BACKUP_DEST=~/.cache/birka-runtime/rehearsal-recheck-on-stand-1221/owners-computer/birka-backups sh infra/pull-backups.sh
```

```
5 encrypted backups here are whole; 0 damaged or missing
1 nights older than 3 months deleted here
```

The collector: exit 0; `birka-20261220T222853Z` here: True

**Another night, nothing done yet** — held (exit 0, 2.3 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-0550f6334491 Creating 
 Container birka-kept-check-ops-run-0550f6334491 Created 
{"started_at": "2026-12-20T22:29:26.594256+00:00", "ok": false, "problems": [{"step": "kept_damaged", "nights": ["2026-12-20T22:28:53+00:00"], "detail": "birka-20261220T222853Z.dump.age: its SHA-256 is no longer the one its night wrote"}], "archive": "birka-20261220T222926Z.dump.age", "bytes": 363506, "rows": 128, "drill": {"ok": true, "restore_seconds": 0.199, "failed": [], "dropped_leftovers": []}, "earlier_checked": 4, "pruned": [], "finished_at": "2026-12-20T22:29:27.069994+00:00"}
the night exited 1
{
  "started_at": "2026-12-20T22:29:26.594256+00:00",
  "ok": false,
  "problems": [
    {
      "step": "kept_damaged",
      "nights": [
        "2026-12-20T22:28:53+00:00"
      ],
      "detail": "birka-20261220T222853Z.dump.age: its SHA-256 is no longer the one its night wrote"
    }
  ],
  "archive": "birka-20261220T222926Z.dump.age",
  "bytes": 363506,
  "rows": 128,
  "drill": {
    "ok": true,
    "restore_seconds": 0.199,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 4,
  "pruned": [],
  "finished_at": "2026-12-20T22:29:27.069994+00:00"
}
```

`birka-20261220T222926Z`: exit 1, problems ['kept_damaged'], pruned []

**The administrator deletes that night's files (runbook: `rm …/backups/birka-<time>.*`)** — held (exit 0, 0.0 s)

```sh
rm backups/birka-20261220T222853Z.*
ls backups/ | grep -c birka- || true
```

```
12
```

**The next night** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-ce241cd9b375 Creating 
 Container birka-kept-check-ops-run-ce241cd9b375 Created 
{"started_at": "2026-12-20T22:29:28.889222+00:00", "ok": true, "problems": [], "archive": "birka-20261220T222928Z.dump.age", "bytes": 363564, "rows": 129, "drill": {"ok": true, "restore_seconds": 0.19, "failed": [], "dropped_leftovers": []}, "earlier_checked": 4, "pruned": ["birka-20260911T222858Z.drill.json", "birka-20260911T222858Z.dump.age", "birka-20260911T222858Z.json"], "finished_at": "2026-12-20T22:29:29.359288+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T22:29:28.889222+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T222928Z.dump.age",
  "bytes": 363564,
  "rows": 129,
  "drill": {
    "ok": true,
    "restore_seconds": 0.19,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 4,
  "pruned": [
    "birka-20260911T222858Z.drill.json",
    "birka-20260911T222858Z.dump.age",
    "birka-20260911T222858Z.json"
  ],
  "finished_at": "2026-12-20T22:29:29.359288+00:00"
}
```

**The watcher's next look (started again)** — ran (exit 0, 20.6 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-20T22:29:29.713389Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-20T22:29:31.314223Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-20T22:29:31.378318Z"}
backup-watch-1  | {"logger": "__main__", "queued": 1, "sent": 0, "event": "backup_watch.told", "level": "info", "timestamp": "2026-12-20T22:29:31.936125Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 0, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-1018afd1bf01 Creating 
 Container birka-kept-check-backup-watch-run-1018afd1bf01 Created 
{"state": "OK", "checked_at": "2026-12-20T22:29:51.806989+00:00", "latest": {"finished_at": "2026-12-20T22:29:29.359288+00:00", "ok": true, "archive": "birka-20261220T222928Z.dump.age", "problems": []}}
```

Deleted: ['birka-20261220T222853Z.drill.json', 'birka-20261220T222853Z.dump.age', 'birka-20261220T222853Z.json']. The next night: exit 0, problems [], checked 4, pruned ['birka-20260911T222858Z.drill.json', 'birka-20260911T222858Z.dump.age', 'birka-20260911T222858Z.json']. The watcher `OK`; the API {'state': 'OK', 'latest ok': True, 'reasons': [], 'last good': 'birka-20261220T222928Z.dump.age'}

- held: another night failed the same way, deleting nothing; once the administrator deleted `birka-20261220T222853Z`'s files, the next night held (exit 0, the watcher `OK`) and deleted the night 100 days old (['birka-20260911T222858Z.drill.json', 'birka-20260911T222858Z.dump.age', 'birka-20260911T222858Z.json']); the owner's computer meanwhile kept its whole copy of `birka-20261220T222853Z` (True)

# Part 3 (R2). `birka-20261220T222856Z.dump.age` deleted alone on the server, its manifest left

**The next night** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-5c00091d8c65 Creating 
 Container birka-kept-check-ops-run-5c00091d8c65 Created 
{"started_at": "2026-12-20T22:29:53.604317+00:00", "ok": false, "problems": [{"step": "kept_damaged", "nights": ["2026-12-20T22:28:56+00:00"], "detail": "birka-20261220T222856Z.dump.age: missing"}], "archive": "birka-20261220T222953Z.dump.age", "bytes": 363758, "rows": 131, "drill": {"ok": true, "restore_seconds": 0.193, "failed": [], "dropped_leftovers": []}, "earlier_checked": 4, "pruned": [], "finished_at": "2026-12-20T22:29:54.071688+00:00"}
the night exited 1
{
  "started_at": "2026-12-20T22:29:53.604317+00:00",
  "ok": false,
  "problems": [
    {
      "step": "kept_damaged",
      "nights": [
        "2026-12-20T22:28:56+00:00"
      ],
      "detail": "birka-20261220T222856Z.dump.age: missing"
    }
  ],
  "archive": "birka-20261220T222953Z.dump.age",
  "bytes": 363758,
  "rows": 131,
  "drill": {
    "ok": true,
    "restore_seconds": 0.193,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 4,
  "pruned": [],
  "finished_at": "2026-12-20T22:29:54.071688+00:00"
}
```

**The watcher's next look (started again)** — ran (exit 0, 20.5 s)

```sh
docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch | grep -E 'told|backup_watch' | tail -5
```

```
Container birka-kept-check-backup-watch-1 Restarting 
 Container birka-kept-check-backup-watch-1 Started 
backup-watch-1  | {"logger": "__main__", "event": "backup_watch.stopped", "level": "info", "timestamp": "2026-12-20T22:29:54.417495Z"}
backup-watch-1  | {"logger": "__main__", "every_seconds": 600, "certificate": null, "administrators": 0, "check_in": false, "event": "backup_watch.started", "level": "info", "timestamp": "2026-12-20T22:29:56.022889Z"}
backup-watch-1  | {"logger": "__main__", "deleted": 0, "event": "backup_watch.idempotency_purged", "level": "info", "timestamp": "2026-12-20T22:29:56.088201Z"}
backup-watch-1  | {"logger": "__main__", "queued": 1, "sent": 0, "event": "backup_watch.told", "level": "info", "timestamp": "2026-12-20T22:29:56.908962Z"}
```

**What the watcher says («Резервні копії»'s state)** — ran (exit 1, 1.8 s)

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-backup-watch-run-a94ea9552235 Creating 
 Container birka-kept-check-backup-watch-run-a94ea9552235 Created 
{"state": "FAILED", "checked_at": "2026-12-20T22:30:16.356226+00:00", "latest": {"finished_at": "2026-12-20T22:29:54.071688+00:00", "ok": false, "archive": "birka-20261220T222953Z.dump.age", "problems": [{"step": "kept_damaged", "detail": "birka-20261220T222856Z.dump.age: missing", "nights": ["2026-12-20T22:28:56+00:00"]}]}}
```

The night: exit 1, problems [{'step': 'kept_damaged', 'nights': ['2026-12-20T22:28:56+00:00'], 'detail': 'birka-20261220T222856Z.dump.age: missing'}], pruned []. The watcher `FAILED`; the API {'state': 'FAILED', 'latest ok': False, 'reasons': ['Копія за 21.12.2026 на сервері пошкоджена: з неї вже не відновитися. Видаліть її з сервера за інструкцією з резервних копій.'], 'last good': 'birka-20261220T222928Z.dump.age'}

**The administrator deletes the rest of that night** — held (exit 0, 0.0 s)

```sh
rm backups/birka-20261220T222856Z.*
```

```

```

**The next night** — held (exit 0, 2.2 s)

```sh
docker compose --profile ops run --rm ops && code=0 || code=$?
echo "the night exited $code"
cat backups/last-run.json; echo
```

```
Container birka-kept-check-db-1 Running 
 Container birka-kept-check-db-1 Waiting 
 Container birka-kept-check-db-1 Healthy 
 Container birka-kept-check-ops-run-c63f1ba81c4b Creating 
 Container birka-kept-check-ops-run-c63f1ba81c4b Created 
{"started_at": "2026-12-20T22:30:18.173204+00:00", "ok": true, "problems": [], "archive": "birka-20261220T223018Z.dump.age", "bytes": 363904, "rows": 133, "drill": {"ok": true, "restore_seconds": 0.185, "failed": [], "dropped_leftovers": []}, "earlier_checked": 4, "pruned": [], "finished_at": "2026-12-20T22:30:18.647700+00:00"}
the night exited 0
{
  "started_at": "2026-12-20T22:30:18.173204+00:00",
  "ok": true,
  "problems": [],
  "archive": "birka-20261220T223018Z.dump.age",
  "bytes": 363904,
  "rows": 133,
  "drill": {
    "ok": true,
    "restore_seconds": 0.185,
    "failed": [],
    "dropped_leftovers": []
  },
  "earlier_checked": 4,
  "pruned": [],
  "finished_at": "2026-12-20T22:30:18.647700+00:00"
}
```

- held: with `birka-20261220T222856Z`'s archive gone the next night failed, naming it missing (birka-20261220T222856Z.dump.age: missing), the owner told the same words; once the rest of that night was deleted the next night held (exit 0)

The page's console errors: []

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
 Volume birka-kept-check_caddy_config Removing 
 Volume birka-kept-check_db_data Removing 
 Volume birka-kept-check_web_dist Removing 
 Network birka-kept-check_default Removing 
 Network birka-kept-check_edge Removing 
 Network birka-kept-check_outside Removing 
 Network birka-kept-check_data Removing 
 Volume birka-kept-check_caddy_config Removed 
 Volume birka-kept-check_web_dist Removed 
 Volume birka-kept-check_db_data Removed 
 Volume birka-kept-check_caddy_data Removed 
 Network birka-kept-check_default Removed 
 Network birka-kept-check_outside Removed 
 Network birka-kept-check_edge Removed 
 Network birka-kept-check_data Removed
```

This project's images removed: ['birka-kept-check-api', 'birka-kept-check-backup-watch', 'birka-kept-check-ops', 'birka-kept-check-web']

## Findings

None.
