# Backups: two keys, and a month's first night failed at encryption — rehearsed 2026-12-20

Baseline: `b10b81d` (main, PR #319), with the re-check of earlier copies
applied: the change this report comes with, not committed when this ran.
Status: rehearsed on a laptop, in Docker, on 2026-12-20 from 21:48 Kyiv.
All 3 checks held on the first run.

The re-check was not committed when this ran. It was applied from its
patch, kept beside the evidence, in a throwaway clone of main and installed
from there (`a584c16` in the clone). The user's checkout was not touched.
Every night here also read the earlier nights again; none was found
damaged, the nights moved back in time included.

Evidence: [the run](../../output/verification/2026-12-20-two-keys-failed-month/rehearsal.md),
[the patch](../../output/verification/2026-12-20-two-keys-failed-month/kept-recheck.patch),
and the script beside them.

## Why this was next

The key mistakes were rehearsed on 2026-12-19
([report](key-mistakes-rehearsal-2026-12-19-report.md)). Its «Not
rehearsed» named two cases:
- **Two recipients in `.env`:** not tried.
- **The failed night's files leaving:** read from the code, not waited
  for. PR #316 then made a month's night its first one encrypted and
  proven, and a night that failed at encryption leave after its 7 days.

The user picked «Backups: two keys, failed month» on 2026-12-20.

The rules rehearsed are the owner's, decided 2026-09-30
([business rules](business-rules.md)): every night kept 7 days, each
month's first night kept 3 months; each night encrypted to the owner's
key.

## How

One server, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's computer was a folder on this Mac, collecting with
`infra/pull-backups.sh`. `age` ran in the ops image. The keys were made
for the rehearsal; only their public halves are logged.

1. **The owner's key alone.** A night, collected, opened with the owner's
   key.
2. **T1, two keys.** A second key made, «the administrator's». Both public
   keys in `BIRKA_BACKUP_AGE_RECIPIENTS`:
   - first with a comma between them, a night, collected;
   - then with a space, another night, collected.

   Each night's manifest read for its recipients, and its archive opened
   with each private key alone.
3. **T2, a month's first night failed at encryption.** Three nights, their
   files renamed and their manifests' names rewritten to move them back in
   time (staging):
   - one failed at encryption (the owner's key with one character
     changed), moved to 1 November, 01:00 UTC;
   - one encrypted and proven, moved to 2 November;
   - one failed at encryption, moved to 3 days ago.

   Then a good night, with the owner's key written right, and the
   watcher's state.

## What held

| Check | Held |
|---|---|
| The API runs the re-check; a night with the owner's key opens with it, its SHA-256 as its manifest says | yes |
| **T1.** Two keys, by a comma and by a space: each night held (the watcher `OK`), its manifest names both keys, and each private key opens it alone, the SHA-256 as written. The owner's computer collected each, whole | yes |
| **T2.** The next good night (the watcher `OK`) deleted 1 November's night, failed at encryption, its plaintext with it. It kept 2 November's, encrypted, as November's copy. It kept the night failed 3 days ago, plaintext and all, for its 7 days. It read 6 earlier nights again and found nothing wrong | yes |

## What it shows

- **Two keys work as one.** A comma or a space between them, every night
  is encrypted to both, and either private key opens it. The owner and
  someone else they trust can each restore alone. Who that second key
  belongs to is the owner's choice. The runbook now says two may be given
  (§ «2. The server»).
- **A night that failed at encryption leaves after its 7 days, though it
  was its month's first.** Since PR #316 a month's copy is its first night
  encrypted and proven. So the server keeps no plaintext for 3 months, and
  each month's copy is one the owner's computer can collect and open.
- **The re-check reads moved nights as any others.** Their manifests
  named their new files, and their archives matched what their nights
  wrote.

## Not rehearsed

- **Months of real time:** the nights were moved back by renaming; the
  server's clock was today's. Rehearsed by the clock on 2026-12-21
  ([report](backups-across-months-rehearsal-2026-12-21-report.md)).
- **The re-check finding something:** here it read moved nights and found
  nothing wrong. A copy damaged on the server and one gone were rehearsed
  on a stand on 2026-12-21
  ([report](recheck-on-stand-rehearsal-2026-12-21-report.md)).
- **A second key copied wrong:** read from the code, not run. Each key is
  checked as the first is (`recipients_from`): one not shaped as a key
  fails the night as `key_invalid`, one with a wrong character fails it at
  encryption, as T2's failed nights did with the owner's key. Either way
  the night's copy is made, proven and kept unencrypted. The first key's
  mistakes were rehearsed on 2026-12-19.
- **The message sent by a real bot:** this stand has none.

## CI

The script, its patch and evidence beside them. The re-check itself is in
the same change, with its tests.
