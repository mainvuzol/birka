# The 5 000-answer approval on PostgreSQL 17 — 2026-12-15

The approval of the shops' existing stock (ADR-0014 §10) was measured on
the laptop's PostgreSQL 16 alone, at most 9.87 s against the 10 s rule
(2026-10-09, [evidence](../2026-10-09-json-import-approval-by-size/README.md)).
The server runs PostgreSQL 17. The method is that folder's
`measure_by_size.py`, unchanged; main at `5e425f2`. Each run is on a fresh
database, migrated first, and approves three lists of 5 000 answers.

| Folder | Where the app ran | Where PostgreSQL ran | Slowest approval |
|---|---|---|---|
| `pg16-stated/` | This Mac | The laptop's 16.2 (the unit cluster) | **8.43 s**, PASS |
| `pg17-stated/` | This Mac | 17.11, the server's pinned image, in Docker on two CPUs, reached through Docker's port forward | 21.62 s, FAIL |
| `pg17-by-size/` | the same | the same | 21.31 s, FAIL |
| `docker-pg17-stated/` | **A container of the server's `ops` image, on the same Docker network and the same two CPUs, under the API's memory limit** | the same | **8.12 s**, PASS |
| `docker-pg17-by-size/` | the same | the same | **8.53 s**, PASS |

`stated` is the 2026-10-08 method (every answer as stated), `by-size` is
every answer by size, its re-check reading every line.

**Why the two readings of 17 differ.** On a server the API reaches
PostgreSQL over the compose network. A Mac's process reaches Docker through
a port forward. `round-trips.txt` times 5 000 `SELECT 1` each way:
0.185 ms a round trip from this Mac, 0.038 ms from a container. An
approval sends 35 048 statements, so the forward adds about 5 s when idle.
The rest of the 13 s difference is not separated: the forward under the
approval's load may cost more than when idle. The container's run is the
one shaped like a server, and it is faster although the app shares the
database's two CPUs there.

- `run.sh`: the three runs from this Mac (PostgreSQL 17 both ways, then 16).
- `run-in-docker.sh`: the round trips, then the two runs from a container.
  The `ops` image holds no `httpx`, which the method calls the app through,
  so the runtime lends it `httpx` and `httpcore`, read-only.

Report: [known risks, «The JSON stock import»](../../../.ai/project-memory/known-risks.md#the-json-stock-import--2026-10-08).
