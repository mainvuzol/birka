# A copy damaged or missing on the owner's computer, and nights encrypted to a key the owner no longer has — rehearsed 2026-12-19

Baseline: `d9877b7` (main, PR #314).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 14:11 Kyiv.
All 9 checks held on the first run. Two passages of the backup runbook
were fixed or added, and the same two in the Ukrainian server guide. The
app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-19-copy-damaged-otherwise/rehearsal.md)
and the script beside it.

## Why this was next

Earlier the same day the newest copy was damaged on the owner's computer
and found at restoring for real's step 2, where `age` failed. The night
before was restored instead
([report](older-night-big-dump-rehearsal-2026-12-19-report.md)). That
report's «Not rehearsed» named a copy damaged otherwise: missing, or opened
with the wrong key. Two runbook passages had not been seen:

- the collector's `DAMAGED OR MISSING` line, with its recipe (delete the
  night's files here and run again). No rehearsal's evidence held it;
- a key the owner no longer has. The runbooks said nothing of a new key.

The user picked it on 2026-12-19 as «Copy damaged otherwise».

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's computer was a folder on this Mac, with the collector
(`infra/pull-backups.sh`) run as its schedule would. `age` ran in the ops
image.

1. **A night, collected whole.**
2. **Its copy damaged here** (staging: 4 KiB in its middle zeroed, as a
   disk fault would). The collector run twice. Then the runbook's recipe:
   that night's files deleted here, and the collector run again.
3. **Its archive deleted here**, the manifest and drill report left; the
   collector run. Then another night, deleted from the server (staging,
   as if past the server's keeping) and its archive deleted here; the
   collector run twice; then the recipe.
4. **The owner's key lost** (staging: its file deleted). A new one made
   and its public key put on the server, as setting it up's steps 1 and 2
   say. Restoring for real's steps 1–2 tried before any night under the
   new key; then the first night by hand, collected, and steps 1–2 again.

## What held

| Part | What was done | What held |
|---|---|---|
| A night | Taken, collected | `1 encrypted backups here are whole; 0 damaged or missing`. |
| Damaged here | The collector, twice | Each run: `0 encrypted backups here are whole; 1 damaged or missing` and `DAMAGED OR MISSING: …/birka-20261219T121126Z.dump.age`, exit 1. It was not collected again on its own. |
| The recipe | Its three files deleted here, run again | Collected again, whole, exit 0. Steps 1–2 opened it with the owner's key; its SHA-256 as in its manifest. |
| Missing here, on the server | The collector | Collected again on its own: exit 0, `1 … whole; 0 damaged or missing`. Nothing said of it. |
| Missing here and on the server | The collector, twice | Each run: `DAMAGED OR MISSING` of it, exit 1. With its files deleted here, the run is clean (exit 0) and the night is gone from here. |
| A new key | Before any night under it | Step 1 picks the newest night, its drill `"ok": true`. Step 2 with the new key: `age` exits 1, `age: error: no identity matched any of the recipients`. |
| The first night under it | By hand, collected | Step 1 now picks it; step 2 opens it with the new key, its SHA-256 as in its manifest. The night before still cannot be opened. |

## What it shows

- **The recipe for a damaged copy holds as printed.** The collector
  catches it at every run and fails until the night's files are deleted
  here; then it collects it again while the server has it.
- **A copy missing here is not what the runbook said.** The runbook said
  an archive named by `DAMAGED OR MISSING` is never collected again on its
  own. One deleted here is collected again on the next run, without a
  word, while the server still has it. The line comes only when the
  server has none, and deleting the night's files here then ends it: the
  night is gone from here too.
  - **Fixed in the backup runbook and the Ukrainian server guide:** the
    bullet now tells the two apart.
- **A lost key leaves no copy the owner can open until the next night.**
  The server's drill does not need the owner's key, so the nights before
  the new key still say `"ok": true`, and restoring for real's step 1
  picks one of them. `age` refuses it with words different from a damaged
  copy's. Taking the first night by hand at once closes the gap.
  - **Added to the backup runbook:** setting it up, 1, says what a new key
    does and to take the first night at once; restoring for real's step 2
    names `age`'s words and says which night to take. The Ukrainian
    server guide has the first.

## Not rehearsed

- **A key copied wrong, or the public key mistyped in `.env`:** only a
  lost key was tried. Rehearsed later that day: a public key a character
  short is heard only 26 hours later; a night that failed at encryption
  put restoring step 1 on a night with no archive; the backup runbook says
  both, and that the first night is opened once
  ([report](key-mistakes-rehearsal-2026-12-19-report.md)).
- **The server's own copy damaged** after its night: not tried.
  Rehearsed later that day: the recipe fetches the same damaged copy each
  time; the backup runbook now says what ends it
  ([report](server-copy-damaged-rehearsal-2026-12-19-report.md)).
- **A real NAS or a second computer:** a folder on this Mac.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
