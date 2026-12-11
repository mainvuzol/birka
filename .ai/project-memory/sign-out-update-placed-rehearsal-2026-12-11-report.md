# Restoring's step 8 at `55ab96c`, its `UPDATE` placed before the API starts, for two people — rehearsed 2026-12-11

Baseline: `6ed6347` (main, PR #277) and `55ab96c` (main before the
sign-out fix, PR #275).
Status: rehearsed on a laptop, in Docker, through the API, in one run on
the evening of 2026-12-11. All 11 checks held. The app's code is unchanged;
nothing in the documents needed correcting.

Evidence: [the run](../../output/verification/2026-12-11-sign-out-update-placed/rehearsal.md),
with its script beside it. Branch: `docs/rehearsals-pairs-1211`.

## Why this was next

PR #277 corrected restoring's step 8 for going back whole to the code of a
release up to `55ab96c`: each person's sign-out is made there in `psql`,
by an `UPDATE` that raises their number as the newer code does. The run of
2026-12-10 ([report](sign-out-after-restore-rehearsal-2026-12-10-report.md))
ran that `UPDATE` for one person with the server up, not where step 8
places it: before the server starts, in the same `psql` as its check. The
user chose this pair on 2026-12-11 with three more.

## How

One server, compose project `birka-restore-check`, Caddy on this Mac's
loopback (58180/58543), nothing else published. The phones are the API
through Caddy, signed in as Telegram signs them, with the tests' fake bot
token. Ніна and Віра are sellers of `MAIN`.

Step 8's two statements are read from `backup-restore-runbook.md` as
printed, `<each one signed out>` filled in with both people; nothing of
them is retyped.

1. **Installed at `55ab96c`**; Ніна and Віра sign in; a night.
2. **The update to main**, the runbook's block. Its first line backs up
   the state being left: the backup going back goes to.
3. **On main:** Ніна's phone lost and signed out, then her next one;
   Віра's lost once. Each holds the phone signed in after.
4. **Going back whole to `55ab96c`** and the update's backup, the server
   runbook's block as printed, in its three parts:
   - at its first `# here`, step 8's query on the database being left;
   - at its second `# here`, before the API starts, step 8's `UPDATE`,
     once, for both, then step 8's check in the same `psql`;
   - the block's end: the server starts.

## What held

| Part | What was done | What held |
|---|---|---|
| Install, update | `55ab96c` installed, a night, the update's block. | The API runs each; both phones work across the update. |
| On main | Three sign-outs: Ніна twice, Віра once. | Each number the clock's seconds (Ніна 29 786 506, Віра 29 786 503); the three lost phones refused, the two they hold work. |
| Step 8's query | At the block's first `# here`. | Each person's last `people.signed_out` line names their number on main. |
| The `UPDATE` | At the block's second `# here`, as printed, for both. | Restored, both numbers were 0; the `UPDATE` changed two rows, to 29 786 517 each. |
| A, the phones | The server started on `55ab96c`. | From its first answer all five phones are refused (401): the three lost and the two they held. Each signs in again at once (200). |
| B, step 8's check | The `SELECT` as printed, in the same `psql`. | Each number is at least the one their last line names, and above the restored 0. |

## Findings

None. What the run shows:
- **Step 8 for the old release holds as printed**: one `UPDATE` for
  everyone signed out since that night, before the server starts, ends
  every sign-in of theirs from the server's first answer, the phones they
  hold too, which only sign in again.
- **Step 8's check reads it**: each number above the one its last line
  names.

## Not rehearsed

- **A real server, a real phone in Telegram:** release checklist, row 20.
- **Pages:** the phones were the API through Caddy, as in the restore
  rehearsals before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
