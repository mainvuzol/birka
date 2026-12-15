# The hot path's release reading after the review's fixes — 2026-12-15

Main at `5e425f2` (#293 merged). The security review's fixes (#291,
`062dc0d`) changed the till's stock read, `GET /catalog/stock-options`: the
order of sizes is now one array parameter (`array_position`), not a `CASE`
of one branch per size. #291 and #293 also made the sale's and the stock
read's request bodies refuse unknown fields. The release reading was last
taken on 2026-12-03, before both.

Report: [hot path report, update of 2026-12-15](../../../.ai/project-memory/hot-path-budget-report.md#update--2026-12-15-after-the-reviews-fixes).

| Files | What |
|---|---|
| `host-run-{1,2,3}.txt` | The laptop's host: PostgreSQL 16.2, the API as `ci`, no Caddy, every case gated (`BIRKA_PERF_GATE=all`), each on a fresh database. The API ran from the working tree, main plus one docstring. |
| `stack-run-{1,2,3}.txt` | The server's own stack (`infra/docker-compose.yml`: Caddy, the API's production image, PostgreSQL 17) from a clone of main, pinned to two of Docker's CPUs. `.stack` is the containers and their limits; `.stats` is CPU and memory every ~2 s; `.up` is the stack coming up. The stand is in `stand/`, a copy of 2026-12-03's whose session secret is made at random: since #293 the server refuses the repository's. |
| `ab/{before-291,now}-{1,2,3}.txt` | Main before #291 (`957ae10`) and main now (`5e425f2`), each from its own clone, read alternately on the laptop's host, as above. `ab/reading.sh` is the reading, given the backend to run. |

The API's access logs (`*.txt.api`, about 1 MB each) were not kept.

Every case passed in every run, in all twelve files.
