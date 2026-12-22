# What the API loads at its start, set aside from the garbage collector — 2026-12-22

The figures behind [the report](../../../.ai/project-memory/hot-path-budget-report.md#update--2026-12-22-the-short-freezes-gone).

`series.sh`: `5427c94` as it is, then the same with the changed `backend/app/main.py`, on the server's own stack in Docker, two CPUs, a fresh database each run, in turns (before, now, now, before, before, now). One machine, one evening. Every case passed its budget in all six runs.

The six runs' rows are in `readings.json`.

## p50, ms

| Case | Before | Now | |
|---|---|---|---|
| GET /catalog/stock-options | 13, 12, 13 | 13, 12, 13 |  |
| GET /catalog/stock-options (6 sellers) | 41, 41, 40 | 39, 41, 39 |  |
| POST /sales · 1 line | 13, 12, 12 | 12, 12, 12 |  |
| POST /sales · 1 line (6 sellers) | 46, 42, 42 | 44, 43, 42 |  |
| POST /sales · 4 lines (6 sellers) | 64, 64, 61 | 62, 62, 65 |  |
| POST /sales · same coat, 6 sellers | 49, 50, 47 | 46, 48, 49 |  |
| POST /sales · paid in parts | 14, 14, 15 | 14, 14, 15 |  |
| POST /sales · paid in parts (6 sellers) | 48, 49, 50 | 54, 51, 50 |  |
| GET /catalog/stock-options · search | 19, 20, 19 | 20, 20, 19 |  |
| GET /catalog/stock-options · search (6 sellers) | 51, 50, 52 | 50, 55, 52 |  |
| GET /catalog/stock-options · every warehouse | 14, 14, 15 | 14, 14, 14 |  |
| GET /catalog/stock-options · every warehouse (6 sellers) | 48, 52, 49 | 49, 50, 49 |  |

## p95, ms

| Case | Before | Now | |
|---|---|---|---|
| GET /catalog/stock-options | 15, 13, 20 | 15, 14, 17 |  |
| GET /catalog/stock-options (6 sellers) | 92, 87, 94 | 54, 63, 54 | every reading lower |
| POST /sales · 1 line | 15, 14, 15 | 14, 15, 14 |  |
| POST /sales · 1 line (6 sellers) | 73, 66, 65 | 68, 67, 63 |  |
| POST /sales · 4 lines (6 sellers) | 95, 101, 97 | 90, 95, 95 | every reading lower |
| POST /sales · same coat, 6 sellers | 115, 108, 101 | 77, 78, 91 | every reading lower |
| POST /sales · paid in parts | 17, 16, 17 | 17, 16, 20 |  |
| POST /sales · paid in parts (6 sellers) | 77, 77, 81 | 82, 79, 75 |  |
| GET /catalog/stock-options · search | 22, 24, 23 | 23, 25, 24 |  |
| GET /catalog/stock-options · search (6 sellers) | 121, 123, 122 | 77, 87, 81 | every reading lower |
| GET /catalog/stock-options · every warehouse | 27, 27, 28 | 28, 27, 27 |  |
| GET /catalog/stock-options · every warehouse (6 sellers) | 123, 131, 111 | 84, 84, 87 | every reading lower |

## p99, ms

| Case | Before | Now | |
|---|---|---|---|
| GET /catalog/stock-options | 16, 15, 48 | 18, 20, 27 |  |
| GET /catalog/stock-options (6 sellers) | 111, 105, 107 | 66, 99, 63 | every reading lower |
| POST /sales · 1 line | 16, 15, 16 | 16, 17, 17 | every reading higher |
| POST /sales · 1 line (6 sellers) | 121, 120, 109 | 97, 74, 71 | every reading lower |
| POST /sales · 4 lines (6 sellers) | 129, 128, 138 | 106, 104, 108 | every reading lower |
| POST /sales · same coat, 6 sellers | 135, 118, 115 | 105, 98, 111 | every reading lower |
| POST /sales · paid in parts | 20, 18, 19 | 18, 21, 23 |  |
| POST /sales · paid in parts (6 sellers) | 131, 123, 121 | 111, 92, 86 | every reading lower |
| GET /catalog/stock-options · search | 24, 26, 33 | 31, 31, 29 |  |
| GET /catalog/stock-options · search (6 sellers) | 129, 140, 146 | 89, 109, 115 | every reading lower |
| GET /catalog/stock-options · every warehouse | 79, 80, 40 | 34, 33, 29 | every reading lower |
| GET /catalog/stock-options · every warehouse (6 sellers) | 178, 172, 149 | 104, 135, 106 | every reading lower |

## The slowest request, ms

| Case | Before | Now | |
|---|---|---|---|
| GET /catalog/stock-options | 50, 47, 59 | 48, 28, 40 |  |
| GET /catalog/stock-options (6 sellers) | 138, 157, 151 | 104, 116, 107 | every reading lower |
| POST /sales · 1 line | 16, 15, 19 | 17, 17, 18 |  |
| POST /sales · 1 line (6 sellers) | 144, 123, 115 | 107, 123, 119 |  |
| POST /sales · 4 lines (6 sellers) | 144, 179, 138 | 135, 153, 144 |  |
| POST /sales · same coat, 6 sellers | 135, 122, 126 | 106, 98, 123 |  |
| POST /sales · paid in parts | 20, 18, 19 | 19, 22, 24 |  |
| POST /sales · paid in parts (6 sellers) | 134, 139, 140 | 135, 145, 142 |  |
| GET /catalog/stock-options · search | 82, 82, 82 | 31, 44, 29 | every reading lower |
| GET /catalog/stock-options · search (6 sellers) | 140, 180, 201 | 137, 130, 138 | every reading lower |
| GET /catalog/stock-options · every warehouse | 94, 88, 92 | 35, 40, 32 | every reading lower |
| GET /catalog/stock-options · every warehouse (6 sellers) | 215, 188, 200 | 129, 178, 118 | every reading lower |

The API's memory at its most, MB: before 260, 238, 238; now 234, 235, 234 (its limit is 768).
