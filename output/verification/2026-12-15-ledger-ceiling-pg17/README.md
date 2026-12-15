# The ledger's ceiling on PostgreSQL 17 — 2026-12-15

The approval of the shops' existing stock reads every allocation's
reservation in one statement (`inventory.repository.reserved_quantities`, a
row-value `IN` of one (location, variant, size) tuple per key);
`available_quantities` is built the same way. PostgreSQL 16 refused it as
too complex (`stack depth limit exceeded`) above about 6 500 keys: bisected
on 2026-10-08, it took 6 523 tuples and refused 6 562
([evidence](../2026-10-08-json-import-approval/README.md)). That is why a
list stops at 5 000 answers. The server runs PostgreSQL 17, where this was
not read. Main's code for these paths (the working tree of
`security/hardening-4-1215` touches neither `inventory` nor `snapshots`).

| File | What |
|---|---|
| `read_ceiling.py` | For each read, the largest number of random keys taken and the smallest refused, by bisection between 1 000 and 10 900 (asyncpg sends at most 32 767 parameters, three a key), each side read again. On a migrated, empty database: the refusal is the statement's, whatever the rows. |
| `bisect-pg17.txt` | The server's pinned image (`postgres:17-alpine@sha256:b0f9…`, compose's), in Docker under the database's compose memory limit, twice. |
| `bisect-pg16.txt` | The laptop's 16.2 (the unit cluster), the same hour. |
| `approve_around.py`, `approvals-pg17/run.txt` | Two approvals on 17 through the app, by the 2026-10-08 method (`scripts/measure_opening_approval.py`; one run a size, its caps raised): 7 200 and 7 300 answers, each its own stock key. Every reservation and availability read is counted with the server's words where refused. The app ran on this Mac and reached the database through Docker's port forward, so the seconds are not a timing reading ([why](../2026-12-15-approval-pg17/README.md)). |
| `run.sh` | All of it: `run.sh 7200 7300`. |
| `run-log.txt` | Its output. |

## Readings

| PostgreSQL | `max_stack_depth` | Takes | Refuses |
|---|---|---|---|
| 17.11, the server's image | 2MB | **7 274 keys** | 7 275 |
| 16.2, the laptop | 2MB | 6 547 keys | 6 548 |

Both reads have the same limit, and each boundary held when read again (17
twice over). 16.2's falls inside 2026-10-08's bracket (6 523 taken, 6 562
refused): the method reads what that one read.

Through the app on 17:

- **7 200 answers: approved.** `reserved_quantities` read all 7 200 keys.
- **7 300 answers: refused**, HTTP 500 `INTERNAL_ERROR`, by
  `reserved_quantities(7300 keys)`: `stack depth limit exceeded`. No
  statement before it failed.

So on the server's PostgreSQL the approval's ceiling is 7 274 answers, about
11 % above 16's. The 5 000 limit is 31 % under it (23 % on 16). Raising the
limit past it still needs that read batched, or `= ANY(array)`, in
`inventory` first (ADR-0014 §10). The ceiling is a stack size, not a speed:
a server with more CPUs does not move it; `max_stack_depth` would, within
the operating system's stack limit, and compose sets neither.
