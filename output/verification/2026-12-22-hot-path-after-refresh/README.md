# The hot path's release reading after the refresh — 2026-12-22

PR #324 moved the server's libraries and images: FastAPI 0.142.2 → 0.168.1,
Starlette, pydantic, uvicorn, uvloop, asyncpg 0.31 → 0.32, Python 3.12.14 →
3.12.16, PostgreSQL 17.11 → 17.12, Caddy 2.11.6 → 2.11.9. `POST /sales` and
the stock read did not change. The release reading was last taken on
2026-12-15, before all of it.

Report: [hot path report, update of 2026-12-22](../../../.ai/project-memory/hot-path-budget-report.md#update--2026-12-22-after-the-libraries-and-images-moved).

| Files | What |
|---|---|
| `before-{1,2,3}.txt` | Main before the refresh (`ae19a2e`) on the server's own stack: `infra/docker-compose.yml`'s Caddy, API and PostgreSQL from a clone of that commit, its own images and lock, pinned to two of Docker's CPUs, every case gated, a fresh database each run. |
| `now-{1,2,3}.txt` | Main after it (`3d4f0ee`), the same way. |
| `*.stack`, `*.stats`, `*.up` | The containers and their limits; CPU and memory every ~2 s; the stack coming up. |
| `stand/`, `series.sh`, `table.py` | 2026-12-15's stand, unchanged; the order the six runs were taken in (before, now, now, before, before, now); the figures of the report, read from the runs. |

Every case passed in every run, all six.

- The harness ran on the laptop's host with one set of libraries for both
  sides (the refreshed ones), so what differs is the server alone.
- `ops`, which only migrates the empty database here, ran from an image built
  twelve days earlier, for both sides. The schema is the same, `0041`.
- The laptop was on its battery, low-power mode off.
