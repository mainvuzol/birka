# The first install and a restore for real, rehearsed again — 2026-12-03

Baseline: `740a96c8` (the server-sized reading, merged as PR #262).
Status: both rehearsed end to end on a laptop, in Docker, with the
runbooks as they stand at `0041`. Every command held, as written or with a
stand-in named below. Found and fixed: restoring's step 3 did not say how
the new server gets its code and build without the install's migration,
and three screen words in the administrator's pages had fallen behind the
app ([evidence](../../output/verification/2026-12-03-install-restore-rehearsal/rehearsal.md),
the two earlier runs and the script beside it).
Branch: `docs/install-restore-rehearsal-1203`.

## Why this was next

The user chose it on 2026-12-03, after PR #262. Release checklist rows 18
and 20 rested on rehearsals of 2026-10-09, at migration `0038`. Since then
came three migrations:
- `0039`, the outage mark on returns and debt payments;
- `0040`, a whole warehouse's stocktake;
- `0041`, the first days' paper, entered «з паперу» after the approval.

The opening list filled by parts (further files, lines typed by hand, a
file removed) came the same day as those rehearsals (PR #74), and they
used one file only. The last of them already held every container and
used the app's own database role ([report](container-limits-report.md));
this one does too, and checks it.

## How

One script (`rehearse_install_restore.py`, beside the evidence) ran both
runbooks' commands, each block in `/bin/sh -e` from the server's
`infra/`: a block stops at its first failing command, and its output is
logged in order. The shell has not read `.env`; `docker compose` reads it
itself, as on a server.

**Stand-ins, where a laptop is not a server:**
- **The code:** a clone of this checkout at `740a96c8` stands for the
  clone from GitHub into `/srv/birka`; no `sudo mkdir` or `chown`.
- **The settings:** `.env` copied from `.env.example` and `chmod 600`, its
  secrets made with `openssl rand` as step 2 says, and kept out of the
  log. `BIRKA_DOMAIN=localhost`: Caddy's own certificate, so `curl -k`, on
  the rehearsal's port 58443.
- **Compose:** an override file named in `COMPOSE_FILE` on every command.
  It puts the containers on an internal network with no way out, and lets
  Caddy alone publish, on this Mac's loopback (58080/58443). Nothing could
  reach Telegram, and its token was the tests' fake one. One server at a
  time, in the Compose project `birka-edge-check`.
- **The build:** step 3's own commands, from Docker's cache.
- **Backups:** `mkdir -p backups` without `sudo chown 10001` (Docker
  Desktop's sharing needs none).
- **The owner's computer:** a directory beside the server. The key made
  with `age-keygen`, and `age` run from the ops image (no installs on this
  Mac). `infra/pull-backups.sh` read the server's directory as a local
  path; `shasum -a 256` checked the night.
- **The app was used through its API, through Caddy,** as its screens call
  it, with a signed sign-in. No screen was opened: a screen's name below
  says which of its actions the call is.
- **Smaller changes of form:**
  - `docker compose ps -a --format`, so the script can read it;
  - restoring step 7's queries through `psql -At` from a script, not
    typed into `psql`;
  - Марія erased again by her debt's id, as «Стерти дані покупця» sends
    it, not found in «Покупці» by her name.

**The Ukrainian page** gives the same commands: `check_guides.py`
(2026-10-11) finds each of its 57 command lines in the English runbooks.
It checks in that direction only.

**Three runs:**
1. The first had one failed check, the script's mistake (below).
2. The second held every check, but logged only each block's last exit and
   lost the health and readiness answers. The script was tightened (`-e`,
   output in order) and given more checks.
3. The third, the evidence, held every one.

The first two runs' logs had the Mac's user name in two `ls -l` lines,
replaced by `<user>` afterwards; the third's script does that itself.
Removed afterwards: the containers and volumes, the run's files and
secrets. Docker stopped, as it was found.

## What held

**The first install** (server runbook):

| Step | What was done | What held |
|---|---|---|
| 1–2 | The clone; `infra/Caddyfile`; `.env` from the example | readable by everyone (`-rw-r--r--`); `.env` 600 |
| 3 | The build, the database, `alembic upgrade head`, `alembic check`, `scripts.app_role` | every migration to `0041_first_days_mark`; «No new upgrade operations detected.»; «birka_app: created» |
| 4 | `up -d`; health and readiness through Caddy; `docker compose ps` | the first `curl` met Caddy before its certificate and retried, as the step says; `{"status":"ok","environment":"production"}`, `{"status":"ready"}`; four running and `web` exited 0; the API (healthy) |
| 4 | Each container as Docker runs it; who the API and the watcher are to the database | every container not privileged, read-only, every privilege dropped but its own, a memory limit; a write into the API's image refused; both connect as `birka_app`, no superuser |
| 6 | `seed_organization` with both stores' names; `stores rename` | the owner sees both by name, then the new name |
| 7 | A seller signs in before being added; `people grant`, `list`; `people sign-out` | refused with 401 `NO_ACCESS`, the code on which the app shows «Доступу ще немає»; then in `MAIN` alone; the lost phone's sign-in 401, a new one taken |
| 8 | The first night by hand, `last-run.json`, the watcher, `--status`; the owner's computer collects | `"ok": true`, its drill held; `OK`; the owner's backups section `OK` with a good night; the night collected whole |
| 8a.1 | An administrator's id and a part that is not a number | the watcher starts with one administrator |
| 8a.3 | `stop api` for 6 minutes 40 seconds, then `start api` | an incident open, «Сервер застосунку не відповідає.»; closed within 20 seconds of the API being ready, and among the owner's recent ones |
| 9 | The validator on three files; two models with their sizes; a list from the first file («Новий список»); two more files («Додати файл»); a page typed by hand («Додати рядки вручну»); the first file again; the wrong notebook removed («Прибрати файл»); a delivery and a sale while the list waits | `OK` ×3; the same file refused (`PART_DUPLICATE`); the removed file's line gone from the list; the delivery and the sale refused (`OPENING_LIST_PENDING`) |
| 9 | Every line answered: a count with «шт», sizes «S-1 M-2 L-1», a total skipped, a file's «L-2», the typed line; the approval; a first days' paper sale by the seller, yesterday 15:30; a delivery; a second list | approved: on hand 10; the paper sale taken with `first_days`, its 15:30 kept as Kyiv's; the delivery taken; the second list a record that holds nothing back, its approval refused (`OPENING_BALANCE_CONFLICT`), then rejected |
| 10 | On hand; a sign-in's address in `docker compose logs api` | 12: the list's 10, less the paper sale, plus deliveries of 2 and 1; the API logs the address Caddy forwards, not Caddy's own |

**Used, backed up, lost:** four sales, three in parts; Ганна and Марія paid
off and Ірина owes 1 000, read back. Ганна's debt closed two years before
(SQL, for the rehearsal only). The night, by cron's command; then a sale,
and Марія erased on her request. The owner's computer collected both
nights. Restoring's step 7 query, on the old database, listed Марія's debt
alone. The old server was destroyed with its volumes.

**Restoring for real** (backup runbook), on a new server:

| Step | What was done | What held |
|---|---|---|
| 1–2 | The newest night whose drill held; opened with the owner's key | its SHA-256 equals `archive_sha256` |
| 3 | A fresh clone, the old `.env`, the dump in `infra/backups/`; step 3's build alone; the database alone | as step 3 now says (below) |
| 4–5 | `pg_restore` through the database's own container; `alembic upgrade head`; `scripts.app_role` | no output from the restore; nothing to migrate (the code is the night's); «birka_app: created», 75 tables read and write |
| 6 | Started; the owner signs in; a stock view; the plaintext dump deleted | `{"status":"ready"}`; the night's stock and sales, without the sale made after it; Ірина still owes 1 000; the API as `birka_app`; every container held |
| 7 | Customers erased since that night | Ганна, past her term, erased by the watcher at its first look after the start; Марія's name back, read with the runbook's query; erased again |
| 8 | The new server's first night, `--status`; the owner's computer pointed at it | `OK`; its night beside the old server's two; a sale on the new server |

## Findings

**Restoring's step 3 did not say how the new server gets its code and
build.** It said to copy the dump and `.env`, then bring up the database;
the code and the images had to come from somewhere, and the obvious place,
the server runbook's first install, migrates the database in its step 3
and starts the app in its step 4. Followed that far, it leaves the restore
no empty database: `pg_restore --single-transaction --exit-on-error` meets
the tables it is about to create. The script did what it had to, a clone
and step 3's build alone. **Fixed:** step 3 now says to prepare the new
server from the first install only so far (what it needs, the code, the
`.env` from the password manager, the build), not its migration,
`scripts.app_role` or start, and gives the build's commands.

**Three screen words in the administrator's pages had fallen behind the
app.** Every «…» the server runbook, the backup runbook and the Ukrainian
page quote was looked up in the app's source:
- the list's «Не товар»: both install pages said «Це не товар»;
- the debts' section, «Покупці»: the backup runbook's step 7 and the
  Ukrainian page said «Борги», its name until 2026-11-01;
- the Ukrainian step 8's «Ще ⚠»: a dot since the redesign, as the English
  already said.

**Fixed** in all three pages. Nothing else was missing; the look-up cannot
check the bot's messages, which are built from parts, nor the runbooks'
own words (`cron job`, a section's name).

**One check of the script's was wrong,** the first run's only failure. It
expected a seller not yet added to sign in, to no store. The server
refuses with 401 and `NO_ACCESS`, as it has since 2026-10-01 (PR #49), and
the app shows «Доступу ще немає» on that code; the October run logged the
same 401. The check was corrected.

**Beside it:** the same `check_guides.py` finds 21 of the managers' stock
guide's 94 quotes of the screens, 20 different words, on no screen any
more, among them «Записати коригування» and «Продовжити інвентаризацію».
The screens were redesigned after 2026-10-11, and the guide was not. Not
this rehearsal's to fix: brought up to the screens the same day, on its
own branch ([report](managers-guide-screens-2026-12-03-report.md)).

## Not rehearsed

- **The app's screens:** no screen was opened, on a phone or in a browser;
  its words above are read from the code.
- **Telegram itself:** the bot's button (step 5); «Start» pressed in the
  bot; the messages arriving; the outside check-in service (8a.2) and its
  half of 8a.3.
- **The server's own:**
  - a real domain and its certificate;
  - its disk, cron and log rotation;
  - `sudo`, among it `chown 10001`;
  - the read-only user and the SSH leg to the owner's computer
    (`rrsync`).
- **Step 10 on a server:** that the address logged is the phone's. On
  Docker Desktop it is the VM's gateway, `172.…`.
- **Building from nothing:** Docker's cache held every layer. A server
  fetches them once, by the images' digests and the libraries' hashes.
  Rehearsed on 2026-12-04
  ([report](build-from-nothing-rehearsal-2026-12-04-report.md)).
- **Beyond the main store:**
  - `SECOND`, a manager's role;
  - a child store's own warehouse (`--with-child-warehouse`) and its list
    (step 9, Q5).

  Rehearsed later on 2026-12-03
  ([report](second-store-rehearsal-2026-12-03-report.md)).
- **The paper sale's day and money:** that it is dated the day it is
  entered, and its money is in the drawer, was not read back. Read on
  2026-12-13, with a real outage and the pair it leaves across a close
  ([report](outage-paper-close-rehearsal-2026-12-13-report.md)); there the
  paper's time and the typing fell on the same business day.
- **`psql` typed into:** restoring's step 7 says `psql` may complain it
  cannot save its history; the queries were sent from a script.
- **A real count:** a parser's real files on a phone (release checklist,
  row 26), a list of thousands of lines.
- **An older or a larger copy:** the newest night of a small shop; restoring
  onto newer code, where step 5 migrates. Onto newer code rehearsed on
  2026-12-19, a night of `0040` onto `0041`'s code
  ([report](older-night-failed-disk-rehearsal-2026-12-19-report.md)).
- **An update and going back:** rehearsed on 2026-10-09. What `0041` means
  for them is written from the code, not rehearsed (release checklist,
  row 14).
  `0039`-`0041` rehearsed later on 2026-12-03
  ([report](update-goback-rehearsal-2026-12-03-report.md)).

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
