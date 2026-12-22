# Why CI's six sellers are slow, and what it warns of — 2026-12-22

The figures behind [the report](../../../.ai/project-memory/hot-path-budget-report.md#update--2026-12-22-what-ci-warns-of).

## 48 green CI runs, 2026-12-15 to 2026-12-22

Read from their `hot-path` artifacts. «Times one seller's» is a six-seller case's median over the median of the one-seller case beside it in the same run (`backend/scripts/hot_path_notes.py`).

| Case, 6 sellers | p95, ms: least, middle, most | Over budget | Times one seller's, medians: least, middle, most | Most over the middle | Warned above |
|---|---|---|---|---|---|
| GET /catalog/stock-options (6 sellers) | 98, 278, 359 | 17 | 3.09, 3.38, 3.64 | +8 % | 4.25 |
| POST /sales · 1 line (6 sellers) | 134, 195, 308 | 0 | 3.67, 3.97, 4.21 | +6 % | 5.00 |
| POST /sales · 4 lines (6 sellers) | 196, 303, 461 | 0 | 5.39, 5.88, 6.29 | +7 % | 7.38 |
| POST /sales · same coat, 6 sellers | 129, 250, 756 | 2 | 4.33, 4.62, 4.99 | +8 % | 5.75 |
| POST /sales · paid in parts (6 sellers) | 156, 258, 444 | 0 | 3.68, 3.97, 4.27 | +8 % | 5.00 |
| GET /catalog/stock-options · search (6 sellers) | 214, 328, 426 | 33 | 2.65, 4.07, 4.25 | +5 % | 5.12 |
| GET /catalog/stock-options · every warehouse (6 sellers) | 219, 311, 391 | 28 | 3.54, 3.94, 4.20 | +7 % | 4.88 |

The old rule warned on 33 of the 48 runs, the new one on 0.

## The stand: the same commit, its connections kept two ways

`stand/series.sh`: `5a07375` on the server's own stack, two CPUs, a fresh database each run, in turns. 5 connections kept and 5 opened when needed, as the app has it, then all 10 kept. p95, three runs each, ms.

| Case | 5 kept + 5 | 10 kept |
|---|---|---|
| GET /catalog/stock-options | 13, 13, 13 | 13, 14, 13 |
| GET /catalog/stock-options (6 sellers) | 87, 79, 95 | 60, 73, 59 |
| POST /sales · 1 line | 13, 14, 14 | 14, 14, 14 |
| POST /sales · 1 line (6 sellers) | 66, 65, 67 | 65, 64, 66 |
| POST /sales · 4 lines (6 sellers) | 94, 98, 103 | 97, 102, 98 |
| POST /sales · same coat, 6 sellers | 106, 75, 105 | 69, 95, 101 |
| POST /sales · paid in parts | 14, 15, 16 | 16, 16, 16 |
| POST /sales · paid in parts (6 sellers) | 80, 77, 77 | 78, 76, 79 |
| GET /catalog/stock-options · search | 22, 24, 27 | 23, 22, 23 |
| GET /catalog/stock-options · search (6 sellers) | 118, 125, 118 | 125, 126, 118 |
| GET /catalog/stock-options · every warehouse | 27, 29, 27 | 27, 27, 28 |
| GET /catalog/stock-options · every warehouse (6 sellers) | 118, 118, 119 | 114, 130, 116 |

## Two trials on scratch copies, one run each

«Collector»: `gc.collect(); gc.freeze()` as the API starts. «Queue»: an `asyncio.Lock` round every request's database session, so sellers wait for each other. ms.

| Case | As it is (the first run above): p50, p95, p99 | Collector | Queue |
|---|---|---|---|
| GET /catalog/stock-options | 11, 13, 15 | 12, 14, 16 | 12, 13, 16 |
| GET /catalog/stock-options (6 sellers) | 39, 87, 106 | 39, 56, 97 | 64, 75, 118 |
| POST /sales · 1 line | 11, 13, 14 | 12, 14, 16 | 12, 14, 14 |
| POST /sales · 1 line (6 sellers) | 43, 66, 100 | 41, 63, 71 | 60, 70, 74 |
| POST /sales · 4 lines (6 sellers) | 60, 94, 135 | 60, 96, 102 | 88, 103, 153 |
| POST /sales · same coat, 6 sellers | 46, 106, 123 | 47, 69, 99 | 59, 65, 69 |
| POST /sales · paid in parts | 13, 14, 16 | 14, 16, 18 | 14, 15, 16 |
| POST /sales · paid in parts (6 sellers) | 49, 80, 119 | 49, 75, 85 | 75, 97, 161 |
| GET /catalog/stock-options · search | 19, 22, 74 | 19, 23, 29 | 19, 23, 79 |
| GET /catalog/stock-options · search (6 sellers) | 50, 118, 135 | 52, 77, 112 | 86, 145, 159 |
| GET /catalog/stock-options · every warehouse | 14, 27, 75 | 14, 27, 32 | 13, 26, 87 |
| GET /catalog/stock-options · every warehouse (6 sellers) | 53, 118, 136 | 49, 91, 104 | 90, 107, 149 |

What CI would warn of, with the queue (every p95 inside its budget):

- GET /catalog/stock-options (6 sellers): its median is 5.3 times one seller's, usually 3.4: do sellers wait for each other?
- POST /sales · 1 line (6 sellers): its median is 5.1 times one seller's, usually 4.0: do sellers wait for each other?
- POST /sales · 4 lines (6 sellers): its median is 7.5 times one seller's, usually 5.9: do sellers wait for each other?
- POST /sales · paid in parts (6 sellers): its median is 5.5 times one seller's, usually 4.0: do sellers wait for each other?
- GET /catalog/stock-options · every warehouse (6 sellers): its median is 6.8 times one seller's, usually 3.9: do sellers wait for each other?

## The slow requests come six at a time

`stand/probe.sh`: each read twice in a row on the stand as it is; the places of the requests that took over 1.7 times the median.

```
GET /catalog/stock-options | pass 1 | p50 12.6 | p95 32.2 | over 1.7 × p50: 14 of 200, at [37, 115, 116, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 129]
GET /catalog/stock-options | pass 2 | p50 12.3 | p95 13.5 | over 1.7 × p50: 1 of 200, at [52]
GET /catalog/stock-options (6 sellers) | pass 1 | p50 39.0 | p95 87.7 | over 1.7 × p50: 25 of 300, at [5, 14, 16, 31, 32, 34, 82, 84, 85, 86, 87, 88, 182, 183, 184, 185, 186, 187, 215, 289, 290, 291, 293, 294, 295]
GET /catalog/stock-options (6 sellers) | pass 2 | p50 38.5 | p95 95.8 | over 1.7 × p50: 20 of 300, at [3, 94, 98, 99, 100, 101, 102, 161, 197, 198, 199, 200, 201, 202, 292, 293, 294, 295, 296, 297]
GET /catalog/stock-options · search | pass 1 | p50 19.0 | p95 22.6 | over 1.7 × p50: 2 of 200, at [68, 180]
GET /catalog/stock-options · search | pass 2 | p50 18.6 | p95 21.7 | over 1.7 × p50: 2 of 200, at [84, 194]
GET /catalog/stock-options · search (6 sellers) | pass 1 | p50 49.5 | p95 121.8 | over 1.7 × p50: 45 of 300, at [4, 5, 16, 18, 19, 20, 21, 22, 52, 54, 56, 57, 58, 59, 89, 101, 102, 103, 104, 105, 106, 144, 146, 147, 148, 149, 150, 188, 190, 191, 192, 193, 194, 236, 238, 239, 240, 241, 242, 282]
GET /catalog/stock-options · search (6 sellers) | pass 2 | p50 51.2 | p95 124.6 | over 1.7 × p50: 37 of 300, at [2, 26, 27, 28, 29, 30, 31, 68, 69, 70, 71, 72, 73, 110, 112, 114, 115, 116, 117, 162, 164, 165, 166, 167, 168, 212, 214, 216, 217, 218, 219, 263, 264, 265, 266, 267, 268]
GET /catalog/stock-options · every warehouse | pass 1 | p50 13.9 | p95 15.8 | over 1.7 × p50: 2 of 200, at [20, 151]
GET /catalog/stock-options · every warehouse | pass 2 | p50 13.4 | p95 15.5 | over 1.7 × p50: 1 of 200, at [82]
GET /catalog/stock-options · every warehouse (6 sellers) | pass 1 | p50 41.3 | p95 108.1 | over 1.7 × p50: 33 of 300, at [2, 35, 36, 38, 39, 40, 41, 98, 99, 101, 102, 103, 104, 155, 156, 157, 158, 159, 160, 188, 213, 214, 215, 216, 217, 218, 268, 269, 270, 271, 272, 273, 281]
GET /catalog/stock-options · every warehouse (6 sellers) | pass 2 | p50 42.2 | p95 110.8 | over 1.7 × p50: 34 of 300, at [2, 23, 24, 25, 26, 27, 28, 40, 77, 78, 79, 80, 81, 82, 136, 137, 138, 139, 140, 141, 196, 200, 201, 202, 203, 204, 218, 232, 259, 260, 261, 262, 263, 264]
```
