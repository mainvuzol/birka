# The night's copy in the administrator's home, going back whole and restoring onto a new server — rehearsed 2026-12-15

Baseline: `5e425f2` (main, PR #293).
Status: rehearsed on a laptop, in Docker, on 2026-12-15, both ways the
copy is used, each run as its runbook prints it. All 15 checks held on the
first run. Preparing it found one flaw in the printed copy line. Both
runbooks now print one command for it, and that command is what ran. The
app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-15-restore-copy-moved/rehearsal.md)
and the script beside it.

## Why this was next

On 2026-12-14 the security review (INFRA-1) moved the night's opened copy
out of `backups/`. The owner's computer collects from that directory, and a
plaintext copy is the whole database, every customer's name and phone
included. Both restore procedures now put the copy in the administrator's
home, readable by them alone. The server runbook said its block had been
rehearsed as printed only before the copy moved. The release checklist walk
of 2026-12-14 named it as a developer's to do. The user chose it on
2026-12-15.

## Found while preparing it

Both runbooks gave the copy as `install -m 600 birka.dump ~/birka.dump`.
That command copies a file **already on the server**: whatever put it there
(`scp`, a file manager) left one copy behind, with the mode it arrived with.
Run from the home directory itself, it is a copy onto itself. The runbooks
now print one command, run on the owner's computer, where restoring for
real's step 2 opened the copy:

```sh
ssh <you>@<server> 'umask 077 && cat > ~/birka.dump' < birka.dump
```

The file is created readable by its owner alone (`-rw-------`) from its
first byte, and no other copy reaches the server. The backup runbook gives
it in step 3, and the server runbook's going-back paragraph gives the same
line.

## How

Servers at main, compose project `birka-kept-check`, one at a time, Caddy
on this Mac's loopback (58280/58643). The two networks of 2026-12-14,
`edge` and `data`, were made internal for the run: no way out but Caddy's
loopback, so nothing could reach Telegram. Each server's shell had a home
of its own, so `~` was the server's and not this Mac's. The copy line's
remote half (`umask 077 && cat > ~/birka.dump`) ran on the server, fed the
owner's opened file. The `ssh` hop itself was not run: there is one
machine. Each block was read from its runbook: the server runbook's
going-back block, cut at its two `# here` lines, and the backup runbook's
steps 3, 4 and 5.

1. **Installed at main.** Through the API, the owner sells on credit to
   Ганна Платна, 2 000, 500 paid now. The night by cron's command; the
   owner's computer collects it. Then 300 is paid.
2. **Going back whole, on the same server.** The night opened on the
   owner's computer, the copy made, the block run as printed, the copy
   deleted on both machines. Then 200 is paid.
3. **The server lost; restoring for real onto a new one.** A fresh clone
   at the same commit, the `.env` from the password manager, the copy made
   again, steps 3-6 as printed, the copy deleted on both machines.

## What held

| Part | What was done | What held |
|---|---|---|
| The night | Cron's command; collected; 300 paid | The owner's computer holds the night, in which Ганна owes 1 500; after the payment she owes 1 200. |
| The copy, on the same server | The line's remote half | `~/birka.dump` is `-rw-------` and the owner's file byte for byte; no other plaintext copy anywhere on the server. |
| Going back | The block, its three parts | It has its two `# here` lines and restores from `~/birka.dump`. Main runs again; Ганна owes 1 500, the 300 lost with the night. |
| After going back | The owner's computer collects; `rm ~/birka.dump` | Nothing plaintext in `backups/` or in what was collected. No `birka.dump` on the server or the owner's computer. |
| The new server | 200 paid; the old server's volumes removed; steps 3-6 | Step 3 prints the copy line, and step 4 restores from `~/birka.dump`. The copy is again `-rw-------` and the only plaintext copy. Main runs; Ганна owes 1 500, the 200 lost with the old server. |
| After the restore | Collected; `rm ~/birka.dump` | Nothing plaintext in `backups/` or in what was collected. No `birka.dump` anywhere. |

## Not rehearsed

- **The `ssh` hop.** It is one machine here; the command's remote half
  ran on the server's shell, fed the file as `ssh` feeds it.
- **The first `# here`'s queries** (erasures and access changed since the
  night). Nothing had changed, and they were rehearsed on 2026-12-06
  ([report](restore-deeper-rehearsal-2026-12-06-report.md)).
- **On a server** of its own: release checklist row 20.

## One more thing seen

The rehearsals' compose override made before 2026-12-14 isolates a
`default` network that the server's compose file no longer uses: under it,
`edge` and `data` reach the internet. This run's override makes both
internal. Hardening pass 3 (its own PR, 2026-12-15) gives `edge` a fixed
subnet: once it is in, two copies of the stack cannot run side by side on
one Docker unless one of them is given another `BIRKA_EDGE_SUBNET`.

## CI

Only documents changed, plus the script beside its evidence: no code,
script or test of the app.
