# Mistakes with the owner's key — rehearsed 2026-12-19

Baseline: `6976f6b` (main, PR #315).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 16:05 Kyiv.
All 12 checks held on the third run. The first two runs each stopped on a
check of the rehearsal's own, kept beside it:
- the first could not read a failing night's exit;
- the second took the watcher's `--status`, which exits 1 whenever the
  state is not OK, for a failure.

It found three things the backup runbook did not say. The runbook and the
Ukrainian server guide now say them. The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-19-key-mistakes/rehearsal.md),
[the first](../../output/verification/2026-12-19-key-mistakes/rehearsal-first-run.md)
and [the second](../../output/verification/2026-12-19-key-mistakes/rehearsal-second-run.md),
and the script beside them.

## Why this was next

Earlier the same day a lost key was rehearsed
([report](copy-damaged-otherwise-rehearsal-2026-12-19-report.md)). Its «Not
rehearsed» named a key copied wrong and the public key mistyped in `.env`.
The user picked them on 2026-12-19 as «Key mistakes».

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's computer was a folder on this Mac, with the collector
(`infra/pull-backups.sh`) run as its schedule would. `age` ran in the ops
image. This stand has no bot: the owner's messages were read where the
watcher queues them, `backup_alert`. The mistakes were the rehearsal's own
(staging): `.env` edited, the key file edited, and a second key made with
`age-keygen` as «someone else's». Public keys are logged; no private key
is.

1. **A night under the owner's key**, collected and opened.
2. **The public key mistyped in `.env`.**
   - A character short: the night by hand, the watcher's next look.
   - Then the next day, staged by moving the last night recorded 27 hours
     back, and the night again.
   - A character changed: its last letter swapped for another of age's
     alphabet, so it has a key's shape but not its checksum. The night,
     the watcher, the collector, restoring for real's step 1 as printed.
   - The owner's key back, a night.
3. **Someone else's public key in `.env`**, a real one: the night, the
   collector, the watcher, then the owner opening it. The owner's key
   back, a night, opened.
4. **The owner's key file copied wrong:** a character of its secret line
   changed; then that line missing. Restoring for real's step 2 each time;
   then the right copy.

## What held

| Part | What was done | What held |
|---|---|---|
| A night | Taken, collected, opened | `"ok": true`; it opens, its SHA-256 as in its manifest. |
| A character short | The night | `Not an age public key: age1…`, exit 2. Nothing written; `last-run.json` still the night before's. The watcher: `OK`. The owner: told nothing. |
| A day later | The night again, the last night recorded 27 hours old | Exit 2 again. The watcher: `OVERDUE`. The owner is queued «⚠️ Резервна копія не робилася вже 27 год. Ймовірно, на сервері зупинився нічний розклад. Подробиці — у застосунку, розділ «Резервні копії».» |
| A character changed | The night | Made and drilled (`"ok": true`), then `age: error: malformed recipient "age1…": invalid checksum`; the night failed, exit 1. The plaintext archive stays in `backups/`, `-rw-------`, with no encrypted one beside it. The watcher: `FAILED`. The owner is queued «⚠️ Нічна резервна копія не вдалася. / Копію не вдалося зашифрувати, і вона лишилася на сервері незашифрованою. / Попередні копії не видалено. …» |
| The collector | Run | It brought that night's manifest and drill report, not its plaintext, and said nothing: `1 encrypted backups here are whole; 0 damaged or missing`, exit 0. |
| Restoring for real, step 1 | As printed | It picked that night: its drill says `"ok": true`, and it has no archive. |
| The key back | A night | `"ok": true`. The failed night's plaintext still there: it is kept as every night is (below, «Not rehearsed»). |
| Someone else's key | The night, the collector, the watcher | All ok: `"ok": true`, exit 0, `OK`. Only the owner's key, opening it: `age: error: no identity matched any of the recipients`. |
| The key back | A night, opened here | It opens: the check that tells the key is the owner's. |
| The key file, a character changed | Step 2 | `… error at line 3: malformed secret key: invalid checksum` |
| The key file, its line missing | Step 2 | `… no secret keys found` |
| The right copy | Step 2 | It opens. |

## What it shows

- **A public key a character short stops every night silently for a
  day.** The night refuses the key before it records anything. The
  watcher sees nothing until the last good night is 26 hours old. Then the
  owner hears that the schedule has probably stopped, though it ran: the
  cron log says why. A character changed is told at once.
  Fixed on 2026-12-20 (`fix/backup-key-mistyped-heard`): such a night is
  made, proven, kept unencrypted and recorded as failed (`key_invalid`),
  and the owner is told that night.
- **A night that failed at encryption leaves a trap for restoring.** Its
  manifest and drill report reach the owner's computer and say ok, with
  no archive beside them. Restoring for real's step 1, as printed, took
  it.
- **Someone else's key is told by nothing but opening a night.** Every
  night, its drill, the collector and the watcher said ok.
- **A key file copied wrong is told in age's own words**, not a damaged
  copy's nor a lost key's.

**Added to the backup runbook and the Ukrainian server guide:**
- Setting it up, 2: what the first night says when the key is typed
  wrong. A key gone wrong later: a character short is heard only after 26
  hours, as a stopped schedule, and the cron log says why; a character
  changed is told at once, and its plaintext stays in `backups/` until it
  leaves with its night.
- Setting it up, 4: after the collector's first run, open the newest night
  once with the key, then delete `birka.dump`. Only that tells the key on
  the server is the owner's. A new key's bullet says the same.
- Restoring for real, step 1, in the runbook only: only a night whose
  `.dump.age` is here counts. Step 2: `malformed secret key` or `no secret
  keys found` means the key file was copied wrong; take it again.

**For the owner:** the 26-hour silence and the message's «Ймовірно, на
сервері зупинився нічний розклад» are the app's as built. Whether a night
that cannot start should be told sooner, or in other words, is the
owner's to decide. It is not changed here.
The user chose on 2026-12-20 to have it told that night, as above; the
words «Ключ власника на сервері записано з помилкою, тож копію не
зашифровано.» are put to the owner as question № 111
([owner pack](redesign/2026-11-19-owner-pack.md)).

## Not rehearsed

- **Two recipients in `.env`** (the owner's and another's): not tried.
  Rehearsed on 2026-12-20: by a comma or a space, each night encrypted to
  both, each private key opening it alone
  ([report](two-keys-failed-month-rehearsal-2026-12-20-report.md)).
- **The failed night's files leaving:** read from the code
  (`nightly_backup.py`, `to_keep`), not waited for. Every night is kept 7
  days, and each month's first night whose drill passed is kept 3 months.
  A night that failed at encryption has a drill that passed. So if it is
  the month's first, its plaintext stays on the server 3 months, and the
  night kept for that month is one the owner's computer has no archive of.
  Not changed here: whether `to_keep` should ask for the encrypted archive
  is a fix of its own.
  Fixed later (PR #316, 2026-12-20): a month's night is its first one
  encrypted and proven; a night that failed at encryption leaves after its
  7 days.
  Rehearsed on 2026-12-20, with 1 November's night failed at encryption:
  the next good night deleted it, plaintext and all, and kept 2
  November's, encrypted, as the month's
  ([report](two-keys-failed-month-rehearsal-2026-12-20-report.md)).
- **The message sent by a real bot:** this stand has none. It was read
  where the watcher queues it, `PENDING`.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
