# A returned debt erased since the night, a forgotten sign-out, and the old database gone on the same server — rehearsed 2026-12-07

Baseline: `115c4055` (the second store's drawer across 06:00, merged as
PR #274).
Status: rehearsed end to end on a laptop, in Docker, on one server at
main. It ran a night, was changed on the owner's word, and went back whole
by the server runbook's block as it prints it, with one sign-out
forgotten. It then ran another night, was changed again, and lost its
database's disk while it ran. It went back whole on the same server from
the owner's copy. Every command and every check held (28), on the first
run.

Four findings. None needs a change to the app before release, but one is
the app's to weigh (the third). Each is proposed for the runbooks and the
risk register.

- **A customer erased since the night whose debt was then returned stays
  named, as one whose debt was paid.** The restore reopens the debt: 1 500
  owed, her name back in «Покупці» for the owner and the store's sellers,
  the store owed 1 500 by one customer. Step 7's «Стерти дані покупця» is
  refused («Борг ще не закрито…»). Here what records it again is the
  return, made again at the till. It puts the coat back on the rail in the
  ledger and hands 500 back in that day's drawer. Then one press erases
  her.
- **A forgotten sign-out: the lost phone works again, and the listing kept
  from the old database brings it to light.** It read «Покупці» with the
  name erased since and sold under the seller's name. The listing's line
  `people.signed_out` names her `session_epoch` (1); on the restored server
  it was 0. Made then, with the server running, the sign-out refused the
  phone from its next request.
- **One sign-out made again ends only the first of two lost phones.** A
  person signed out twice since the night needs two. Remembered once, her
  second lost phone kept working until a second sign-out.
- **The old database gone on the same server: going back whole works, but
  the block's first line backs up an empty database.** Compose starts a new,
  empty database for it. The night's file is written and collected by the
  owner's computer: 0 rows, its drill failed. The block stops there, and
  its first `# here` has nothing to list. The rest of the block held.

Evidence: [the run](../../output/verification/2026-12-07-restore-gaps/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-gaps-1207`.

## Why this was next

The user chose it on 2026-12-07, after PR #274, with the drawer's and the
kept work's gaps. The restore rehearsal of 2026-12-06
([report](restore-deeper-rehearsal-2026-12-06-report.md)) listed three
cases as not rehearsed:
- **a customer erased since whose debt was returned, not paid,** since the
  night;
- **a forgotten sign-out, run:** the list's lines were read, and the lost
  phone working again was rehearsed on 2026-12-04, never the two together;
- **the old database gone on the same server** (going back whole after a
  failed disk): only a new server was restored.

## How

One script (`rehearse_restore_gaps.py`, beside the evidence) loads the
2026-12-06 rehearsal and its helpers: the install's shell, the phones, the
shop, and going back whole **as the server runbook prints it**, read from
the page and cut at its two `# here` lines. Each block runs in
`/bin/sh -e` from the server's `infra/`. The server stays at main
throughout: nothing here is about versions. So the block's "code the
backup was taken with" is main.

It ran in the compose project `birka-restore-check`, with Caddy on the
loopback ports 58180/58543. The drawer rehearsal stands in
`birka-edge-check` until 9 December. This one kept out of that project, its
ports and its volumes, and refuses to start between 05:00 and 07:30 Kyiv.
It ran from 22:41 Kyiv; the whole run took under two minutes, every build
from the build cache. Its containers, volumes and images were removed at
the end; the build cache stays.

The people, on `MAIN` (Магазин на Ринку):
- Оксана and Ніна, sellers. Оксана's phone is lost after the first night,
  and Ніна's twice after the second;
- Лариса, its manager, made a seller after the first night;
- Віра, given `MAIN` after the second night.

The shop: an opening list approved; Лоран шоколад and бежевий delivered.
Галина Повернена bought a coat for 2 000 in parts, 500 paid.

The failed disk: with the server running, the database's container and its
volume were removed, and nothing else. On a real server the container may
stay, restarting over a broken data directory; the volume is what is lost.

## What held

| Part | What was done | What held |
|---|---|---|
| Installed and used | Main (`115c4055`, `0041`); the owner, the stores, the three people; the shop through the API | Галина owes 1 500, open; the store is owed 1 500 by one customer; Оксана's and Ніна's phones signed in. |
| The night | Cron's command by hand; the owner's computer collects it | The owner's computer holds it. |
| Since the night | Ніна takes the coat back at the till: the debt lowered by 1 500, 500 handed back in cash, nothing owed. The owner erases Галина on request («erased 1, still open 0»). On the owner's word: Оксана's phone signed out; Ніна given `SECOND`; Лариса made a seller. One more sale | On the server being left: the lost phone refused (401), «Покупці» too; Ніна has `SECOND`; nothing owed; «Покупці» names nobody. The night opened with the owner's key, its SHA-256 equal to `archive_sha256`. |
| Going back whole, as printed, the sign-out forgotten | The block to its first `# here` (4.2 s). There: step 7's query (Галина's erasure) and step 8's (the sign-out, then two grants), kept by the administrator. To the second `# here` (7.1 s): the database removed, restored, its rights. There: the two grants made again, **the sign-out forgotten**. The end: `up -d`, readiness | The API runs main on `0041`; the night's ledger is back: the return and the later sale are gone. |
| The lost phone | Оксана's lost phone, as it was | **It works again:** it reads «Покупці», which names «Галина Повернена», and sells (201). The sale is recorded as Оксана's. |
| Step 7, the rest | Галина's name read on the restored database; «Стерти дані покупця» pressed | **Her debt is open again**, 1 500, with her name; the store is owed 1 500 by one customer. The press is refused: `STILL_OWED`, «Борг ще не закрито: дані покупця з нього не стирають…». «Покупці» names her to the owner and to Ніна, a seller. **The return made again at the till** by Ніна: 201, the debt lowered by 1 500, 500 back in cash, nothing owed; the coat on the rail again in the ledger. Then one press erases her («erased 1, still open 0»); «Покупці» names nobody; nothing owed. |
| The forgotten sign-out, brought to light | The kept listing read against what was made; each signed-out person's `app_user.session_epoch` read | The listing's `people.signed_out` line names Оксана with `session_epoch` 1. On the restored server hers is 0: not made again. Made then, with the server running: the lost phone is refused from its next request, «Покупці» too. Оксана signs in again on her new phone. |
| A second night; since it | Cron's command; collected. Ніна's phone lost and signed out; her new phone lost and signed out again; her third signs in. Віра given `MAIN`; one more sale | Ніна's first two phones refused, the third works (her epoch 2); Віра in `MAIN`. |
| The disk fails | The database's container and volume removed; the API and the watcher left running | The administrator's checks ("When the server does not answer"), 1–4: **`ps` lists `api` (healthy), `backup-watch` and `caddy`, and no `db` at all**. Readiness from outside: `{"status":"not_ready","reason":"database"}`. The API's log: `database.unreachable`. The disk: 2 % used. No volume `…_db_data`. |
| Going back whole on the same server, the old database gone | Restoring for real's steps 1–2 on the owner's computer: the newest night whose drill says ok is the second night; opened, its SHA-256 equal. The block, as printed, to its first `# here` | **It stopped at its first line** (exit 1). `docker compose --profile ops run --rm ops` started the database it depends on, **a new, empty one**, and backed it up. The night's archive, manifest (no migration, 0 rows) and drill (failed: «relation "organization" does not exist») were written to `backups/`. Its row in the database failed too, and `last-run.json` now says the night failed. The rest of that part, without the line, held (1.9 s). |
| | The first `# here` | Step 7's and step 8's queries: «relation "audit_log" does not exist». Nothing to list from. |
| | To the second `# here`; there, what the owner remembers: Ніна's phone lost, signed out once; `scripts.people list` read to them; the end | The new empty database was removed and the night restored (6.8 s). The list shows no Віра: given `MAIN` again. Asked about lost phones, the owner names Ніна's, already made. The API runs main on `0041`; the second night's stock and sales are back, the later sale is not. |
| Ніна, signed out once | Her three phones asked | Her epoch is 1. Phone A, lost first: refused. **Phone B, lost second: works.** Phone C, the one she holds: works. Signed out a second time: A and B refused, C works. A third time: C refused too, and it signs in again at once, with her stores. |
| Backups, after | The owner's computer collects; step 1 read there; the watcher's status; the first night here; status again | The owner's computer holds **the empty night beside the real ones**, the newest manifest (no migration, 0 rows). Step 1 still picks the night restored, since the empty night's drill failed. Before a night runs here, the watcher's status is `NOT_SET_UP`, with no latest night: the restored database holds no night of its own, on the same server too. The first night held (195 rows, drill ok); status `OK`. A sale recorded (201). |

## Findings

**A customer erased since the night whose debt was returned since stays
named, as with a payment.** A return of a sale in parts settles its debt
(owner, 2026-10-01). Lost with the night, the debt is open again with the
customer's name, and the erasure is refused as for a payment lost so
(2026-12-06). Here what is lost is a return, so it is recorded again as a
return at the till. That also puts the coat back on the rail in the
ledger, and its cash part goes out of the drawer at the time it is typed.
The coat was on the rail all along and the cash had left the drawer on the
lost day, so the ledger and the drawer come right only once it is typed
again. Whether a return lost with the night is typed again as an ordinary
return or «з паперу» («Вношу повернення з паперу» → «Сервер не відповідав», as
for a payment), and by whom, is the same question as owner pack № 94,
widened below.

**A forgotten sign-out: the lost phone works, and the kept listing brings
it to light.** Step 8's query, run while the old database can be read, has
one line per sign-out, `people.signed_out` with the person's
`telegram_user_id` and their new `session_epoch`. Forgotten at the second
`# here`, the restored server let the lost phone read «Покупці», with the
name erased since, and sell under Оксана's name. Nothing on a screen said
so. Comparing the kept lines with `app_user.session_epoch` on the restored
server found it: 0 where the line says 1. A sign-out made with the server
running took effect from the phone's next request. What the lost phone did
meanwhile stays recorded under its person's name.

**One sign-out made again ends only the first of two lost phones.** A
sign-out raises the person's `session_epoch` by one, and a sign-in older
than the current value is refused (`app/api/deps.py`). A restore puts back
the night's value, while the phones that signed in since keep their newer
numbers. Ніна was signed out twice since the night: phone A from before
the first sign-out, phone B from between the two, phone C after. Made
again once, the sign-out refused A only; B, a lost phone, worked until a
second. With the old database readable, step 8's listing has a line per
sign-out, and making each again reaches the right value. From memory, an
owner who remembers "Ніна's phone was lost" makes one. A third sign-out
refused the phone she holds, which signed in again at once: a sign-out one
more than remembered costs one sign-in. This is the app's to weigh: a
sign-out made again after a restore could reach past every sign-in made
since, for example by raising the value by more than one. Nothing was
changed here.

**The old database gone on the same server: way 3's block, with two parts
that assume the old database.**
- **Its first line,** "the state being left, kept too", has nothing left to
  keep. `ops` depends on the database, so Compose creates a new, empty
  volume and starts it. The night backs up the empty database and writes
  its files into `backups/`: an encrypted archive, a manifest with no
  migration and 0 rows, a drill that failed. Its row cannot be written,
  `last-run.json` says the night failed, and the block stops, under `-e`.
  Pasted into a shell, the next lines would run on. The owner's computer
  collects the empty night as the newest. Restoring for real's step 1
  skips it only because its drill failed, and a later restore must not
  take it.
- **Its first `# here`** has nothing to list: the owner repeats what they
  remember, as restoring for real's steps 7 and 8 say for the old database
  gone, the people's list read to them before `up -d`.
- **Everything else held as printed.** The volume it removes is the new
  empty one; the restore, the rights, the people at the second `# here`,
  the start and readiness each held.

What assumes a new machine: restoring for real's step 3 (the code, the
`.env`, the build) is on the same server already. Of step 9, only the
first night and `--status` apply here: `NOT_SET_UP` until a night runs,
then `OK`. Cron, the read-only user and the owner's computer stay as they
were.

Seen by the administrator: the database lost does not show as a service
down. `docker compose ps` has no `db` line at all, and the API stays
`healthy`. Readiness says `database`, and `docker volume ls` has no
database volume.

## Questions

**For the owner: owner pack № 94, widened to a return.** A return of a
sale in parts made after the night is lost with it as a payment is, and
for an erased customer it holds the erasure the same way. Typed again as
an ordinary return, or through «Вношу повернення з паперу» → «Сервер не відповідав», with who took
it back and when, and by whom.

**For the app (not the owner's):** whether a sign-out made after a restore
should reach past every sign-in made since the night. Until then the
runbook asks for one per sign-out since the night, and one more when
unsure.

## Not rehearsed

- **A close of the drawer between the lost return and its typing again:**
  the 500 handed back on the lost day and typed again later, across a
  close, was not counted. The drawer's side, without a restore, rehearsed
  on 2026-12-13: a return typed after the close is −X on it and +X on the
  next ([report](outage-return-payment-close-rehearsal-2026-12-13-report.md)).
- **A failed disk that leaves the database's container restarting** over a
  broken data directory: here the container went with its volume.
  Rehearsed on 2026-12-19, `pg_control` zeroed
  ([report](older-night-failed-disk-rehearsal-2026-12-19-report.md)).
- **The server's whole disk lost**, `backups/` and the code with it: that is
  a new server (2026-12-06).
- **Pages:** the phones were the API through Caddy, as in the restore
  rehearsals before.
- **A real server, a real phone in Telegram:** release checklist, row 20.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
