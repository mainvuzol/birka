# Backup and restore — runbook

Status: tooling built and verified on 2026-09-30 (M1-028), see the
[report](m1-028-backup-restore-report.md). The owner decided the schedule,
retention, off-server copies and alerting the same day (business-rules.md,
"backups").

**Not done yet:** the steps below have not been carried out on a production
server.
The server itself is set up by the [server runbook](server-runbook.md), which
sends you here at its step 8.
Its "setting it up" is in Ukrainian too, in
[server-setup-uk.md](server-setup-uk.md), step 8, and "restoring for real" in
[server-update-uk.md](server-update-uk.md): a change to either is made in
both.

The owner hears of every failed or missing night in the app and in Telegram
since the same day; see [how the owner hears of it](#how-the-owner-hears-of-it)
and the [alerts report](m1-028-backup-alerts-report.md).

## The policy

| | |
|---|---|
| How often | every day, at night |
| Kept on the server | every daily backup for 7 days; the first backup of each month for 3 months (about ten files). A month's is its first night encrypted and proven by its drill; a month with none keeps its first proven night, or else its first, unencrypted or not: a copy beats none (decided 2026-12-19, PR #316) |
| Leaves the server | encrypted to the owner's age public key; the owner's own computer or NAS collects it, and deletes its nights older than 3 months (owner, 2026-10-09) |
| Private key | only the owner: password manager plus paper or a USB stick; never on the server or the NAS |
| At most lost in a restore | one day |
| Restore time | no fixed target; the same day. The restore itself takes seconds: 23 s for five years of two stores selling 150 times a day each, a rehearsal's size ([report](older-night-big-dump-rehearsal-2026-12-19-report.md), 2026-12-19) |

## What a night does

`docker compose --profile ops run --rm ops` runs `scripts.nightly_backup`:

1. **Back up.** `pg_dump` archive plus a manifest: SHA-256, migration,
   locale, triggers, and every table's row count, read in the snapshot
   `pg_dump` copies.
2. **Drill.** Restore the fresh archive into a scratch database with the
   source's locale, then check it:
   - every table's row count;
   - the triggers, which must all be enabled;
   - the locale, including `lower('ОЛЯ') = 'оля'`;
   - that the stock ledger reconciles in every organization.

   Then drop the scratch database. The result is written to
   `birka-<time>.drill.json`.
3. **Encrypt** the archive to the owner's key as `birka-<time>.dump.age`, and
   delete the plaintext. The server can make a copy it can never read back.
4. **Read every earlier night again.** Each night still in `backups/` has
   its archive's SHA-256 compared with its manifest's: the encrypted one,
   or the plaintext a night that was not encrypted kept. One that no
   longer matches, or is gone, fails the night (`kept_damaged`, naming that
   night), and the owner is told that night (since 2026-12-20; before,
   nothing on the server noticed,
   [report](server-copy-damaged-rehearsal-2026-12-19-report.md); on a
   stand 2026-12-21, a copy damaged and one gone,
   [report](recheck-on-stand-rehearsal-2026-12-21-report.md)).
5. **Keep what the policy keeps**, and delete the rest. Only files this
   script named; never the newest; **never on a night that failed**.
6. **Write `last-run.json`, and the night's row in `backup_run`** — the one
   thing the job writes to the database, and what the owner's section and
   the Telegram message read. A night that cannot write its row has not
   held. Exit 0 only if every step held.

A night fails without the owner's public key. A night whose drill fails still
keeps its backup: a drill that fails on the data has found a problem in the
data, and the copy is still the best one there is.

**Not in any backup:**
- `.env` (`POSTGRES_PASSWORD`, the bot token, the session secret). Keep it in
  the password manager too. A lost session secret only signs everybody out; a
  lost bot token is reissued by @BotFather, and signs nobody out
  ([report](bot-token-reissued-rehearsal-2026-12-13-report.md)). Restoring
  with every secret made anew, a phone's kept work went once it was opened
  again from the bot (rehearsed 2026-12-13,
  [report](restore-new-env-rehearsal-2026-12-13-report.md)).
- Caddy's certificates, which it reissues.

## How the owner hears of it

The `backup-watch` service runs beside the app, restarted by Docker. Every 10
minutes it reads the nights in `backup_run` and decides:

| State | When | Telegram |
|---|---|---|
| OK | the newest night held, and ended less than 26 hours ago | nothing; after a warning, one «✅ знову працює» |
| FAILED | the newest night did not hold | once for that night, with what failed |
| OVERDUE | no night at all for 26 hours: cron, the ops image, or the database is broken | once, then once a day while it lasts |
| NOT_SET_UP | no night was ever recorded | once a day until the first one |

- **Who is told:** everyone holding `backup:view` organization-wide — the
  owner's role by default. A grant for one store is not enough: a backup is
  of the whole server.
- **Where:** the person's private chat with the shop's bot, **silently** —
  no sound, whatever the hour (owner decision, 2026-10-01): the owner reads
  the section. Telegram lets a bot write only to someone who has pressed
  «Start» in its chat. If Telegram
  refuses, the section says so and how to fix it.
- **The section** «Резервні копії» shows the state, what failed in words,
  the last good copy, the last 14 nights, and whether the last message
  reached the person reading.
- **Each message is recorded before it is sent**, once per person, so it
  goes out once however often the watcher looks. One that fails to send is
  tried five times, then given up and shown as failed in the section.

From the server, the state now:

```sh
docker compose run --rm backup-watch python -m scripts.backup_watch --status   # exit 0 only if OK
```

## Setting it up

### 1. The owner's key, on the owner's computer

```sh
brew install age            # macOS; on Linux: apt install age
age-keygen -o birka-backup-key.txt
```

- Keep the key file in the password manager, and print it or copy it to a
  USB stick kept somewhere else. Without it no backup can ever be read.
- Delete it from the disk afterwards.
- The public key (`age1…`, printed by `age-keygen`) is not secret.
- **A new key, when the old one is lost:** make it the same way, put its
  public key in step 2's line, and take the first night by hand at once
  (step 2's `run --rm ops`), then open it once here (step 4). The nights
  before it stay encrypted to the old key. Their drill still says
  `"ok": true`, but `age` refuses them with the new key:
  `age: error: no identity matched any of the recipients`. Until a night
  under the new key exists, there is no copy the owner can open.
  The old nights leave by age, as every night does (rehearsed 2026-12-19,
  [report](copy-damaged-otherwise-rehearsal-2026-12-19-report.md)).

### 2. The server

In `infra/.env`:

```
BIRKA_BACKUP_AGE_RECIPIENTS=age1…the owner's public key…
```

More than one public key may be given, by a comma or a space between them.
Every night is then encrypted to each, and each private key opens it alone
(rehearsed 2026-12-20,
[report](two-keys-failed-month-rehearsal-2026-12-20-report.md)). Whose keys
these are is the owner's choice.

Then:

```sh
cd /srv/birka/infra
mkdir -p backups && sudo chown 10001 backups       # the image's user
docker compose --profile ops build ops             # again after every deploy
docker compose --profile ops run --rm ops          # the first night, by hand
cat backups/last-run.json                          # "ok": true
docker compose up -d backup-watch                  # with the app; `up -d` starts it too
docker compose run --rm backup-watch python -m scripts.backup_watch --status
```

If that night prints `Not an age public key: …` (its `last-run.json`
names `key_invalid`), or `last-run.json` says `malformed recipient …
invalid checksum`, the key in `.env` was typed or copied wrong: copy it
again from `age-keygen`'s line and take the night again. A key gone wrong
later fails the next night, and the owner is told that night. A
character short, or anything that is no age public key: «Ключ власника на
сервері записано з помилкою, тож копію не зашифровано.» A character
changed: «Копію не вдалося зашифрувати, і вона лишилася на сервері
незашифрованою.» Either way the night is made and proven, and its
plaintext archive stays in `backups/`, readable by its owner only, until
it leaves with its night after 7 days
([report](key-mistakes-rehearsal-2026-12-19-report.md)). Before
2026-12-20 a key a character short stopped the night before it recorded
anything, and the owner heard only 26 hours later, as a stopped schedule.

The owner then opens the shop's bot in Telegram and presses «Start» once, so
the bot may write to them. The «Резервні копії» section shows whether the
last message got through.

Schedule it, in root's crontab:

```
15 3 * * * cd /srv/birka/infra && docker compose --profile ops run --rm ops >> /var/log/birka-backup.log 2>&1
```

That log grows by a few kilobytes a night, forever, unless it is rotated.
Rotate it monthly, keeping a year, in `/etc/logrotate.d/birka-backup`:

```
/var/log/birka-backup.log {
    monthly
    rotate 12
    compress
    missingok
    notifempty
}
```

A night that finds the previous one still running does not start a second
copy beside it: it records a failed night, `still_running`, and the owner
hears of it as of any failed night. Every step has a time limit, so a
night that hangs ends as a failed night too.

### 3. Read-only access for the owner's computer

On the server, a user that can do nothing but read the backup directory.
`rrsync` ships with rsync 3.2.4 and later:

```sh
sudo adduser --disabled-password --gecos "" birka-backup
sudo -u birka-backup mkdir -p ~birka-backup/.ssh
# One line in ~birka-backup/.ssh/authorized_keys, with the owner machine's public key:
command="rrsync -ro /srv/birka/infra/backups",restrict ssh-ed25519 AAAA… owner-nas
```

The files are world-readable (0644) inside a 0755 directory, so
`birka-backup` can read them without owning them.

### 4. The owner's computer or NAS collects them

```sh
ssh-keygen -t ed25519 -f ~/.ssh/birka_backup -N ""      # its public half goes in step 3
BIRKA_BACKUP_SOURCE=birka-backup@shop.example.com: \
BIRKA_BACKUP_DEST="$HOME/birka-backups" \
sh infra/pull-backups.sh
```

It collects only encrypted archives with their manifests and drill reports,
never a plaintext archive, and never overwrites a copy. It checks every
archive against the checksum the server recorded, and fails if one arrived
damaged.

After its first run, open the newest night here once with the key, then
delete `birka.dump`: it is the whole database in plaintext.

```sh
age --decrypt -i birka-backup-key.txt -o birka.dump birka-<time>.dump.age
rm birka.dump
```

Only that tells that the key on the server is the owner's. With someone
else's public key in `.env`, every night, its drill, the collector and the
watcher say ok; only `age` here says `no identity matched any of the
recipients` ([report](key-mistakes-rehearsal-2026-12-19-report.md)).

Then it deletes the nights older than 3 months, as the server counts them
(owner, 2026-10-09; [ADR-0015](../decisions/ADR-0015-customer-data-retention.md)):
a customer's name erased in the app leaves every copy within 3 months. It
keeps the newest night whose archive is whole, whatever its age, and
touches only files named by a night's stamp. Three months of nights take
room: a night of five years of two stores selling 150 times a day each
(a rehearsal's size, not a shop's) was 169 MiB, so about 15 GB here
(multiplied, not measured;
[report](older-night-big-dump-rehearsal-2026-12-19-report.md)). It deletes
by date on every run, also one that failed, and a failed run says why:
- `NOT COLLECTED: rsync exited …`: the server could not be reached. The
  copies here are checked and old nights deleted as usual; the next run
  collects what was missed.
- `DAMAGED OR MISSING: …dump.age`: that night's archive here does not match
  its manifest, or is not here. One damaged is never collected again on its
  own, and every run says so and fails. Delete that night's files here
  (`birka-<time>.*`) and run again: it is collected again while the server
  still has it. One deleted here is collected again on its own, without a
  word, while the server still has it; once the server has none, it is
  said and fails the same way. Deleting its files here then ends it: that
  night is gone from here as well (rehearsed 2026-12-19, [report](copy-damaged-otherwise-rehearsal-2026-12-19-report.md)).
  If it comes back damaged, the server's own copy was damaged after its
  night. Every run fails until that copy is gone from the server. Since
  2026-12-20 the server's next night finds it too: that night fails
  (`kept_damaged`, the night named in `last-run.json`), and the owner is
  told «Копія за <дата> на сервері пошкоджена: з неї вже не відновитися.
  Видаліть її з сервера за інструкцією з резервних копій.» (words to be
  confirmed, owner pack № 112). As on any failed night, nothing is deleted
  on the server, and every night after fails the same way, until the
  administrator deletes that night's files there (`rm
  /srv/birka/infra/backups/birka-<time>.*`); then delete them here and run
  again. The next night holds and deletes what the policy no longer keeps
  (rehearsed on a stand 2026-12-21,
  [report](recheck-on-stand-rehearsal-2026-12-21-report.md)).
  Before 2026-12-20 nothing on the server noticed: that night and its drill
  still said ok, and the server deleted the copy with its night, after 7
  days, or after 3 months if it was the month's first. Meanwhile restoring
  for real takes the night before (step 2) (rehearsed 2026-12-19,
  [report](server-copy-damaged-rehearsal-2026-12-19-report.md)).
  A night damaged on the server after the owner's computer collected it is
  told the same way, though the copy here is whole: the collector never
  fetches a night it has.

A copy moved elsewhere by hand is the owner's to delete.

Run it daily, some hours after the server's night:
- on macOS, a launchd job or the Shortcuts app;
- on a NAS, its task scheduler;
- on Linux, cron.

## Restoring for real

Rehearsed end to end on a laptop, in Docker, on 2026-10-09: an old server
set up and backed up, destroyed, and a new one restored from the owner's
copy with these commands as written
([evidence](../../output/verification/2026-10-09-restore-rehearsal/rehearsal.md),
[report](restore-rehearsal-report.md)). That rehearsal fixed step 4 and
added the step on backups on the new server (now step 9). Again on 2026-12-03, at `0041`, after a first install from
the server runbook, with every container held and the app's own role; it
found that step 3 did not say how the new server gets its code and build
without the install's migration, and step 3 now says
([report](install-restore-rehearsal-2026-12-03-report.md)). Again on
2026-12-22, on the refreshed images, the dump sent as step 3 now says
([report](install-restore-rehearsal-2026-12-22-report.md)). Not yet on a
production server (release checklist, row 20).
The nightly drill uses the same `pg_restore` flags, so a copy whose drill
passed restores with them.

1. Pick the newest night whose `birka-<time>.drill.json` says `"ok": true`.
   Only a night whose `birka-<time>.dump.age` is here counts: one that
   failed at encryption brings its manifest and drill report here, its
   drill ok, but no archive
   ([report](key-mistakes-rehearsal-2026-12-19-report.md)).
2. On the owner's computer, open it with the key and check it is the archive
   that was drilled:
   ```sh
   age --decrypt -i birka-backup-key.txt -o birka.dump birka-<time>.dump.age
   shasum -a 256 birka.dump        # equals "archive_sha256" in birka-<time>.json
   ```
   If `age` ends with `age: error: failed to decrypt and authenticate
   payload chunk`, or the sum differs, the copy on this computer is
   damaged. Take the night before it whose drill says `"ok": true`, and
   use that night's time in steps 7 and 8: what was done between the two
   nights is lost with the rest, and step 8 lists the access given then
   (rehearsed 2026-12-19,
   [report](older-night-big-dump-rehearsal-2026-12-19-report.md)).
   If `age` says `no identity matched any of the recipients`, that night
   was encrypted to a key the owner no longer has (setting it up, 1): take
   the newest night since the new key ([report](copy-damaged-otherwise-rehearsal-2026-12-19-report.md)).
   If it says `malformed secret key` or `no secret keys found`, the key
   file was copied wrong: take it again from the password manager or the
   USB stick ([report](key-mistakes-rehearsal-2026-12-19-report.md)).
3. Prepare the new server as the [server
   runbook's first install](server-runbook.md#first-install) says, but
   only so far: [what it needs](server-runbook.md#what-it-needs), step 1's
   code at the release the shop ran (or a newer one: step 5 brings the copy
   up to it; rehearsed 2026-12-19, a night of `0040` onto `0041`'s code
   with that release's `.env`,
   [report](older-night-failed-disk-rehearsal-2026-12-19-report.md)), the `.env` from the password manager in `infra/` in place of
   step 2, and step 3's build. **Not step 3's migration or
   `scripts.app_role`, nor step 4:** they would fill the database, and
   step 4 here restores only into an empty one, as going back on the same
   server empties it first ([going back](server-runbook.md#going-back)).
   Copy `birka.dump` to the server as a file only you read, **never into
   `infra/backups/`**: the owner's computer collects from there (step 3 of
   setting up), and a plaintext copy is the whole database with every
   customer's name and phone (security review 2026-12-14). From the
   owner's computer, in one command:
   ```sh
   ssh <you>@<server> 'umask 077 && cat > ~/birka.dump' < birka.dump
   ```
   The file is yours alone from its first byte, and no other copy is left
   on the server. A copy sent with `scp` first, then copied again with a
   new mode, leaves the first behind, with the mode it came with
   (rehearsal, 2026-12-15). Then build and bring up `db` only:
   ```sh
   export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)
   docker compose build
   docker compose --profile ops build ops
   docker compose up -d --wait db
   ```
4. Restore into the empty database, from `infra/`, through the database's
   own container:
   ```sh
   docker compose exec -T db sh -c 'pg_restore --username="$POSTGRES_USER" --dbname="$POSTGRES_DB" --exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump
   ```
   Your own shell reads the file and hands it to the container, so it
   need be nowhere the containers see. The container holds the user, the password and the database from `.env`,
   and takes a local connection without a password; the single quotes keep
   those names for its shell. The server's own shell has not read `.env`:
   `$POSTGRES_PASSWORD` typed there is empty, and `pg_restore` would ask for
   a password, or wait for ever unattended (rehearsal, 2026-10-09). No output
   means it held.
5. Bring the schema up to the code, when the code is newer than the
   backup (nothing happens when it is not), and give the app's role its
   rights: a backup holds none, and the API cannot work without them
   ([ADR-0016](../decisions/ADR-0016-the-apps-database-role.md)):
   ```sh
   docker compose --profile ops run --rm --no-deps ops alembic upgrade head
   docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role
   ```
6. **Step 8's people first.** If step 8's list names a person (a phone
   signed out, someone taken out, a role given or changed), make each of
   those again now, on the owner's word, the sign-out first, with
   `scripts.people` as step 8 says: it needs only the database. Started
   before them, the restored server lets a phone signed out since read
   «Покупці», with the names and phones of customers erased since (step
   7), until the sign-out is made again (rehearsed 2026-12-05,
   [report](restore-erasures-access-rehearsal-2026-12-05-report.md)). Then `docker compose up -d`, sign in and open a stock
   view. Delete the plaintext `birka.dump` once the shop is running: on
   the server (`rm ~/birka.dump`) and on the owner's computer, where step 2
   opened it.
7. **Customers erased since that night** (owner, 2026-10-09;
   [ADR-0015](../decisions/ADR-0015-customer-data-retention.md)). The
   `backup-watch` service erases again, within the hour of starting, every
   customer whose term has run out. A customer erased on request after that
   night is back. If the old server's database can still be read, list
   those erasures there before it goes, in
   `docker compose exec db sh -c 'psql -U "$POSTGRES_USER" "$POSTGRES_DB"'`:
   ```sql
   SELECT entity_id AS credit_id, created_at FROM audit_log
   WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'
     AND created_at > '<the night restored>'
   ORDER BY created_at;
   ```
   On the restored server, where those names are back, read them for the
   owner, in the same `psql`:
   ```sql
   SELECT id, customer_name FROM customer_credit WHERE id IN ('<credit_id>', …);
   ```
   On leaving, `psql` may say it could not save its history: the
   database's container is read-only (ADR-0017), and nothing is lost.
   The owner finds each in «Покупці» by the name and presses «Стерти дані
   покупця» again. **A debt paid off since that night is open again:** its
   payment is lost with the rest of that day, so the press is refused
   («Борг ще не закрито: дані покупця з нього не стирають…»), and the
   name stays in «Покупці», for the owner and the store's sellers, until
   that payment is recorded again. Recorded again, the debt closes, and
   one press erases the customer from every closed debt under the same
   phone (rehearsed 2026-12-06,
   [report](restore-deeper-rehearsal-2026-12-06-report.md)). A debt
   returned since that night is open again the same way: the return is
   lost with it, and is recorded again as a return at the till, which also
   puts the goods back on the rail in the ledger and hands the cash part
   back in that day's drawer; then one press erases the customer
   (rehearsed 2026-12-07,
   [report](restore-gaps-rehearsal-2026-12-07-report.md)). How a payment
   or a return lost with the night is recorded again is the owner's to say
   ([owner pack](redesign/2026-11-19-owner-pack.md) № 94). If the old database is gone, the owner
   repeats the ones they remember: from the newest night, at most a day
   of them. Nothing on a screen marks them: once the server runs,
   «Покупці» shows each such name among the rest, for the owner to
   recognise.
8. **Access changed since that night** (rehearsed 2026-12-04,
   [report](amd64-build-rehearsal-2026-12-04-report.md)). Who works where,
   in which role, whose sign-ins were ended, and each store's state are
   rows of the database, so the restore brings them back as they were that
   night. A person given a role since has none again; one taken out or
   made a seller since is back in the old role; a lost phone signed out
   since (`scripts.people sign-out`) is signed in again for as long as its
   session lasts; a store blocked since trades again. List them on the old server's database before it goes, in
   the same `psql`:
   ```sql
   SELECT a.created_at, a.action, s.name AS store_changed, a.after
   FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id
   WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '<the night restored>'
   ORDER BY a.created_at;
   ```
   `after` names the person (`telegram_user_id`), the store's code and the
   role, or the store's new state. On the restored server, make each again
   on the owner's word, as the first time: the people with `scripts.people`
   ([server runbook, step 7](server-runbook.md#7-the-people)) before step
   6 starts the server, a store on «Магазини» once it runs. A person first
   given a role since that night is made again under a new row: what their
   phone kept from after the night is kept under the old one, and once they
   sign in anew it is neither shown nor sent. It is lost with the rest of
   the day, though the phone had said «Незавершене збережено.» (rehearsed
   2026-12-13 for a sale,
   [report](restore-first-sign-in-rehearsal-2026-12-13-report.md), and for a
   debt's payment, [report](restore-kept-payment-rehearsal-2026-12-13-report.md),
   and for a return and the drawer's count, [report](restore-kept-return-count-rehearsal-2026-12-13-report.md);
   the owner's question № 105), and so with the old database gone, the
   person remembered by the owner and made again before step 6 (rehearsed
   2026-12-19 on the same server, its database's files broken,
   [report](phones-before-going-back-rehearsal-2026-12-19-report.md)). Someone given a role before that night
   keeps their row, whenever they first signed in, and their phone sends
   what it kept. Make a
   sign-out first: until it is made again, the lost phone works. One
   sign-out made again for each person a `people.signed_out` line names
   ends every sign-in of theirs made before it, those made since that night
   too (since 2026-12-10). **The code of a release up to `55ab96c`**, as
   going back whole from the first update past it runs, raises the number
   by one only. There, a sign-out made again ends only the phones signed
   in before the one it repeats (rehearsed 2026-12-07,
   [report](restore-gaps-rehearsal-2026-12-07-report.md)); and a phone
   signed in after a sign-out made on the newer code holds a number of the
   clock's seconds, which no sign-out of that code reaches before the
   phone's sign-in runs out, 12 hours after it was made (rehearsed
   2026-12-10, [report](sign-out-after-restore-rehearsal-2026-12-10-report.md):
   each line made again, one by one, and four lost phones worked). On that
   code, make each person's sign-out in the same `psql` instead, once: it
   raises the number as the newer code does, and ends every sign-in of
   theirs (rehearsed the same day, with the server running: every phone
   refused, and she signed in again at once):
   ```sql
   UPDATE app_user SET session_epoch = greatest(session_epoch + 1, floor(extract(epoch FROM now() - timestamptz '2026-01-01 00:00:00+00'))::int)
   WHERE telegram_user_id IN (<each one signed out>);
   ```
   Then, still before step 6, check them in the same `psql`:
   ```sql
   SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN (<each one signed out>);
   ```
   Each is at least the `session_epoch` its last `people.signed_out` line
   names; one lower is a sign-out not made again. Made after step 6, a
   sign-out still refuses the lost phone from its next request, but what
   that phone did meanwhile stays under its person's name (rehearsed
   2026-12-07: it read «Покупці» and sold). If the
   old database is gone, the owner repeats the ones they remember, the
   people before step 6 too. Then, before step 6 too, read
   `docker compose run --rm --no-deps api python -m scripts.people list`
   to the owner, line by line: each person's role in each store as that
   night left them, and who was taken out. Make again whatever is not as
   it should be now. A sign-out has no line in it, so ask the owner
   whether any phone was lost since that night, and sign each such person
   out once, and when unsure too — the phone they hold only signs in
   again. On the code of a release up to `55ab96c`, make it by the
   `UPDATE` above. Once the server runs, «Магазини» shows each store's
   state as that night left it (rehearsed 2026-12-06, [report](restore-deeper-rehearsal-2026-12-06-report.md):
   a grant, a removal, a role and a store's state the owner did not
   remember each showed so). Both together were rehearsed on 2026-12-05
   ([report](restore-erasures-access-rehearsal-2026-12-05-report.md)): two customers erased and five access changes since
   the night, each listed, each made again.
9. **Backups on the new server.** The restored database holds no night of
   its own, so until one runs there the owner's section and the bot say the
   backups are not set up, or overdue, and nothing is copied. As in
   [setting it up](#setting-it-up), with the same key (`.env` already names
   it):
   ```sh
   mkdir -p backups && sudo chown 10001 backups
   docker compose --profile ops run --rm ops         # the new server's first night
   docker compose run --rm backup-watch python -m scripts.backup_watch --status   # "OK", exit 0
   ```
   Then cron and its log rotation (step 2), the read-only user (step 3), and
   the owner's computer pointed at the new server: its
   `BIRKA_BACKUP_SOURCE` (step 4). The old server's nights stay on the
   owner's computer beside the new ones, and go by date.

Anything written after that night is lost: at most one day, by the policy.
A phone that keeps a return, a debt payment, a stocktake count or an
order's step on something made after that night is held in that store, as
after going back whole ([server runbook](server-runbook.md#going-back);
rehearsed 2026-12-05 and 2026-12-07,
[report](kept-work-going-back-rehearsal-2026-12-05-report.md),
[report](kept-work-rest-rehearsal-2026-12-07-report.md)); one that keeps a delivery on it is let go as not recorded.
Onto a new server it goes the same way (rehearsed 2026-12-13,
[report](kept-new-server-rehearsal-2026-12-13-report.md)): a sale recorded
after the night whose answer the phone lost was sent again and recorded
once there, and a payment the phone never sent went once. With the old
`.env`, as step 3 says, a phone signed in before the night is not asked to
sign in again.
