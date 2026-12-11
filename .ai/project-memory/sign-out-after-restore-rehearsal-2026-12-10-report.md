# One sign-out made again after going back whole, at main and at the release before the fix — rehearsed 2026-12-10

Baseline: `2e5978d` (the sign-out fix, merged as PR #276) and `55ab96c`
(main before it, PR #275).
Status: rehearsed on a laptop, in Docker, through the API, in one run on
the evening of 2026-12-10. Of its 15 checks 14 held. The one that did not
is a finding in the documents merged with the fix, not in the app's code:
going back whole to `55ab96c` after the update, the sign-outs step 8 made
again did not end the lost phones. Restoring's step 8, the risk register
and ADR-0010 now say how to make them there.

Evidence: [the run](../../output/verification/2026-12-10-sign-out-after-restore/rehearsal.md),
with its script beside it. Branch: `docs/rehearsals-pairs-1210`.

## Why this was next

PR #276 made ending a person's sign-ins raise their number
(`session_epoch`) to at least the server clock's seconds since 2026-01-01,
not by one. It was tested in the backend's tests, and the documents said
two things that had not been run:
- after going back whole at the new code, one sign-out made again for a
  person ends every phone of theirs, those signed in since the night too;
- on the code of a release up to `55ab96c`, which going back whole from
  the first update past it runs, each sign-out line is still made again,
  one by one, as before.

The user chose this pair on 2026-12-10, after PR #276, with three more.

## How

One server, compose project `birka-restore-check`, Caddy on this Mac's
loopback (58180/58543), nothing else published. The phones are the API
through Caddy, signed in as Telegram signs them, with the tests' fake bot
token: «phone N» is the Nth sign-in of Ніна, a seller of `MAIN`.

1. **Installed at `55ab96c`**; Ніна signs in (phone 1); a night.
2. **The update to `2e5978d`**, the runbook's block. Its first line backs
   up the state being left: case B's backup.
3. **On main:** phone 1 lost, signed out; phone 2 signs in; a night (case
   A's); phones 2 and 3 lost in turn, each signed out; she holds phone 4.
4. **Case A: going back whole on the same server at main's code** to
   main's night, the server runbook's block as printed, run in its three
   parts. At its first `# here`, step 8's query; at its second, step 8 as
   now printed: Ніна signed out once. Then phone 4 is found lost after all
   and signed out on main; she holds phone 6 (phone 5 is the sign-in
   check of case A).
5. **Case B: going back whole to `55ab96c`** and the update's backup, the
   block as printed. At its second `# here`, each `people.signed_out` line
   made again, one by one, with `55ab96c`'s `scripts.people`, as step 8
   said for that release.
6. **Then, an observation:** her number raised in `psql` as main's code
   raises it.

## What held

| Part | What was done | What held |
|---|---|---|
| Install, update | `55ab96c` installed, a night, the update's block. | The API runs each; phone 1 works across the update. The update's backup taken. |
| On main | Phones 1, 2 and 3 lost, each signed out; a night between the first and the others. | Her number after each sign-out: 29 701 641, 29 701 646, 29 701 649, the clock's seconds, each above the last. Phones 1-3 refused, phone 4 works. |
| Case A, step 8's query | At the block's first `# here`. | Two `people.signed_out` lines since the night, naming 29 701 646 and 29 701 649 (each line names the number after it). |
| Case A, one sign-out | At the block's second `# here`, before the API starts. | Restored, her number was the night's 29 701 641; after one sign-out, 29 701 661. From the first answer phones 1-4 are refused (401), and she signs in again at once. |
| Case B, step 8's query | At the block's first `# here`, on the database being left. | Three `people.signed_out` lines since the update's backup: 29 701 641, 29 701 661, 29 701 668. |
| Case B, each line made again | Three sign-outs with `55ab96c`'s `scripts.people`, before the API starts. | **Did not hold.** Restored, her number was 0; after three sign-outs, 3. Phone 1 (signed in on the old release, number 0) is refused. Phones 2-5, all lost, still work (200): each signed in after a sign-out made on main, so each holds a number of the clock's seconds. Phone 6, hers, works. |
| The raise in `psql` | `UPDATE app_user SET session_epoch = greatest(session_epoch + 1, <seconds since 2026-01-01>)` for her, with the server running. | Every phone of hers, 1-6, refused; she signs in again at once, on `55ab96c`. |

## Findings

- **Going back whole to a release up to `55ab96c` after the update, step
  8 as merged with the fix did not end the lost phones.** That code's
  sign-out raises the restored number by one. A phone signed in after a
  sign-out made on main holds a number of the clock's seconds, which no
  sign-out of that code reaches. Such a phone works until its sign-in runs
  out, 12 hours after it was made (`session_ttl_seconds`).
  - Step 8's own check would have shown it: her number, 3, below the
    29 701 668 her last line named.
  - It reaches only this one going back: from the first update past
    `55ab96c`, to that release. A release with the fix never meets it.
  - **Fixed in the documents:** restoring's step 8 now makes the sign-out
    on that code in `psql`, once for each person, raising the number as
    the newer code does. The risk register and ADR-0010 §3 say so. The
    `UPDATE` was rehearsed with the server running; step 8 runs it before
    the server starts, in the same `psql` as its query.
- **At the new code, one sign-out made again ends them all**, as the fix
  meant. ADR-0010 §3 and step 8 said so; now rehearsed.

## Not rehearsed

- **The `UPDATE` before the API starts**, as step 8 now places it: run here
  with the server up. The database is the same either way. Rehearsed on
  2026-12-11 as printed, for two people
  ([report](sign-out-update-placed-rehearsal-2026-12-11-report.md)).
- **Pages:** the phones were the API through Caddy, as in the restore
  rehearsals before.
- **A real server, a real phone in Telegram:** release checklist, row 20.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.
