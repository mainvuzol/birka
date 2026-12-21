# A night's archive damaged on the server after its night — rehearsed 2026-12-19

Baseline: `6976f6b` (main, PR #315).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 16:00 Kyiv.
All 8 checks held on the first run. It found a case the backup runbook's
recipe does not end; the runbook and the Ukrainian server guide now say
what does. The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-19-server-copy-damaged/rehearsal.md)
and the script beside it.

## Why this was next

Earlier the same day a copy damaged or missing on the owner's computer was
rehearsed, with the collector's `DAMAGED OR MISSING` and its recipe
([report](copy-damaged-otherwise-rehearsal-2026-12-19-report.md)). Its
«Not rehearsed» named the server's own copy damaged after its night. The
recipe says to delete that night's files on the owner's computer and run
again, «it is collected again while the server still has it». If the
server's copy is the damaged one, it would be collected damaged again.
The user picked it on 2026-12-19 as «Server copy damaged».

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's computer was a folder on this Mac, with the collector
(`infra/pull-backups.sh`) run as its schedule would. `age` ran in the ops
image. The damage (staging): 4 KiB in the middle of an archive zeroed on
the server's disk, as a disk fault would.

1. **A night, collected whole.**
2. **Its archive damaged on the server** after the owner's computer had
   it; the collector run.
3. **The next night's archive damaged on the server** before the owner's
   computer collected it. The collector run; then the recipe twice. Then
   restoring for real's steps 1–2, as printed.
4. **The night after**, whole, collected.
5. **The administrator deletes the damaged night's files on the server**,
   then they are deleted on the owner's computer; the collector run, and
   another night collected.

## What held

| Part | What was done | What held |
|---|---|---|
| A night | Taken, collected | Whole. |
| Damaged on the server, after | The collector | `1 encrypted backups here are whole; 0 damaged or missing`, exit 0: it never fetches a night it has. The owner's copy opens, its SHA-256 as in its manifest. On the server the archive's sum no longer matched `encrypted_sha256`; nothing there looked. |
| Damaged on the server, before | The collector | `DAMAGED OR MISSING: …/birka-20261219T140054Z.dump.age`, exit 1. |
| The recipe | Its files deleted here, run again; twice | Each time the same damaged file came back: the same line, exit 1. |
| Restoring for real meanwhile | Steps 1–2 | Step 1 picked the damaged night (its drill report says `"ok": true`). Step 2: `age: error: failed to decrypt and authenticate payload chunk`, the runbook's own words. The night before opened, as step 2 says. |
| The night after | Taken, collected | Whole, its night `"ok": true`; still `2 … whole; 1 damaged or missing`, exit 1. |
| Deleted on the server | `rm backups/birka-<time>.*` there, then the files here | Exit 0, `2 … whole; 0 damaged or missing`. The next night: `3 … whole`, exit 0. The night is gone from both. |

## What it shows

- **The recipe does not end a damage on the server.** It fetches the same
  damaged file each time. Nothing on the server notices: that night and
  its drill still say ok, and so does every night after it. Every
  collector run fails until the server no longer has that copy. The
  server deletes it with its night: after 7 days, or after 3 months if it
  was the month's first, since its drill passed.
  - **Added to the backup runbook and the Ukrainian server guide:** if it
    comes back damaged, the server's copy is damaged. The administrator
    may delete that night's files there, then here, and run again. Until
    then, restoring for real takes the night before.
  - **For the owner:** deleting a night on the server is offered beside
    waiting; it shortens that one night's keeping, which is the owner's
    rule ([business rules](business-rules.md), owner decision 2026-09-30).
    The night cannot be read either way.
  - **Since 2026-12-20 the server notices:** its next night reads the
    damaged archive again, fails and names it; nothing is deleted until
    the administrator deletes that night's files, which is now the way
    it ends.
- **A damage after the owner's computer has the night does no harm.** The
  owner's copy is whole, and the collector never fetches a night again.
- **Restoring for real's step 2 holds here as printed.** `age`'s words
  were those it names, and the night before opened.

## Not rehearsed

- **A damage on the server found by the server:** nothing reads an
  archive again after its night; not added.
  Added on 2026-12-20: each night reads every earlier night's archive
  again against its manifest; one that no longer matches fails the night,
  named, and the owner is told that night (owner pack № 112 for the words).
  As on any failed night, nothing is deleted until that night's files are.
  Rehearsed on a stand on 2026-12-21, a copy damaged and one gone
  ([report](recheck-on-stand-rehearsal-2026-12-21-report.md)).
- **The month's first night damaged:** its keeping read from the code
  (`to_keep`), not waited for.
- **A real disk fault, a real NAS:** 4 KiB zeroed by the rehearsal; a
  folder on this Mac.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
