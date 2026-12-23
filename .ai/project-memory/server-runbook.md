# Server — runbook

How birka goes onto a server, is kept up to date, and is put back. Written
on 2026-10-01 for the Milestone 1 release gate; see the
[release checklist](release-checklist.md). Step 9 was rewritten on
2026-10-02: as first written, its "receive the first real delivery" would
have shut the shared warehouse to the shops' existing stock for good.

**Not done yet:** none of this has been carried out on a production server.
Each command is the one the repository's own checks run, or was run in the
isolated Docker verification of 2026-09-16
([report](docker-postgresql17-verification.md)).

Backups have their own [runbook](backup-restore-runbook.md). This one links
to it at the step where it belongs.

**In Ukrainian:** [server-setup-uk.md](server-setup-uk.md) carries what it
needs, the first install, backups' setting up, the day-to-day running and
what to do when the server does not answer, for the administrator (owner
decision, 2026-10-11); [server-update-uk.md](server-update-uk.md), a new
version, going back and restoring from a copy (2026-12-22). This runbook is
the source: a change to those steps is made in both, and
`backend/tests/unit/test_guide_commands.py` fails when a Ukrainian page's
command is no longer one of the English pages'.

## What it needs

| | |
|---|---|
| A server | Linux with Docker Engine **28 or later** and the Compose plugin (`docker version`): an older engine lets a machine on the server's own network reach a container's unpublished port: the database's, and the API's past Caddy's limits (security review 2026-12-14). 2 vCPU, 2 GB RAM and 20 GB of disk is an estimate for two shops. The CPU part rests on this very stack, Caddy, the API and PostgreSQL pinned to two of a laptop's CPUs in Docker: six sellers asking back to back stayed within every budget, and on one CPU too; the API, one process, uses one CPU at most ([figures](hot-path-budget-report.md#update--2026-12-03-the-servers-own-stack-on-two-cpus), 2026-12-03). Until then it rested on CI's runner, two CPUs then (four now). A hosting's vCPU may be slower than the laptop's: not measured. The nightly drill restores a full copy beside the database, so leave room for two. At five years of two stores selling 150 times a day each (a rehearsal's size, not a shop's), the database was 2.7 GB on the disk and a night 169 MiB, of which the server keeps about ten; the night took half a minute and restoring for real's restore 23 s ([report](older-night-big-dump-rehearsal-2026-12-19-report.md), 2026-12-19). |
| A domain name | its DNS `A` record pointing at the server, and no `AAAA` record: compose gives its network no IPv6, so every IPv6 client would reach the API as one address and share one sign-in limit. Telegram opens a Mini App only over HTTPS; Caddy gets the certificate itself. |
| Open ports | 22 (SSH), 80, and 443 over TCP and UDP (UDP for HTTP/3). Nothing else: the database and the API are never published. |
| The clock | synchronized (`timedatectl` says `System clock synchronized: yes`). Telegram's sign-in data is refused when its time is in the future, or more than an hour old. |
| A Telegram bot | made with @BotFather. Its token signs every sign-in; the server must have the same one. |
| The owner's age key | made on the owner's computer ([backup runbook, step 1](backup-restore-runbook.md#1-the-owners-key-on-the-owners-computer)). Only the public half goes to the server. |
| Who hears of trouble | the owner, through the bot, and an administrator: their Telegram user id (owner decision, 2026-10-03). Not named yet. |
| An outside check-in service | in the owner's name, so a server that dies whole is noticed ([step 8a](#8a-being-told-when-something-fails)). |

Set the server's time zone to Kyiv, so the backup schedule's 03:15 is the
shop's night:

```sh
sudo timedatectl set-timezone Europe/Kyiv
```

## First install

Rehearsed on a laptop, in Docker, on 2026-10-09, from step 3 to step 10
([report](install-rehearsal-report.md)): the people, a store's name, the
first night, an administrator and the trouble the watcher records, the
shops' existing stock from a parser's file, and the check. Telegram itself
was not reached: no message left the rehearsal's network. Restoring and
updating were rehearsed the same day (backup runbook; [a new
version](#a-new-version)). All three again the same evening with the app's
own database role, step 3's commands from `ops`, as they now stand
([report](app-db-role-report.md)); and once more with every container held
([report](container-limits-report.md)). Again on 2026-12-03, at `0041`,
steps 1 to 4 and 6 to 10 (step 5 needs Telegram), then a restore for real
onto a new server. Every command held, as written or with a stand-in the
report names: no `sudo`, Caddy on a laptop's port with its own
certificate, the app used through its API rather than its screens. The
shops' existing stock came from two files, a page typed by hand and a file
removed, then a paper sale of the first days
([report](install-restore-rehearsal-2026-12-03-report.md)). Steps 2 to 4
once more on 2026-12-04, step 1 by a clone of the checkout, on a Docker
engine with nothing cached, every image and library fetched as a new
server fetches them
([report](build-from-nothing-rehearsal-2026-12-04-report.md)); the same
day for `linux/amd64`, under emulation, with an update and going back
after it ([report](amd64-build-rehearsal-2026-12-04-report.md)). Steps 1 to
4 and 6 to 10, then a restore, once more on 2026-12-22, on that day's
refreshed images: every command held
([report](install-restore-rehearsal-2026-12-22-report.md)).

### 1. The code

```sh
sudo mkdir -p /srv/birka && sudo chown "$USER" /srv/birka
git clone https://github.com/mainvuzol/birka.git /srv/birka
cd /srv/birka && git checkout <the release commit>
```

Deploy a commit whose CI passed, all of it.

Caddy reads `infra/Caddyfile` without any privilege of root's
([ADR-0017](../decisions/ADR-0017-what-a-container-may-do.md)): the file
must be readable by everyone, as a checkout with the usual umask leaves it
(`ls -l infra/Caddyfile` shows `-rw-r--r--`; else `chmod 644
infra/Caddyfile`).

### 2. The settings

```sh
cd /srv/birka/infra
cp .env.example .env && chmod 600 .env
```

In `.env`:

| | |
|---|---|
| `BIRKA_APP_ENV` | `production`, the default since 2026-10-03. The API then refuses to start without the bot token and a session secret of at least 32 bytes, and hides its API docs. |
| `BIRKA_DOMAIN` | the domain, e.g. `shop.example.com` |
| `BIRKA_EDGE_SUBNET` | empty: `172.30.53.0/24`, Caddy's network inside the server, from which alone the API believes the address Caddy forwards. Another private /24 only if `docker compose up` says the pool overlaps another network |
| `POSTGRES_PASSWORD` | long and random: `openssl rand -base64 32` |
| `BIRKA_APP_DB_PASSWORD` | another, the same way. The API and `backup-watch` connect as `birka_app`, which reads and writes rows and may change nothing else; the owner above migrates and backs up ([ADR-0016](../decisions/ADR-0016-the-apps-database-role.md)) |
| `BIRKA_TELEGRAM_BOT_TOKEN` | from @BotFather |
| `BIRKA_SESSION_SECRET` | `openssl rand -base64 48` |
| `BIRKA_BACKUP_AGE_RECIPIENTS` | the owner's public key, `age1…` |
| `BIRKA_ADMIN_TELEGRAM_IDS` | the administrator's Telegram user id, comma-separated if there are several ([step 8a](#8a-being-told-when-something-fails)) |
| `BIRKA_HEARTBEAT_URL` | the outside service's check-in address ([step 8a](#8a-being-told-when-something-fails)). Anyone holding it could check in on the server's behalf, so it stays in `.env` |
| `BIRKA_SENTRY_DSN` | empty: error details stay in the server's log (owner decision, 2026-10-03). Setting it turns Sentry on, scrubbed as ADR-0010 says |

**Keep a copy of `.env` in the password manager.** It is in no backup.

**Then ask the server whether it is ready:**

```sh
sh /srv/birka/infra/check-server.sh      # "Nothing to fix. Go on with step 3."
```

It reads Docker's version, the processors, memory and disk, the clock and
its zone, the ports, the way out to what the build and the app need, the
domain's records, and `.env`. It changes nothing and prints no secret. `FIX`
says what to put right, and how; `look` is what only a person can judge,
the hosting's firewall for one. It may be run before `.env` exists too, on a
server not chosen for good yet.

### 3. Build, and the database

```sh
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)   # the version the app and its errors name
docker compose build
docker compose --profile ops build ops
docker compose up -d --wait db
docker compose --profile ops run --rm --no-deps ops alembic upgrade head
docker compose --profile ops run --rm --no-deps ops alembic check     # "No new upgrade operations detected."
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # "birka_app: created", "… tables: read and write"
```

Migrations never run by themselves when the API starts. Each one is a step
a person takes, from `ops`, as the database's owner: the API's own role may
not change the schema. `scripts.app_role` gives that role, `birka_app`, its
password from `.env` and its rights, and changes nothing when run again
(ADR-0016).

### 4. Start it

```sh
docker compose up -d
# Caddy answers 502 for the few seconds the API takes to start, and at the
# first start refuses the connection until it has its certificate: retry.
curl -fsS --retry 30 --retry-delay 2 --retry-all-errors https://<domain>/api/v1/health    # {"status":"ok","environment":"production"}
curl -fsS https://<domain>/api/v1/ready     # {"status":"ready"}: the database answers and its schema is current
docker compose ps                           # the api says (healthy) within a minute or two
```

If the first `curl` still fails with an SSL error, Caddy has no certificate
yet: `docker compose logs caddy` says why, usually the domain's `A` record
or a closed port 80 or 443 ([what it needs](#what-it-needs)).

`up -d` starts five things:
- the database;
- the API;
- `backup-watch`;
- Caddy;
- `web`, which builds the app into Caddy's volume and exits. That is the one
  container that is supposed to stop.

### 5. The bot opens the app

In @BotFather:
1. Choose the bot.
2. Open Bot Settings, then Menu Button.
3. Set the button's URL to `https://<domain>/`.

Then open the bot in Telegram and press the button. The app shows «Доступу
ще немає», with the Telegram ID of whoever opened it (not a phone number).

### 6. The owner, and the shop's places

The owner opens the app as in step 5 and passes on the Telegram ID it shows.
Then:

```sh
docker compose run --rm --no-deps api python -m scripts.seed_organization \
  --telegram-user-id <the owner's Telegram ID> --owner-name "<name>" --org-name "<shop>" \
  --main-name "<the main store's name>" --second-name "<the second store's name>"
```

This creates:
- the stores `MAIN` and `SECOND`, with the names given (by default
  «Основний магазин» and «Другий магазин»);
- one warehouse both stores share;
- each store's own «Брак»;
- the default roles;
- the owner, with the owner's role in every store.

Add `--with-child-warehouse` if the second store has a warehouse of its
own. That warehouse is private to `SECOND`. Even the owner reaches it only
with a role in `SECOND` itself (`scripts.people grant … --store SECOND`, step
7). The seed is safe to run again: it keeps what exists. So the flag may
also come later, once the shops trade: the same command with the flag adds
that warehouse alone. Keep the first run's `--org-name` exactly
(`scripts.people list` shows it in brackets). The seed finds the
organization by that name: another name makes a second one, with the owner
in both, and then the owner cannot sign in at all. The stores keep their
names, and the shared warehouse's stock and who works where stay as they
were (rehearsal, 2026-12-03). The flag on the seed's first run makes all
four warehouses at once (rehearsal, 2026-12-04).

**A name is changed later on the owner's word**, as people are:

```sh
docker compose run --rm --no-deps api python -m scripts.stores rename \
  --approved-by <the owner's Telegram ID> --store MAIN --name "<the new name>"
```

The owner closes the app and opens it again from the bot (within the hour
«Спробувати ще раз» works too) and is in.

### 7. The people

Each seller opens the app as in step 5 and passes on their Telegram ID
(«Скопіювати ID»). On the
owner's word:

```sh
docker compose run --rm --no-deps api python -m scripts.people grant \
  --approved-by <the owner's Telegram ID> --telegram-user-id <their Telegram ID> \
  --store MAIN --role SELLER
docker compose run --rm --no-deps api python -m scripts.people list
```

A seller of the second store: `--store SECOND`. A manager: `--role MANAGER`,
with `--store` for one store or `--all-stores` for every store. See the
[people report](people-report.md) for removing someone, or turning them off
in every store.

**The second store's own warehouse** (step 6) is reached only through a
role in `SECOND` itself. A role in every store does not reach it, the
owner's included: whoever holds only that one is not offered the warehouse,
does not see its list, and is refused there. So, on the owner's word, before
its list (step 9), the same `grant … --store SECOND`:
- `--role OWNER` for whoever approves its list (Q5). For the owner, that
  is their own Telegram ID, as both `--approved-by` and
  `--telegram-user-id`;
- `--role MANAGER` for whoever fills it and answers its lines, if not the
  same person;
- `--role SELLER` for whoever sells from it.

A role given counts on the server at once: nobody signs in again
(rehearsal, 2026-12-03, through the API). The app reads a person's stores
when it opens, so someone given a store closes the app and opens it again
from the bot. Tried on the app's pages on 2026-12-04: reopened, the store
given back is there.

**Taken out of a store while their phone keeps a sale there** (rehearsal,
2026-12-04, on the app's pages, a sale kept from `SECOND`'s own warehouse
with no network): back on the network, the phone resends it, and:
- out of their last store, they are turned off: «Доступ до магазину
  закрито. Зверніться до власника.», and the phone keeps the sale;
- out of one store of two, that store is no longer theirs: «Немає доступу
  до цієї операції або складу. Зверніться до менеджера.», and the phone
  keeps the sale. They work in the other store meanwhile;
- still holding a role in every store, they lose only `SECOND`'s own
  warehouse: «Продаж не записано: у вас більше немає доступу до цього
  складу…». Nothing was recorded; the phone lets it go, and the paper goes
  to the manager. A sale of theirs recorded there before is answered as
  recorded when it is resent (tried through the API).

A sale the phone keeps out of a store no longer theirs waits until the same
`grant` gives the store back and the app is reopened: then it is recorded
once. A return and an order's step («Відправлено») kept there do the same,
with the same words: tried on the app's pages, 2026-12-04
([report](second-store-screens-rehearsal-2026-12-04-report.md)).

**A role changed rather than taken away:** `grant` with another `--role` on
the same store takes the old role away. A manager made a seller while their
phone kept a stocktake's count: back on the network the count is refused,
nothing recorded, and the phone lets it go: «Підрахунок не записано: у вас
більше немає права проводити інвентаризацію. Зверніться до власника.» The
stocktake they started stays open for whoever may still count there: the
owner finished it with «Продовжити» on its tag (tried on the pages,
2026-12-04).

**A lost phone** (owner decision, 2026-10-03): on the owner's word, end
every sign-in of that person. They keep their stores and roles, and open the
app again on the new phone.

```sh
docker compose run --rm --no-deps api python -m scripts.people sign-out \
  --approved-by <the owner's Telegram ID> --telegram-user-id <their Telegram ID>
```

Whoever holds the lost phone could still open the app through the person's
Telegram: the person must also end that phone's Telegram session
(Telegram → Settings → Devices). Turning someone off in every store ends
their sign-ins too, and a later grant does not bring the old ones back.

### 8. Backups

Follow the [backup runbook](backup-restore-runbook.md#setting-it-up), steps
2–4, from `/srv/birka/infra`:
- the first night by hand;
- the owner pressing «Start» in the bot, so the bot may write to them;
- the crontab line;
- the read-only user for the owner's computer.

**The release is not done until the owner's «Резервні копії» section shows
a good night.** It is a row under «Ще», saying «в порядку, уночі о …»;
when a night or the server needs the owner, «Ще» carries a dot in the
warning's colour and the row says «потрібна ваша увага».

### 8a. Being told when something fails

The owner decided on 2026-10-03 who hears of trouble on the server, and how
([ADR-0011](../decisions/ADR-0011-failures-are-visible.md)). `backup-watch`
looks every minute. When the app has not answered for 5 minutes, the disk is
nearly full, or nobody has managed to sign in for 10 minutes, the bot tells:
- the owner;
- the administrators in `BIRKA_ADMIN_TELEGRAM_IDS`.

It writes once when the trouble starts, once a day while it lasts, and once
when it works again. From 9:00 to 20:00, Kyiv time, its messages arrive with
a sound; at other hours, silently. The «Резервні копії» section shows the
same troubles, and when the watcher last looked.

Since 2026-10-04 the same watcher also tells **a drawer's difference** found
at a store's close ([ADR-0012](../decisions/ADR-0012-cash-and-card.md)).
That message is about the shop, not the server:
- it goes to the network's owner only, never the administrators, and never
  to whoever closed;
- it is always silent, at any hour, as backup messages are;
- it is sent once the reason is written, or 15 minutes after the close, and
  retried for a day;
- it needs nothing set up beyond the owner's «Start» in the bot (step 8).

Since 2026-10-10 it also tells **a finished stocktake of a whole
warehouse** ([ADR-0022](../decisions/ADR-0022-warehouse-stocktake.md)): to
the network's owner only, never whoever finished it, always silent, written
when it is finished and retried for a day, with nothing more to set up.
One waiting when the server goes back by the code alone is sent by the
older release's watcher, once, when Telegram answers (rehearsed 2026-12-19,
[report](bot-during-update-rehearsal-2026-12-19-report.md)).

1. **The administrator** opens the shop's bot and presses «Start», then
   opens the app from it: «Доступу ще немає» shows their Telegram ID. Put
   it in `BIRKA_ADMIN_TELEGRAM_IDS`, and `docker compose up -d backup-watch`.
   `docker compose logs backup-watch | grep backup_watch.started` shows how
   many administrators it has: a part of the setting that is not a number is
   dropped, rather than stopping the watcher and every alert with it.
2. **The outside service.** A dead server cannot say so, so the owner opens an
   account with a service that waits for check-ins, for example
   Healthchecks.io or UptimeRobot:
   - **a check-in check** ("heartbeat" or "cron job"): every 10 minutes,
     with 10 minutes' grace. Its URL goes in `BIRKA_HEARTBEAT_URL`, then
     `docker compose up -d backup-watch`. The watcher checks in only while
     it is looking, the bot works, and someone can be told, so the
     service also hears of a hung watcher or a revoked bot token;
   - **an address check** of `https://<domain>/api/v1/ready`, every 5
     minutes, if the service offers one;
   - its alerts go to the owner's Telegram or e-mail.

   The service learns the site's address and that the server is alive,
   nothing of the shop's.
3. **Try it, before the shops use the app:**
   ```sh
   docker compose stop api       # wait 6 minutes: the bot says the app is not answering
   docker compose start api      # within a minute: it works again
   docker compose stop backup-watch   # wait 25 minutes: the outside service writes to the owner
   docker compose start backup-watch
   ```

What each message means, for whoever looks after the server:

| The bot says | Look at |
|---|---|
| the app's server does not answer | `docker compose ps` and `docker compose logs --since 15m api`: a setting the API refuses to start with is named in its last lines |
| the database does not answer | `docker compose ps db`, `docker compose logs --since 15m db`, and the disk (`df -h /`). If `docker compose logs --since 15m api` says `InvalidPasswordError` or `InsufficientPrivilegeError` beside `database.unreachable`, the database answers but refuses the API's role: missing, as after a restore, or without its rights, or with a password not the one in `.env`. Then `docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role`. No `db` line in `docker compose ps` and no `birka_db_data` in `docker volume ls`: the database is gone with its disk. `db` `Restarting` in `docker compose ps`, its log ending in a `FATAL` line about its files («database files are incompatible with server»), `birka_db_data` still listed: its files are broken (rehearsed 2026-12-19). Either way, [going back, 3](#going-back), on the same server, the database lost |
| the database is not updated for this version | the migration was not run, or failed: [a new version](#a-new-version) |
| the disk is running out | `docker system df`, then `docker image prune -f && docker builder prune -f --filter until=720h`; the backups directory; a night that kept failing keeps every copy (backup runbook) |
| nobody can sign in, maybe the clock | `timedatectl`: `System clock synchronized: yes` |
| nobody can sign in, maybe the bot token | the token in `.env` against @BotFather; after changing it, `docker compose up -d api backup-watch` |

### 9. The shops' existing stock, before anything moves

**Nothing is received, sold or corrected until this step is done.** A
warehouse takes an opening balance only while nothing has ever been
recorded in it (owner decision, 2026-09-29, Q1). Its first receipt, sale,
«фізично є» or stock correction closes it to an opening list for good, and
so does an approved list: each warehouse takes one. Both stores sell from
the one shared warehouse, so a single delivery received there ends this way
in for everything the shops already hold.

On 2026-10-01 the owner allowed two ways in, and on 2026-10-08 chose the
second (business rules, "going live" and "the shops' existing stock"):
photos of the notebooks, read by a parser into files in Birka's format,
which go into the warehouse's list in «Початкові залишки» and are reviewed
there, line by line. Lines typed or pasted in the app remain, and may join
the same list: a page the parser could not read is typed by hand (owner,
2026-10-08). Nothing in a file becomes stock on its own word.

**First, the largest warehouse is counted** (owner, 2026-10-08). The shops
counted the notebooks of their largest warehouse roughly, pages × lines per
page, and it comes to at most 5 000 (owner, 2026-10-09). If a warehouse's
files still come out above 5 000 (the validator gives the exact lines
before the first is uploaded), stop: the limit is raised first, by a
separate change to the ledger (the approval and its reading of the
reservations), before that warehouse goes live. A warehouse is not taken in
parts across several lists: it takes one list, once. See "how large a list
may be", below.

For each warehouse, in this order:

1. **The count.** Photograph the notebooks and tables as they stand on one
   day. The shop goes on selling on paper and keeps those sales. The photos
   stay with the shop: Birka keeps only each photo's name and the line's
   number on it, so the photos keep the names the parser read them under.
2. **The files.** The parser reads the photos into files in Birka's format
   ([`formats/birka-stock-list/`](../../formats/birka-stock-list/README.md)):
   one notebook a file, or one file per group of whole photos, at most
   1 000 lines each. Check every file before it goes to the shop, with the
   reference validator, from `backend/` of the repository with its
   requirements installed:

   ```bash
   python -m scripts.check_stock_file FILE.json
   ```

   It prints `OK` with the file's lines and photos; otherwise it prints every
   problem with its line, and exits 1. The file then reaches the phone of
   whoever uploads it, saved to the phone's files (from a Telegram chat,
   say). The drill on an Android, an iPhone and Telegram Desktop (release
   checklist, row 26) has not been run yet: Telegram Desktop is expected to
   work but has not been tried either.
3. **The catalogue.** A line is answered by picking a model, so every model
   the list names is created in «Каталог», before or during the review.
   Sellers may do this too. A split confirmed by a tap (step 5) needs each of
   its sizes in the catalogue under the same spelling.
4. **The list.** The owner or a manager (`snapshot:import`):
   - in «Початкові залишки», «Новий список», chooses the warehouse and
     «Завантажити файл» with the first file. Before it is sent, the app
     shows its lines, photos and price kind, and the warehouse it goes to;
   - in the list, «Додати файл» for every further file, and «Додати рядки
     вручну» for a page the parser could not read;
   - «Прибрати файл» for a file put in by mistake, the wrong notebook or the
     wrong warehouse: its lines and their answers go, and the rest of the
     list stays. No reason is asked; the history shows who and when. The
     last file is not removed: reject the list instead, which releases the
     warehouse. A removed file may be added again, as a new file.

   The same file is refused a second time. A file whose photos and lines
   are already in another file of the list is taken, and the app says how
   many: remove it if it is a repeat. A list typed by hand starts with
   «Вставити текст» instead, and takes files the same way.
5. **The review.** Answer every line, file by file:
   - the model;
   - the size, or «Розмір невідомий»;
   - where the count came from;
   - or «Не товар», with a reason.

   Each line shows its photo and line («Фото: IMG_0412.jpg, рядок 4») and
   the parser's reading, as a hint. The parser's count is only a hint unless
   the line itself says «шт»: a person states the count, with a note. A line
   that writes each size joined to its count by a sign («S-1 M-2 L-1»,
   «Лоран M-3»), and nothing beside them but a price, a count with «шт» or
   a length, is confirmed by a tap, «Як у рядку, по розмірах»; «M 3», with
   a space alone, is a bare number, and «S-1 M-2 L-1 разом 5» is answered
   with a note. A record that may also be a range of sizes is asked about
   first, «Запис «42-44» — це:»: a number size whose count, also a number,
   reads as a larger size after it («42-44», «98-104»), whatever the
   catalogue holds, or a record whose count or whole is a size of the
   catalogue («M-3» with a size «3»). The tap is offered only
   after «Розмір 42 — 44 шт» is chosen; a range is answered with the sizes
   and a note (owner, 2026-10-09). Headings, totals and crossed-out lines
   come with the parser's note, and a person decides each (owner,
   2026-10-08).

   **Create sizes before answering by size.** A size created after a line
   is answered by size can make its record a possible range («M-3» once a
   size «3» exists): the approval is then refused, naming the lines, «Рядки
   … треба розібрати ще раз: запис у них тепер може бути діапазоном
   розмірів.» Open each, say what the record means, and approve again.
6. **The approval.** The owner (`snapshot:approve`) approves the list, and
   it becomes the warehouse's stock. It cannot be undone. A rejected list
   changes nothing, and a new one may be started.

   **A child store's own warehouse** (`--with-child-warehouse`) is private
   to `SECOND` (step 6). Its list is filled and answered by someone holding
   `snapshot:import` in `SECOND` itself, and approved by whoever holds the
   owner's role there (Q5). The network's owner and managers do not reach
   it through their network-wide roles: the roles in `SECOND` it needs are
   given in step 7. Beyond its list, rehearsed there on 2026-12-04: a
   stocktake, sales, transfers both ways, an order, returns through either
   store, the drawer's close and the reports
   ([report](second-store-deeper-rehearsal-2026-12-04-report.md)).
7. **The paper sales.** Sales made on paper since the count are entered at
   the till only after the approval (Q2), with the mark «з паперу» (owner
   decisions, 2026-10-15 and 2026-10-16): «Вношу продаж з паперу» →
   «Перші дні, до затвердження залишків» → the paper's day, within the last
   two weeks, and its time. Each is dated the day it is entered, and its
   money comes into the drawer. Returns and debt payments of those days go
   the same way. One entered before the approval closes the warehouse to
   its list. Until a warehouse records anything, its list approved or its
   first delivery received, the till says to sell on paper there.
8. **Only then** are new deliveries received and sales made in the app.

**How large a list may be.** One list opens a warehouse, once, and its
approval writes it in one transaction (ADR-0014 §10, measured 2026-10-08;
the owner kept the limit the same day):
- at most **5 000 lines**, a removed file's lines not counted, and **5 000
  answers** of a model, a size and a count; a line naming several sizes
  takes one answer per size, so count each size of such a line;
- each file, or each text typed in, at most 1 000 lines and 100 000
  characters; at most 1 000 parts — files and lines typed by hand —
  removed ones included (reading R-e, confirmed as built by the owner on 2026-10-09).

The list shows how much of both is used.

**A warehouse larger than that cannot be taken in one list yet,** and a
warehouse takes only one: never in parts across lists. The shops' rough
count came to at most 5 000 (above); the validator then gives each file's
exact lines before the first is uploaded. Above 5 000, the limit is raised
first, by a separate change to the ledger under its own review, measured
again, before going live (owner, 2026-10-08). Above 7 274 answers on the server's
PostgreSQL 17 (about 6 500 on 16) the ledger's own read of the reservations
fails, whatever limit the code sets.

**The shared warehouse's list belongs to both stores** (owner, 2026-10-08).
The managers of either store who may import lists there see it in
«Початкові залишки», add files to it and answer its lines, and the owner
approves it from either store. The app offers no second list for a
warehouse whose list waits: it names that list and opens it. Two people
starting lists for one warehouse at the same moment from the two stores
can still make two. Only one can be approved: reject the other, and add
its files to the first. While the warehouse is paused, its list is seen
only from the store that started it.

**The store that started the list stops trading** (owner, 2026-10-09).
While it is blocked or archived, its list is not approved, nor filled or
answered: the list page, seen through the other store, says so, and of what
changes the list offers only «Відхилити список»; its files can still be
read («Файли списку»), to add them to a new list. Then:
1. a manager of the other store, or the owner, opens the list in
   «Початкові залишки» through that store and rejects it, saying why. The
   warehouse is released at once;
2. through the same store, «Новий список» for that warehouse, and its files
   added again, the same files from the shop. Their lines are answered
   anew: the answers of the rejected list stay only in its history.

If the warehouse is paused too, the other store does not reach the list:
open the warehouse first, or let the store trade again.

Rehearsed through the API on 2026-12-04 for the shared warehouse, its
store blocked: as written. Again on the app's pages the same day
([report](second-store-screens-rehearsal-2026-12-04-report.md)), with the
store blocked and with it archived: the page through the other store says
«Магазин «…», що почав цей список, не працює: список можна лише відхилити, а
файли додати до нового списку.», and the list was rejected there. Nothing in
the app pauses a warehouse: it is a change in the database
(`stock_location.is_active`), the operator's. Paused that way, the list was
on the starting store's page only, and with that store blocked too, on
nobody's. **A child store's own warehouse** is never
reached through the other store, so while the child store is blocked
nobody reaches its list, not even to reject it. Let the store trade again
first (rehearsal, 2026-12-04, through the API).

**The same, when that store may no longer receive goods there** (review,
2026-10-09), its access row to the warehouse having been changed. Through
the other store the list is then only rejected too, and a refused command
says «Магазин «…», що почав цей список, більше не може приймати товар на цей
склад: список можна лише відхилити.» Reject it, and start the new list, as
above.

**While a list waits, the warehouse waits** (owner, 2026-10-02), for the
whole review, even days (owner, 2026-10-08). The app refuses every receipt,
sale and correction there until the list is approved or rejected, and says
so; the shops sell from it on paper meanwhile, and those sales are typed
after the approval. So start the list when its files are ready. A list
typed for a warehouse that already has history holds nothing back.

**A delivery that arrives after the count** is received only after the
approval (Q1). Keeping that order is the responsibility of whoever enters the
goods (owner, 2026-10-02). A paper sale of goods from such a delivery needs
the delivery received first, or the till finds the shelf short.

**Goods found later go in through «Приймання», with their size**: whoever
enters them knows it (owner, 2026-10-02). The warehouse takes no second
opening list: one can still be started, as a record, and it holds nothing
back, but its approval is refused, the warehouse having history. Reject it
(rehearsal, 2026-10-09).

### 10. Check it, with nothing invented

Everything recorded in production is real, so do not test with made-up
sales. The owner, from a phone:
- signs in, and chooses a store. Its address in `docker compose logs api` is
  the phone's, not a `172.…` one: the sign-in limit counts by it;
- opens «Залишки», and finds there what the approved list said, less the
  paper sales entered since.

Then the first real delivery proves «Приймання», and the first real sale
proves the till.

## Keeping it running

| | |
|---|---|
| Is it up? | `docker compose ps` (the api says `healthy`), and `curl -fsS https://<domain>/api/v1/ready`. `backup-watch` asks the same every minute and the bot tells the owner and the administrators ([step 8a](#8a-being-told-when-something-fails)). |
| The API's log | `docker compose logs --since 1h api`. Each service keeps at most 5 × 10 MB. A request is logged without its query string, so a debt search by name or phone never reaches it; it shows the seller's address. Every line of a request carries its `request_id`. |
| A seller's «Номер запиту» | the first 8 characters of a `request_id`: `docker compose logs api \| grep <them>` finds the request and its error. |
| A page left open past its session | A seller stays signed in 12 hours (owner, 2026-10-03). After that the page's next request says «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті.», and «Незавершене збережено.» when the phone keeps an operation. Reopened from the bot's button, it signs in and sends what it kept, once. It never signs in again by itself (rehearsed with a session of 180 s, 2026-12-04). A page reloaded over an hour after its launch sends that launch again and is refused (`identity.sign_in_refused`, `expired`); it says «Відкрийте застосунок знову кнопкою в боті вашого магазину.», and the bot's button signs in (rehearsed 2026-12-19, [report](past-six-old-launch-rehearsal-2026-12-19-report.md)). |
| A broken screen | the app notes it in the API's log as `client.error`: which screen, which error, the version and the request's number, nothing about the person. `docker compose logs api \| grep client.error`. |
| The watcher | `docker compose logs --since 1h backup-watch`. `backup_watch.server_trouble` is a trouble told; `checked_in` / `check_in_withheld` the outside check-in; `bot_token_refused` a bot token Telegram no longer accepts; `idempotency_purged` the hourly cleanup. |
| Last night's backup | `docker compose run --rm backup-watch python -m scripts.backup_watch --status` (exit 0 only if OK). The owner sees the same in the app. |
| Disk | `df -h /`. The database, the server's ~10 backups and the nightly scratch copy share it. Under 15 % or 3 GB free, the bot says so. Old images build up with each update: see [a new version](#a-new-version). |
| Errors | In the API's log (owner decision, 2026-10-03: not Sentry yet). Setting `BIRKA_SENTRY_DSN` turns Sentry on for the API and `backup-watch`. Request bodies, query strings, sign-in data, tokens and the values a refused database row repeats are scrubbed before anything leaves; an event is tagged with its request id, the build (`BIRKA_RELEASE`) and the process. |
| The site's certificate | `backup-watch` asks Caddy for it on every look. A week before it runs out the owner hears from the bot, at most once a day (owner decision, 2026-10-03). `backup_watch.certificate_unread` in its log is expected before the first certificate is issued, or while Caddy restarts. |

**Never run `docker compose down -v`.** `-v` deletes the database's volume,
and with it everything since last night's backup.

## When the server does not answer

The owner decided on 2026-10-04 that the shops go on selling on paper, and
type it in when the server answers
([ADR-0013](../decisions/ADR-0013-the-server-is-unreachable.md)).

**What has already happened by the time anyone looks:**
- After 5 minutes the bot has told the owner and the administrators:
  «⚠️ Сервер застосунку не відповідає. Продавці продають на папері.»
  ([step 8a](#8a-being-told-when-something-fails)). Nobody needs to phone.
- The sellers' phones say «Сервер не відповідає. Продавайте на папері…», and
  the shops sell on paper as their page says:
  [paper-when-the-server-is-down.md](paper-when-the-server-is-down.md).
- A phone whose operation got no answer keeps it, shows since when it waits,
  and its paper line is marked «у телефоні — <ім’я>» — but for «Каса»'s,
  never typed from paper: its banner says the phone checks it itself
  (owner, 2026-10-21, В2).
- When the whole server is dead, the app does not open at all. Only the
  outside service tells ([step 8a](#8a-being-told-when-something-fails), 2),
  once it is set up.
- When one shop has no internet, the app does not open there either, and
  nobody is told, not even by the outside service: the server answers
  everyone else. The seller checks the shop's internet and, if there is
  none, tells a manager, and the shop sells on paper meanwhile (owner,
  2026-10-08).

**What the administrator checks,** in this order:
1. `docker compose ps`: is every service up, and the api `healthy`?
2. `curl -sS https://<domain>/api/v1/ready` from outside: `ready`, or the
   reason, `database` or `schema`. Not `-f`: on a 503 it hides the body, and
   with it the reason.
3. `docker compose logs --since 15m api` and `docker compose logs --since 15m db`.
   A request refused because the database did not answer is the line
   `request.unavailable`, with `DATABASE` or `SCHEMA`: the phone got a 503
   and the paper text, not an error with a number.
4. The disk: `df -h /`.
5. Then the table under [step 8a](#8a-being-told-when-something-fails), for
   what the bot's message names.

**When it answers again:**
- The bot says «✅ Сервер знову відповідає: продажі з паперу можна вносити.»
  It tells the owner and the administrators, not the shops: **tell the shops**
  to type everything from paper before the drawer is closed (their page,
  step 6). If it answers before 6:00 the same night, the seller types
  everything from paper first, then closes the drawer; if it does not, the
  drawer is closed the next evening (owner, 2026-10-07).
- **Open the app on every phone that holds a kept operation.** It checks it
  by itself once the store is chosen: «… підтверджено» (a return:
  «Повернення записано один раз»), or «… не записано», and only then is its paper
  line typed. A return to a supplier is the exception (and, by the code, a
  supplier's invoice): the app opens on «Постачальникам» with its banner,
  and it is checked only at its button, «Перевірити результат повернення»
  (rehearsed 2026-12-07, [report](kept-work-rest-rehearsal-2026-12-07-report.md)).
  An invoice's payment, opened again, showed «Накладні» with «Оплату ще не
  підтверджено» and went at «Перевірити результат оплати» (rehearsed
  2026-12-19, [report](more-kept-before-going-back-rehearsal-2026-12-19-report.md));
  its set-off and its write-off the same, at «Перевірити результат заліку»
  and «Перевірити результат списання» (rehearsed 2026-12-19,
  [report](set-off-write-off-before-going-back-rehearsal-2026-12-19-report.md)). A phone left closed keeps it. A
  lost phone's lines go to a manager, who checks its sales and returns in
  «Звіт» and its debt payments in «Покупці» («Борги» until 2026-11-01)
  before typing them: «Звіт» shows debt payments only as one sum, and each
  debt's history in «Покупці» names who took each payment and when
  (owner, 2026-10-08).
- **A store blocked, or a warehouse closed, while a phone keeps an
  operation there** holds that phone in that store until the store trades
  again or the warehouse reopens: the server refuses the resend before it
  looks the operation up. Once it does, the phone checks it by itself the
  next time the app is opened in that store, or at its button. The phone
  works in other stores meanwhile (owner, 2026-10-08;
  [risk register](known-risks.md#the-server-is-unreachable--2026-10-08)).
  Rehearsed on the app's pages on 2026-12-12 with a sale kept at a blocked
  store: the resend was refused with «Магазин заблоковано власником:
  операції в ньому зупинено.» and kept. Opened again, the app of each of the
  store's own people showed only «Магазин заблоковано власником з …». Once
  the store traded again, the app opened there recorded the sale once
  ([report](blocked-store-people-rehearsal-2026-12-12-report.md)). A return
  kept there went the same way. A seller of both stores, with a sale kept
  there, found the blocked store named at the app's door «Заблоковано
  власником з …»; the other store opened whole, and his delivery there was
  recorded meanwhile ([report](blocked-store-more-rehearsal-2026-12-12-report.md)).
  An order's «Відправлено» kept there went the same way as the sale and
  the return; the blocked store, chosen at that door, opens on the same
  plate as its own people's, with «Змінити магазин» back to it
  ([report](blocked-order-step-rehearsal-2026-12-12-report.md)).
  A delivery and a stock correction kept there went the same way, each
  sent once when the store traded again
  ([report](blocked-delivery-correction-rehearsal-2026-12-12-report.md)).
  So did a stocktake's count. A drawer's close kept there is held while the
  store is blocked, but a block of more than ten minutes makes it too late:
  once the store trades again it is refused, nothing recorded, and the page
  says «Підрахунок не записано — він дійшов надто пізно. Перерахуйте касу
  ще раз і закрийте.»; counted again on that screen, it is recorded
  ([report](blocked-counts-rehearsal-2026-12-13-report.md)). An expense
  from the drawer and a buyer's payment of a debt kept there went as the
  sale did, each sent once when the store traded again
  ([report](blocked-money-rehearsal-2026-12-13-report.md)). So did
  «Розмін», cash put into the drawer
  ([report](blocked-elsewhere-rehearsal-2026-12-13-report.md)). A close
  held through a block shorter than ten minutes is recorded once the store
  trades; past 06:00 by the phone's clock the page says instead «… Закрийте
  касу, як завжди, увечері: цей день увійде в те закриття.»
  ([report](blocked-drawer-hours-rehearsal-2026-12-13-report.md)). While a
  store is blocked, its buyers pay at another store's till: «Внесок», the
  whole phone, «Шукати за цим номером», the debt under «Магазини, що не
  працюють». The money is that store's drawer's; the debt stays the blocked
  store's, its history naming the store that took it
  ([report](elsewhere-lands-rehearsal-2026-12-13-report.md)); by card, the
  card is shown beside that store's drawer and counted in its «Звіт»
  ([report](elsewhere-card-report-rehearsal-2026-12-13-report.md)). Its
  way is changed at that store's «Каса», the blocked store's state
  aside, and the corrected money lands there too
  ([report](elsewhere-way-fix-rehearsal-2026-12-13-report.md)); found
  after that store's close, the owner's fix explains that close
  ([report](elsewhere-close-explained-rehearsal-2026-12-13-report.md)).
  A store archived holds it the same way: each resend is refused with
  «Магазин закрито, він в архіві: операції в ньому не проводяться.», and a
  seller of that store alone sees «Магазин закрито, в архіві з …». Opened
  again on «Магазини», each phone reopened there settled once (rehearsed
  2026-12-05, [report](kept-work-going-back-rehearsal-2026-12-05-report.md)).
  Archiving is refused while the store's own warehouse holds goods or an
  order is open; the owner's sheet names each under «Що лишилось у
  магазині» («Власний склад «…» · N шт.», «Відкриті замовлення · N»). It
  reads the server, not the phones: a cancel kept unsent leaves its order
  open until the phone sends it, and a delivery into the store's own
  warehouse kept across the archive lands once the store is opened again
  (rehearsed 2026-12-07, [report](kept-work-rest-rehearsal-2026-12-07-report.md)).
- **Expect the pair** if a close came between: a cash sale of the outage
  typed after that day's close shows +X on that close and −X on the next,
  each with its reason «Продаж під час збою». A return or a debt payment
  typed so leaves it the other way round, −X then +X, each «Повернення чи
  внесок під час збою». Each reason is one tap under «Чому не збігається?»
  (rehearsed 2026-12-13 with a real outage:
  [a sale](outage-paper-close-rehearsal-2026-12-13-report.md),
  [a return and a payment](outage-return-payment-close-rehearsal-2026-12-13-report.md)).
  A card or a transfer typed so leaves the cash alone, so nothing is
  asked; the pair is then by eye: that close's «Картка» lacks what the
  terminal's slip of that day has, and the next close's has what its
  day's slip lacks (the transfer the same, against the account; rehearsed
  2026-12-13, [report](outage-paper-card-close-rehearsal-2026-12-13-report.md);
  a card sale's return and a payment by card the same,
  [report](outage-paper-card-back-rehearsal-2026-12-13-report.md)).
- **A sale typed from paper is dated the day it is typed,** with its mark
  «продано під час збою» in the receipt, the sales list and «Звіт». A past
  day's report does not change (rehearsed 2026-12-13: a paper of 20:00 the
  evening before, typed after midnight,
  [report](outage-earlier-day-rehearsal-2026-12-13-report.md); a return and
  a debt's payment the same way,
  [report](outage-earlier-return-card-rehearsal-2026-12-13-report.md)).

## A new version

**While the shops are closed,** in the evening or at night (owner decision,
2026-10-03): an app left open keeps the old version until it is opened
again. An urgent security fix is the exception.

```sh
cd /srv/birka/infra
docker compose --profile ops run --rm ops                 # a backup now, before anything changes
git -C /srv/birka fetch && git -C /srv/birka checkout <the new release commit>   # if this fails, stop here
export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
docker compose pull db caddy   # the release's own images, before anything changes; if this fails, stop here
docker compose build && docker compose --profile ops build ops
docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here: see below
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too
docker compose up -d
curl -fsS --retry 30 --retry-delay 2 --retry-all-errors https://<domain>/api/v1/ready   # 502 while the API starts
docker image prune -f && docker builder prune -f --filter until=720h   # what the old images left
```

**Once, from a release before the app's own role** (none is installed):
`BIRKA_APP_DB_PASSWORD` goes into `.env` before the update (step 2). Without
it compose refuses every command, naming it; the update's `scripts.app_role`
then creates the role ([ADR-0016](../decisions/ADR-0016-the-apps-database-role.md)).

**The backup tools are installed once and reused.** The `ops` image installs
the PostgreSQL 17 client and `age` before the code, so a release reuses them
rather than downloading them again. Refresh them every month or so, and after
a PostgreSQL security release, so the server runs what CI's fresh build does:

```sh
docker compose --profile ops build --no-cache ops
```

**If `alembic upgrade head` fails, do not run `up -d`.** The running version
still matches the database. New code on a schema not brought up to date
fails every request; `/api/v1/ready` would then answer `schema`, and the bot
would tell the owner within 5 minutes. Read the error, and go back (below)
if it cannot be fixed. Rehearsed on 2026-12-19 with the block pasted whole,
its migration failing: 5.0 minutes after `up -d` the owner and the
administrator were each told «⚠️ База не оновлена до цієї версії
застосунку: міграцію не виконано. Продавці продають на папері.», and
within a minute of the migration «✅ Сервер знову відповідає: продажі з
паперу можна вносити. Тривало 6 хв.»
([report](bot-during-update-rehearsal-2026-12-19-report.md)).

**From a release before 2026-12-14, the migration fails on the network.**
That day the database moved to a network of its own, `data` (#293). The
block's `ops` lines join it, but the database keeps running on the old one
until `up -d`, so `alembic upgrade head` ends with
`socket.gaierror: [Errno -3] Temporary failure in name resolution`. Nothing
has changed yet but the backup, the checkout and the build. Move the
database, then run the block again from the migration:

```sh
docker compose up -d --wait db   # the database on this release's network; the running app loses it until up -d
```

Rehearsed on 2026-12-19 from `7d6835db` (2026-10-16): pasted whole, the
block's migration failed so, and held after this line, both after `up -d`
had already moved the database and on an update with nothing moved yet
([report](bot-during-update-rehearsal-2026-12-19-report.md)).

**If `docker compose pull` fails, stop there too.** Docker Hub did not
answer, or no longer serves an image the release names. Nothing has changed
but the backup and the checkout, and the shops sell on. Try again later, or
go back to the commit that runs (`git checkout`). Without the line the images
were fetched only by `up -d`, after the migration: the old version would then
have worked on the new schema until Docker Hub answered (2026-12-22,
[report](update-across-images-rehearsal-2026-12-22-report.md)).

**If the release moves PostgreSQL's image** («A pinned version», its table),
ask the database after `up -d` whether its sorting rules are still the ones
its indexes were built by:

```sh
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -Atc "SELECT datcollversion = pg_database_collation_actual_version(oid) FROM pg_database WHERE datname = current_database()"'   # t
```

`t`: nothing to do. `f`, or a warning «collation version mismatch»: [build
the indexes again](#when-the-databases-sorting-rules-move) at once, before
the shops work: a name written meanwhile can be written twice, and then the
building refuses.

**If `git fetch` or the checkout fails, stop there too.** Nothing has
changed yet but the backup. If the rest is pasted anyway, it builds the
release already running again, and `/api/v1/ready` answers as before: the
update would look done. Rehearsed by chance on 2026-12-04, when the fetch
could not reach its origin: the block built the old code again, and stopped
only at the migration, because the database was ahead of that code
([report](amd64-build-rehearsal-2026-12-04-report.md)). Fix the cause (the
network, GitHub's access, the commit's name) and run the block again.

Read the release's reports first. A migration that changes how stock or
money is recorded says so, and says what its downgrade refuses.

**After the update that brings `0035` (cash and card), close and reopen the
app on every phone.** A page of the previous version left open has no way
buttons: its sales, payments, returns and «Клієнт забрав» are refused, with
«Перевірте дані та поточний статус замовлення.», until it is opened again.
Operations kept on a phone from before are resent: a recorded one replays,
and one never recorded is refused and says to do it again.

**Rehearsed on a laptop on 2026-10-09** ([report](update-rehearsal-report.md)):
from #74 to #76, then back by each of the three ways below. It fixed the
readiness check, which Caddy answers with 502 for the few seconds the API
takes to start, and added what `0038` means for going back. **Again on
2026-12-03**, from main at #84 (`50dbac4d`, 2026-10-10, `0038`) to `0041`,
three migrations in one update, then back by each of the three ways
([report](update-goback-rehearsal-2026-12-03-report.md)). Four fixes came
from it:
- going back by the downgrade now says where the previous release's head
  revision is written;
- the downgrade's block says to stop if it refuses;
- going back whole on the same server lists the customers erased since the
  backup before the database goes;
- the downgrade and the code alone end with the readiness check, as an
  update does.

**And on 2026-12-04, with real pages of the app** open beside the server:
from main on 2026-10-16 (`7d6835db`, `0040`) to `0041`, back by the code
alone and forward again ([report](phone-going-back-rehearsal-2026-12-04-report.md)).
What this section and "Going back" say of a page left open across `0041`
held as written; nothing needed fixing. Pages left open across the earlier
migrations were not tried.

**The block whole, its last line too, on 2026-12-04,** on a Docker engine of
its own with nothing cached, every image `linux/amd64` under emulation:
from `7d6835db` to main, then back whole and forward again
([report](amd64-build-rehearsal-2026-12-04-report.md)). Every line held.
On Docker 29's image store a rebuilt image replaces the old one, so
`docker image prune` finds nothing to delete. The previous release's layers
stay in the build cache, which `--filter until=720h` keeps for 30 days:
going back whole rebuilt the previous release from it in seconds, with
nothing pulled from Docker Hub. On an engine with the older image store the
same line deletes the images an update leaves untagged. An install from
nothing pulled 5 images from Docker Hub (three bases, PostgreSQL, Caddy),
of the 100 an hour it allowed an anonymous address that day; the update
and going back pulled none.

**The update that brings `0036` (the mark «продано під час збою»)** needs
nothing more. A page left open sends no mark and shows the old texts; its
kept sale refused on resend now settles too. Reopen the app after it, as
always.

The build installs exactly the library versions CI tested
(`backend/requirements.lock`), each file checked against its hash, on the
base images CI built from, named by digest. The new app's page is never cached, and the
previous version's files stay for 30 days after they are replaced, so a
phone that opens the app during or after the update gets a working page.

**The update that brings `0038` (customers' data)** needs nothing more.
Within the hour, `backup-watch` erases the customers of debts closed long
enough (owner, 2026-10-09). From then on, going back by the code alone is
unsafe (below).

**The update that brings `0039` (the mark on returns and payments)** needs
nothing more. A page left open sends no mark on a return or a payment and
shows the old texts. Reopen the app after it, as always.

**The update that brings `0040` (a stocktake of a whole warehouse)** needs
nothing more: it adds three tables. `backup-watch` sends the owner a
finished stocktake's sum, so it is rebuilt and restarted with the rest, as
always. A page left open shows no stocktake until it is reopened.

**The update that brings `0041` (the mark «з паперу», the first days'
paper)** needs nothing more: it adds one column to sales, returns and debt
payments, false on every row, and rewrites no table. A page left open sends
an outage's mark as it always did and shows the old texts. Reopen the app
after it, as always. (Rehearsed with the pages, 2026-12-04: a page of
`0040`'s release left open resent its kept sale, recorded once, and typed an
outage's paper sale and return; reopened, it was the new page.)

## Going back

1. **The code alone.**
   - Check out the previous commit, `export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)`,
     `docker compose pull db caddy`, build, `up -d`, and the readiness check,
     as after an update. The build
     installs that commit's `requirements.lock`, so its library versions
     come back too.
   - Safe while the new version's migrations only added things; most do.
   - A migration's own report says when an older build is unsafe beside
     its data.
   - **Not across `0035` once phones run the new version.** Prefer a fix
     forward. Going back by the code alone there:
     - a sale recorded with its way whose answer was lost, resent to the old
       server, gets a 409, and the phone holds it until the server is
       upgraded again;
     - payments, returns and «Клієнт забрав» from a page of the new version
       are refused by the old code;
     - what the old code records has no way: it reads «не вказано», it is in
       no expected sum, and the next close shows a false surplus until a
       manager fixes each from «не вказано».

     If it cannot be avoided, reopen the app on every phone after going
     back, and again after the next upgrade.
   - **Across `0036` (the mark) it is safe.** The old code leaves the mark's
     columns to their defaults. A marked sale from a page of the new version
     is refused by it, and nothing is sold. One narrow case holds a phone: a
     marked sale recorded whose answer was lost, resent to the old server,
     is refused before its lookup and stays kept until the server is
     upgraded again.
   - **Across `0039` (the mark on returns and payments) it is safe,** in
     the same way: the old code leaves the new columns to their defaults,
     and refuses a marked return or payment from a page of the new version,
     so nothing is recorded. The same narrow case holds a phone: a marked
     return or payment recorded whose answer was lost, resent to the old
     server, is refused before its lookup and stays kept until the server
     is upgraded again.
   - **Across `0040` (a stocktake) it is safe.** The old code knows nothing
     of the three tables and leaves them: a stocktake's counts are stock
     adjustments it reads as ever. A stocktake from a page of the new
     version is refused by it. A finished stocktake's message not yet sent
     waits until the server is upgraded again, and is then sent once. One
     narrow case holds a phone: a count recorded whose answer was lost,
     resent to the old server, is refused and stays kept until the server
     is upgraded again and the app reopened; a page left open does not
     send it again by itself. (Rehearsed with a page, 2026-12-19, going
     back to `50dbac4d`: the count refused and kept, then recorded once
     from the app opened again; the message sent once by main's watcher.)
   - **Across `0041` (the mark «з паперу») nothing recorded is lost,** in
     the same way: the old code leaves the new column to its default, and
     refuses a sale, return or debt payment of the first days' paper from a
     page of the new version (its mark holds a field the old one does not
     take), so nothing is recorded. But the old code reads the first days'
     paper already typed as an outage's, «продано під час збою», until the
     server is upgraded again; and its own paper mode knows only the
     outage's mark, so the first days' paper waits for the upgrade, since
     a mark is never changed. A phone that still keeps a first days' sale,
     return or payment, recorded or not, is held: a page of the new version
     left open resends it and is refused before the lookup; reopened on the
     old build, as going back asks, the page cannot read it at all («Не
     вдалося прочитати збережений продаж. Не очищайте дані застосунку;
     зверніться до менеджера.», and the like for a return or a payment)
     and holds its other operations. Either way it waits until the server
     is upgraded again and the app reopened; its data must not be cleared.
     (Rehearsed with the pages, 2026-12-04, going back to `0040`'s code: a
     first days' sale, return and payment kept, each held so; fixed
     forward and reopened, each settled once, the payment not recorded
     twice.)
   - **Not across `0038` (customers' data) once a customer is erased:** by
     the owner, or by the hourly erasure as soon as any debt is past its
     term. The old code cannot read a debt with no name: «Борги» with
     everyone, the list of debts and an erased debt answer 500 (rehearsal,
     2026-10-09). Who owes, open debts and the till still work. The old
     code also copies a write-off's reason into the audit log again. Fix
     forward.
2. **Code and schema: a migration's downgrade.**
   - Only where its report says the downgrade is lossless.
   - Several refuse while data they cannot keep exists, by design, rather
     than lose it.
   - `0035` refuses once any drawer was closed, any cash was taken out or
     put in, any way was corrected, or any sale, payment or return was
     recorded with its way: `0034` cannot say how anything was paid. In
     practice, once the shops have sold, only a fix forward or the backup
     goes back.
   - `0036` refuses once any sale carries the mark «продано під час збою»:
     `0035` cannot hold it, and the mark is never changed.
   - `0038` refuses once any customer is erased: `0037` cannot hold a debt
     without one. Before that it is lossless (rehearsal, 2026-10-09).
   - `0039` refuses once any return or debt payment carries the mark «під
     час збою»: `0038` cannot hold it, and the mark is never changed
     (rehearsed, 2026-12-04: nothing changed; `0040`'s own step, run
     first, rolled back with the rest).
   - `0040` refuses once any stocktake exists: `0039` cannot say which
     corrections were one stocktake. The corrections themselves stay.
   - `0041` refuses once any sale, return or debt payment carries the mark
     «з паперу»: `0040` cannot hold it, and the mark is never changed.
   - **The previous release's head revision** is in every night's
     manifest, the backup the update took first among them. From `infra/`
     (or in the `BIRKA_BACKUP_DIR` the `.env` names),
     `grep -H alembic_revision backups/birka-*Z.json` prints each night's;
     the newest from before the update names it, `0038_customer_erasure`
     for one. The server keeps a week of nights (backup runbook, the
     policy); the owner's computer keeps three months.
   - The downgrade is run by the new release's code, which knows it, and
     only then the old code is checked out:
     ```sh
     docker compose --profile ops run --rm ops       # a backup first
     docker compose --profile ops run --rm --no-deps ops alembic downgrade <the previous release's head revision>   # if this refuses, stop here: the new code still runs
     git -C /srv/birka checkout <the previous release commit>
     export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
     docker compose pull db caddy   # if this fails, try again: until it does, the new code runs on the old schema
     docker compose build && docker compose --profile ops build ops
     docker compose up -d
     curl -fsS --retry 30 --retry-delay 2 --retry-all-errors https://<domain>/api/v1/ready
     ```
     A downgrade that refuses changes nothing: the new code still runs.
     The whole downgrade is one transaction (`migrations/env.py`): when
     `0040` refused, after `0041`'s own step, `0041` and its column still
     stood (rehearsal, 2026-12-03).
   - **With pages left open** (rehearsed 2026-12-04, `0041` down to `0040`
     with three sellers' pages open,
     [report](going-back-pages-rehearsal-2026-12-04-report.md)): a sale kept
     on a phone, never sent or sent with its answer lost, is resent to the
     old code and recorded once; a page of the new version sells on the old
     code; a phone that opens the app gets the old page. A first days' sale
     typed on a page of the new version is refused and kept, as going back
     by the code alone says. After the next update it is recorded once, «з
     паперу», when the app is reopened or on its «Перевірити результат
     продажу»: a refused one is not resent by itself. Returns, debt
     payments and stocktake counts kept the same way are resent to the old
     code too, each recorded once or answered as recorded (rehearsed
     2026-12-05, `0041` down to `0040`,
     [report](kept-work-going-back-rehearsal-2026-12-05-report.md)).
3. **Everything: the backup taken before the update.**
   - Whatever was recorded since that backup is lost: minutes, if it was
     taken as above.
   - On a new server, follow [restoring for real](backup-restore-runbook.md#restoring-for-real).
   - **On the same server** the database must be emptied first (rehearsed
     on 2026-10-09 and 2026-12-03). The night's archive is opened on the
     owner's computer as restoring for real's steps 1–2 say, and
     `birka.dump` copied to the server as a file only you read, never into
     `backups/`, which the owner's computer collects from (security review
     2026-12-14): from the owner's computer, `ssh <you>@<server> 'umask 077
     && cat > ~/birka.dump' < birka.dump`, readable by you alone from its
     first byte, and no other copy left on the server (restoring for real's
     step 3). **Before the database goes,** where
     the commands below say, list the customers erased on request since
     the backup being restored, and the access changed since it:
     restoring for real's step 7, its first query, and step 8's query,
     each with that backup's time. Once the database is removed, the
     queries find nothing (rehearsal, 2026-12-03). Then:
     ```sh
     cd /srv/birka/infra
     docker compose --profile ops run --rm ops       # the state being left, kept too
     git -C /srv/birka checkout <the previous release commit>   # the code the backup was taken with
     export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
     docker compose pull db caddy   # if this fails, stop here: below, the database goes, and only its image makes a new one
     docker compose build && docker compose --profile ops build ops
     docker compose stop api backup-watch            # nothing writes while the database goes back
     # here, while the database can still be read: restoring for real's step 7, its first query, and step 8's
     docker compose rm -sf db && docker volume rm birka_db_data   # the database, and every row since the backup
     docker compose up -d --wait db
     docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
     docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no rights
     # here, before the API starts: step 8's people, the sign-out first (restoring for real's step 6)
     docker compose up -d
     curl -fsS --retry 30 --retry-delay 2 --retry-all-errors https://<domain>/api/v1/ready
     ```
     `birka_db_data` is the database's volume (`docker volume ls`). A
     release before the app's own role has no `scripts.app_role`, and needs
     none: its API connects as the database's owner. Skip that line there. Then
     the rest of restoring for real's step 7: the names of those listed,
     read on the restored database, and the owner erases each again (on a
     release before `0038` there is no erasing: the owner erases them after
     the next update; a debt paid off since is open again, and refused
     until its payment is recorded again, as step 7 says); and its step 8:
     each access change listed, made again on the owner's word, the people
     already before `up -d`, a store's state now on «Магазини». Cron and the
     owner's computer go on as before. Delete `birka.dump`, here
     (`rm ~/birka.dump`) and on the owner's computer. **Rehearsed as
     printed** on 2026-12-15 with the copy in `~/birka.dump`, made by the
     one command above
     ([report](restore-copy-moved-rehearsal-2026-12-15-report.md)), and on
     2026-12-06, before the copy moved out of `backups/`, from `0041` back
     to `0040`'s code
     ([report](restore-deeper-rehearsal-2026-12-06-report.md)): the block
     read from this page and run in its three parts, steps 7's and 8's
     queries at its first `# here`, step 8's people (the sign-out first,
     with the previous release's `scripts.people`) at its second. From the
     first answer the lost phone was refused, and the people were as the
     owner had left them.
   - **The database lost on the same server** (its disk failed; rehearsed
     2026-12-07, [report](restore-gaps-rehearsal-2026-12-07-report.md)).
     `docker compose ps` has no `db` line while the API stays `healthy`,
     readiness says `database`, and `docker volume ls` has no
     `birka_db_data`. Or its files are broken, the volume still there
     (rehearsed 2026-12-19,
     [report](older-night-failed-disk-rehearsal-2026-12-19-report.md)):
     `docker compose ps` lists `db` as `Restarting`, the API stays
     `healthy`, readiness says `database`, and
     `docker compose logs --since 15m db` ends with a `FATAL` line about
     its files («database files are incompatible with server» there). Go
     back whole from the owner's newest night by the block above, with two
     changes; its `rm -sf db` and `docker volume rm` take the broken files
     away. Leave out its first line: with the volume gone `ops` would
     start a new, empty database and back it up — a night of 0 rows whose
     drill fails, written to `backups/`, collected by the owner's computer
     as the newest, and skipped by restoring for real's step 1 only because
     its drill failed. Over broken files it is refused at once, «dependency
     failed to start», and writes nothing. At its first `# here` there is nothing to list: the
     owner repeats what they remember, and the people's list is read to
     them before `up -d`, as restoring for real's steps 7 and 8 say for the
     old database gone. The rest holds as printed. Of restoring for real's
     step 9, only the first night and `--status` apply: `NOT_SET_UP` until
     a night runs here, then `OK`. A person given a role after the night,
     remembered by the owner and made again at the second `# here`, signs
     in under a new row, and what their phone kept is lost, as restoring
     for real's step 8 says (rehearsed 2026-12-19,
     [report](phones-before-going-back-rehearsal-2026-12-19-report.md)).
   - **With pages left open** (rehearsed 2026-12-04, the backup the update
     took, [report](going-back-pages-rehearsal-2026-12-04-report.md)): the
     pages stay signed in. A sale kept on a phone is sent to the restored
     server and recorded: one never sent, and one whose answer was lost
     again, since the restore took it. A sale answered before going back is
     gone with the rest; a page left open still shows its receipt, and
     nothing on the phone says it is gone. Returns and debt payments kept
     on what the backup holds are sent and recorded once the same way
     (rehearsed 2026-12-05, [report](kept-work-going-back-rehearsal-2026-12-05-report.md)).
     Deliveries, stock corrections, an order's «Відправлено», returns to a
     supplier and the drawer's first count kept on what the backup holds go
     the same way, across the downgrade too; a return to a supplier only at
     its button (rehearsed 2026-12-07, [report](kept-work-rest-rehearsal-2026-12-07-report.md)).
     So did, rehearsed 2026-12-12: a payment on a supplier's invoice, at its
     button ([report](kept-payments-rehearsal-2026-12-12-report.md)); an
     expense named for a past close
     ([report](kept-change-past-close-rehearsal-2026-12-12-report.md)); a
     supplier's invoice with a part paid at once, at its button, recorded
     with that part ([report](two-leftovers-rehearsal-2026-12-12-report.md));
     an order's return with goods from two warehouses, each line back where
     it was sent from ([report](two-more-leftovers-rehearsal-2026-12-12-report.md)).
   - **Kept work on something made after the backup holds its phone**
     (rehearsed 2026-12-05, [report](kept-work-going-back-rehearsal-2026-12-05-report.md)):
     a return of a sale made since, a payment on a debt made since, a count
     in a stocktake begun since, an order's step on an order made since
     (rehearsed 2026-12-07, [report](kept-work-rest-rehearsal-2026-12-07-report.md)),
     cash taken out or put in («Розмін») after a close made since, whatever
     past close it is named for (rehearsed 2026-12-12,
     [report](kept-lost-close-expense-rehearsal-2026-12-12-report.md)), a
     payment, set-off or write-off on a supplier's invoice made since
     (rehearsed 2026-12-12:
     [expense](kept-expense-close-rehearsal-2026-12-12-report.md),
     [«Розмін»](kept-change-past-close-rehearsal-2026-12-12-report.md),
     [payment](kept-payments-rehearsal-2026-12-12-report.md),
     [set-off and write-off](kept-set-off-write-off-rehearsal-2026-12-12-report.md)). That sale,
     debt, stocktake, order, close or invoice is gone with
     the rest, so the server answers «not found» on every check, on the old
     code and after the next update. The phone keeps the operation: «… ще
     не підтверджено: сервер не зміг відповісти…», from the third check
     with «Зверніться до менеджера: нехай перевірить, чи записано.». It
     holds that store's screens on that phone, as a blocked store's does,
     and nothing in the app lets it go (a question for the owner, owner pack № 93). Its
     paper goes to a manager, like everything lost since the backup. A
     phone opened before the block, on the server being left, sends what
     it keeps and is answered there; after going back it holds nothing,
     and those operations are gone with the rest since the backup, nothing
     on the phone saying so (rehearsed 2026-12-19 for a return, a debt's
     payment and a stocktake's count,
     [report](phones-before-going-back-rehearsal-2026-12-19-report.md), and
     for an order's «Відправлено» and «Розмін»,
     [report](more-kept-before-going-back-rehearsal-2026-12-19-report.md)).
     A supplier's invoice is not sent by opening the app: its payment went
     when «Перевірити результат оплати» was pressed before the block
     (rehearsed 2026-12-19, the same report), and its set-off and
     write-off at «Перевірити результат заліку» and «Перевірити результат
     списання» (rehearsed 2026-12-19,
     [report](set-off-write-off-before-going-back-rehearsal-2026-12-19-report.md)). Two
     kinds are let go instead (rehearsed 2026-12-07): a delivery of a model
     made since is answered «not recorded», and the phone says «Приймання не
     записано…»; a return to a supplier made since, or of a model made
     since, holds on the old code like the others, and after the next update
     is let go at its button. So are, rehearsed 2026-12-12: a stock
     correction of a model made since, «Коригування не записано…»
     ([report](kept-correction-expense-rehearsal-2026-12-12-report.md)); an
     invoice on a supplier made since, with «Не вдалося виконати операцію.
     Спробуйте ще раз.» alone ([report](kept-invoices-rehearsal-2026-12-12-report.md)),
     a part paid at once or not, nothing said of the money paid
     ([report](two-more-leftovers-rehearsal-2026-12-12-report.md)); a
     set-off of a return made since, on an invoice the backup holds, with
     the same words alone, nothing said of the return or the sum
     ([report](kept-set-off-later-return-rehearsal-2026-12-12-report.md));
     a day's close counted after a close made since, «Касу вже закрито о …
     Ваш підрахунок не записано.», naming the night's close by its time
     alone, and counted again
     ([report](kept-expense-close-rehearsal-2026-12-12-report.md)). Their
     paper goes to a manager the same way.
   - **Access changed since the backup comes back with it** (rehearsed
     2026-12-04, after an update's prune,
     [report](amd64-build-rehearsal-2026-12-04-report.md)): a lost phone
     signed out since works again, a seller taken out since signs in
     again, a store blocked since trades again, until each is made again
     (restoring for real's step 8).

## A pinned version, changed on purpose

Everything the server is built from is named exactly, as CI ran it (owner,
2026-10-10, [ADR-0019](../decisions/ADR-0019-what-the-server-is-built-from.md)):

| What | Where | Pinned as |
|---|---|---|
| PostgreSQL 17.12, Caddy 2.11.9 | `infra/docker-compose.yml`; also the dev compose, CI's services and the edge job's Caddyfile check | `name:tag@sha256:…`, the multi-arch index (amd64 and arm64) |
| Python 3.12.16, Node 24.24.0, Alpine 3.22 | `backend/Dockerfile`, `frontend/Dockerfile` | the same |
| the API's libraries | `backend/requirements.lock` (and `-dev` for CI) | a version, and the hash of each of its files |
| the bundle's packages | `frontend/package-lock.json` | a version and its `integrity` hash, as before |
| CI's actions, Ubuntu, Python and Node | `.github/workflows/ci.yml` | a commit, its release beside it; `ubuntu-24.04`; `3.12.16`; `24.24.0` |

The server needs nothing new for this. `docker compose up -d` pulls a
missing image by its digest, and `docker compose build` builds from the
pinned bases, installing each library only if its file matches a hash the
lock holds. Going back to an earlier commit brings its pins back, and its
images with them, as long as Docker Hub still serves those digests: it keeps
official images' old digests, but promises nothing.

**Built from nothing on 2026-12-04** ([report](build-from-nothing-rehearsal-2026-12-04-report.md)):
steps 2-4 as written, step 1 by a clone of the checkout, on a Docker engine
that had never pulled or built anything. Every pinned base came by its
digest and every library by its lock's hash; about a minute on a laptop's
connection, on arm64. The release of 2026-10-16 then built on the same
engine with its own locks and the images pinned on 2026-10-10. That day
Docker Hub served every pinned digest, each index with amd64 and arm64.

**Moved on 2026-12-22** ([what moved, what was held and
why](known-risks.md#the-locks-and-the-images-refreshed--2026-12-22)): every
image, both Python locks, the npm lock, and CI's Python and Node.

**Not pinned:** the backup image's PostgreSQL client and `age` come from apt
when it is built. The PostgreSQL project's repository keeps only its newest
release, so a pinned one would stop building at the next. Refresh them as
"A new version" says.

**Moving a pin** is a change like any other, on a branch, never on the
server:
- an image: read the tag's digest now (`docker buildx imagetools inspect
  caddy:2-alpine`, its first `Digest:` is the index), put it in every place
  the table names, and let the whole CI run.
  `tests/unit/test_pinned_inputs.py` fails while two places differ;
- **PostgreSQL's**: read its release notes' part «Migration to Version …»
  too. It says when an index must be built again after the update. Birka has
  btree indexes and one GIN, `ix_product_variant_attributes_gin`; no GiST,
  no SP-GiST, no `bpchar` column without a length. 17.12's notes ask it of
  a GIN index only if damage is suspected, and of no other kind Birka has.
  No server runs an older 17, so none has it to do;
- a library: the header of `backend/requirements.lock`;
- an action: by its exact release, `gh api
  repos/actions/checkout/git/ref/tags/v7.0.1` names the commit (an
  annotated tag takes one more `gh api …/git/tags/<sha>`); the release goes
  in the comment beside it. The moving `v7` names no release;
- Ubuntu, Python or Node in CI: together with the images they stand for.

**When:** after a security release of PostgreSQL, Caddy, Python, Node or
Alpine, and otherwise every month or so, with the backup tools' refresh.
Caddy's tag already named a newer build than the one pinned on 2026-10-10.

### When the database's sorting rules move

Ukrainian names are sorted, and 29 indexes built, by the rules of the ICU
library inside PostgreSQL's image. Another build of the image may bring other
rules. An index built by the old ones can then miss rows or let a double in,
and nobody is told: the app stays ready, only PostgreSQL warns in its log
(«database … has a collation version mismatch»). CI says so first, when the
image moves (`tests/integration/test_sorting_rules.py`). On the server, with
the shops closed:

```sh
cd /srv/birka/infra
docker compose stop api backup-watch
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB" -v ON_ERROR_STOP=1 -c "REINDEX DATABASE" -c "ALTER DATABASE \"$POSTGRES_DB\" REFRESH COLLATION VERSION"'
docker compose up -d
```

If `REINDEX` refuses («could not create unique index»), stop: one name was
written twice while its index was wrong. New rules never make two different
names one. PostgreSQL's last line says which («Key (…)=(…, лоран ₨) is
duplicated»). The version stays as it was, and the app is stopped:

1. Go [back by the code alone](#going-back) and let the shops work. The old
   image has the rules the indexes were built by.
2. The two are the developer's to tell apart: read the table past its index
   (`SET enable_indexscan = off; SET enable_indexonlyscan = off; SET
   enable_bitmapscan = off;`) and keep the row other rows point at.
3. Run the block above on the previous release too. The question answers `t`
   there, yet what was written by the new rules stands where they put it.
4. Update again, and run the block again.

**What a real move does** was tried on 2026-12-23, from PostgreSQL 17.0 with
ICU 74.1 to 17.12 with 78.3
([report](harder-updates-rehearsal-2026-12-23-report.md)). No letter, digit
or everyday sign moved, and 200 000 made-up names kept their order. Rare
signs did (`₨`, the old Roman `ↂ`), and one name with such a sign was enough
for the index to miss ordinary ones beside it: «Лоран 1» and «Лоран 9» were
in the table and not found. From 17.11 to 17.12 the rules did not move.

## The hot path on this server (optional)

The release reading (checklist row 22) is taken on a laptop and in CI, and
there every case must pass (owner, 2026-10-03). It cannot be run inside the
server's own images: the harness (`scripts.measure_hot_path`) needs
`httpx`, which only the tests install, and the images hold the app's locked
packages alone (tried in Docker on 2026-10-09,
[report](container-limits-report.md)). Since 2026-12-03 it is also taken
against those images on a laptop, the harness outside them
([figures](hot-path-budget-report.md#update--2026-12-03-the-servers-own-stack-on-two-cpus)).
The harness seeds its world straight into PostgreSQL as the database's
owner, which this server never publishes, and it refuses any database not
named `birka_perf`, so it never writes into the shops'. Measuring on the
server would need the harness's own image, or the harness on another
client with its own way into a `birka_perf` database; until that is
wanted, it is the laptop's and CI's.

## Security

- **SSH:** keys only. Run `ufw` or the provider's firewall with 22, 80 and
  443 open (`ufw allow 443`, which covers TCP and UDP).
- **The database** listens only on the compose network `data`, which
  Caddy is not on: Caddy, the API and the watcher share `edge`, and only
  the API, `ops` and the watcher reach the database.
- **`BIRKA_APP_ENV`** is `production` (or `staging`): the API refuses to
  start on the server as `local` or `ci`, and refuses a session secret
  written in the repository (CI's, `infra/dev.ps1`'s). Step 2 makes one.
- **No container may change its image, gain a privilege, or grow past its
  memory** ([ADR-0017](../decisions/ADR-0017-what-a-container-may-do.md)):
  read-only images, every kernel privilege dropped but the one each uses,
  and a memory limit each, swap included. A service that writes somewhere
  new fails in CI first (the `edge` job runs the stack, the restore drill
  the night's backup and the watcher, both held so); one that needs more
  memory under the heaviest work does not, since CI does not do that work.
  On the server, the signs:
  - `docker compose logs <service>` says `Read-only file system` (a write
    outside its volumes), or `No space left on device` (its `/tmp` full);
  - killed for its memory: `docker inspect -f '{{.State.OOMKilled}}'
    <container>` says `true`; in the database a single backend is killed
    instead, and `docker compose logs db` says `terminated by signal 9:
    Killed`; the night's backup says so in `/var/log/birka-backup.log`;
    the kernel's own word: `journalctl -k | grep -i oom`.
- **The API and `backup-watch` connect as `birka_app`**, which reads and
  writes rows and nothing more: it may not truncate, create, or alter, drop
  or disable a table or a trigger, so the ledger's triggers hold even
  against the API ([ADR-0016](../decisions/ADR-0016-the-apps-database-role.md)).
  The owner, a superuser of the database's container, is used only by `ops`
  and the `db` container: migrations, backups, restores.
- **`.env`** is `chmod 600`. The bot token and session secret are in it,
  and nowhere in the repository.
- **Only Telegram may show the app in a frame** (`frame-ancestors`). The
  API is reachable by anyone on the domain; what keeps it to the shop's
  people is Telegram's signed sign-in data and their roles.
- **The page loads its own files alone** (the content security policy in
  the Caddyfile, since 2026-12-15): no script but the bundle's, no request
  but to this site. A page drawn without its style, or «Застосунок не
  завантажився» on every open after an update, is the policy refusing
  something: Telegram's debug mode for Mini Apps shows the refusal in the
  page's console.
- **The address a visitor is counted by** is the one Caddy was reached
  from, which Caddy forwards: the API believes it from Caddy's network
  alone (`edge`, `BIRKA_EDGE_SUBNET`). A CDN put in front of Caddy later
  must be named to Caddy as a trusted proxy, or every visitor counts as
  the CDN's address.
- **What anyone may send:** a request body of at most 64 000 bytes (Caddy),
  and 1 MB to the two paths a part of a stock file goes to; and 30
  sign-ins a minute from one address (the API). Once signed in, 300 requests
  a minute per person on all their phones together, and 20 of the few that
  parse a file or a catalogue line, or approve a list
  ([ADR-0020](../decisions/ADR-0020-requests-per-person.md)). None is near
  what a shop sends. A person refused is written to the API's log
  (`docker compose logs api | grep person.rate_limited`, which names the
  person's id): the first refusal at once, the rest of that minute as one
  line with their count; the owner is not told. `scripts.people sign-out`
  also gives the person a fresh limit, if a stolen token is using theirs.
  The numbers are the code's own: raising them is a change, not a setting
  on the server.
- **A secret leaked:**
  - the session secret: put a new `BIRKA_SESSION_SECRET` in `.env` and
    `docker compose up -d api`. Everyone is signed out and opens the app
    again; what a phone kept goes once it does (rehearsed 2026-12-13 on a
    restore with a new `.env`,
    [report](restore-new-env-rehearsal-2026-12-13-report.md));
  - the bot token: revoke it in @BotFather, put the new one in `.env`, and
    `docker compose up -d api backup-watch` (both hold it). Nobody is
    signed out: the phones go on, and only a sign-in needs the new token
    (rehearsed 2026-12-13,
    [report](bot-token-reissued-rehearsal-2026-12-13-report.md)).
- **People are added on the server** (`scripts.people`). Whoever can run it
  can name any owner, so access to the server is access to the shop.

## Not covered

- **Nobody is named to hear of trouble yet**, and no outside check-in
  service exists: until both are set up ([step 8a](#8a-being-told-when-something-fails)),
  a server that dies whole is noticed only by the sellers.
- **Nothing here has run on a production server.** Public HTTPS issuance
  has never been tried. The 2026-09-16 run used Caddy's own local
  certificate.
- **The backup image's PostgreSQL client and `age` float** within
  PostgreSQL 17 and Debian: apt gives the newest at each build of `ops`.
  Every other image and library is pinned
  ([above](#a-pinned-version-changed-on-purpose)).
- **The server size is an estimate.** The hot-path budgets are measured on
  a laptop, on a CI runner, and since 2026-12-03 on this stack pinned to two
  of a laptop's CPUs, not on the server or on a phone in a shop.
