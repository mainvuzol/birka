# The till's stock read with 1 000 sizes — 2026-12-15

The security review's fix (#291, `062dc0d`) changed how
`GET /catalog/stock-options` orders sizes: one array of every size the
organization keeps, read per row by `array_position`, where it was a `CASE`
of one branch a size. The same fix let an organization keep at most 1 000
sizes (`catalog.service.SIZE_LIMIT`). The hot path's release reading that
day ([evidence](../2026-12-15-hot-path-after-291/README.md)) had the
harness's six sizes only: with hundreds, neither order was measured.

| File | What |
|---|---|
| `with_sizes.py` | The harness, `scripts/measure_hot_path.py` unchanged, in an organization keeping 1 000 sizes: its six stocked, 994 more never stocked. `SIZES_PLACE=first`: the six are the harness's XS…XXL, letters, read first in receiving's order (`catalog.read.real_sizes`), ahead of numbers 1…994, as a catalogue reads. `last`: the six are numbers 995…1000, read behind 1…994, so every stocked row is ranked by the array's last places or the `CASE`'s last branches, the most either costs. The harness uses its size codes only to seed. |
| `reading.sh` | One reading, every case gated, as the 2026-12-15 A/B's `reading.sh`: a fresh database in the laptop's unit cluster (PostgreSQL 16.2), the API as `ci` on the host, no Caddy. |
| `ab.sh` | Main before #291 (`957ae10`) and main (`48f1f46`), each exported from git, read alternately: three times with the stocked sizes first, then three times last. |
| `{before-291,now}-{first,last}-{1,2,3}.txt` | The twelve readings. Each says `sizes kept: 1000` and where the six read. |
| `table.py` | The six stock-read cases across them. |

The API's access logs (`*.txt.api`, 24 MB together) were not kept.

**Every case passed in all twelve.** The stock read's six cases, median and
p95 in ms (each a range over three runs), against a 300 ms p95 budget each:

| Case | Before #291, first | Now, first | Before #291, last | Now, last |
|---|---|---|---|---|
| one seller | 21.9–22.1 / 69.1–71.4 | 14.2–14.6 / 17.2–18.6 | 25.8–28.3 / 70.9–74.7 | 16.7–20.2 / 17.8–21.7 |
| six sellers | 102.5–104.0 / 128.9–133.1 | 31.5–32.4 / 79.4–80.8 | 94.5–101.5 / 124.7–128.0 | 32.1–32.4 / 80.0–81.6 |
| search | 24.7–25.2 / 78.2–79.4 | 18.4–19.1 / 21.8–22.6 | 27.9–36.7 / 73.6–74.6 | 17.2–17.4 / 21.1–21.3 |
| search, six sellers | 110.9–112.3 / 140.0–144.8 | 34.9–38.7 / 96.6–104.0 | 112.5–114.8 / 147.4–157.5 | 37.1–38.0 / 98.9–101.9 |
| every warehouse | 23.4–24.2 / 78.6–81.2 | 12.4–16.3 / 20.5–25.1 | 31.4–35.3 / 71.0–79.2 | 20.4–20.7 / 22.9–23.4 |
| every warehouse, six sellers | 109.0–110.8 / 136.8–141.1 | 32.2–35.8 / 91.7–100.9 | 106.9–110.1 / 152.9–156.2 | 37.3–41.9 / 94.8–107.1 |

Compared by the middle of each three runs:

- **The array costs little at 1 000 sizes.** Main's worst p95 is 107.1 ms
  (every warehouse, six sellers, the six last), 2.8 times inside its budget.
  Against the six-size reading the same day
  (`../2026-12-15-hot-path-after-291/ab/now-{1,2,3}.txt`), 1 000 sizes add
  1–7 ms to one seller's median and 7–13 ms to six sellers'.
- **Where the sizes read barely moves it.** First or last, main's medians
  differ by −1.0 to +4.7 ms.
- **The `CASE` was the costlier order at this count.** Before #291 every
  case is slower than now: one seller's median by 7–19 ms, six sellers' by
  69–77 ms, p95 by 45–60 ms. A `CASE` of 1 000 branches sends 2 000
  parameters a request. It passed its budget too; it failed only past about
  16 000 sizes (asyncpg's 32 767 parameters), which #291 closed.

Not shown: as in the release reading, this laptop's CPUs against a
hosting's vCPU, PostgreSQL 17, and Caddy. The server's own stack was not
read with 1 000 sizes.
