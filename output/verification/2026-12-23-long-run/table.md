# The long run, ten minutes a row

Each figure is the median of its minutes'. The last row of the table is the
minute read before the API was started again.

| Minutes | Requests | p50, ms | p95, ms | p99, ms | Sale p95, ms | Search p95, ms | API memory, MB | Files open |
|---|---|---|---|---|---|---|---|---|
| 1–10 | 36336 | 35 | 77 | 141 | 126 | 73 | 226–234 | 24 |
| 11–20 | 36292 | 20 | 61 | 110 | 87 | 54 | 227–233 | 25 |
| 21–30 | 36343 | 20 | 83 | 141 | 85 | 51 | 227–233 | 25 |
| 31–40 | 36313 | 13 | 79 | 105 | 39 | 26 | 227–233 | 25 |
| 41–50 | 36277 | 13 | 97 | 133 | 45 | 28 | 227–233 | 24 |
| 51–60 | 34385 | 14 | 132 | 186 | 54 | 31 | 231–233 | 24 |
| 61–61 | 3615 | 38 | 201 | 311 | 90 | 61 | 227–227 | 24 |

After the restart: p50 38.8, p95 170.7, p99 251.9 ms, memory 230.9 MB

The most memory at any moment: 239.3 MB of 768; the slowest request 764 ms
{"started": "00:31:42", "release": "d085b0d", "memory": {"anon_mb": 216.3, "file_mb": 0.0, "fds": 15, "threads": 6}}
{"night": 20, "took_s": 5}
{"night": 40, "took_s": 6}
{"at the end, a minute more": true}
{"the API started again": {"anon_mb": 216.9, "file_mb": 0.0, "fds": 15, "threads": 5}}
{"requests": 223170, "sales": 33657, "database": "199 MB", "refused or lost": {}}
{"api log: errors": 0, "lines": 216738}
