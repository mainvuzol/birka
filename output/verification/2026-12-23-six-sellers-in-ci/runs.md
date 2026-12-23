# Every run's p95, ms

10 runs: 51179017245, 51185545970, 51189024933, 51189594809, 51190100387, 51190605875, 51191113593, 51191673264, 51192153440, 51192634102

| Case | Budget, ms | p95 of each run, ms | Median | Worst | Worst, of its budget |
|---|---|---|---|---|---|
| GET /catalog/stock-options | 300 | 27, 25, 25, 30, 27, 20, 32, 25, 23, 32 | 26 | 32 | 11% |
| GET /catalog/stock-options (6 sellers) | 300 | 106, 96, 99, 108, 100, 81, 121, 97, 90, 119 | 99 | 121 | 40% |
| POST /sales · 1 line | 500 | 36, 28, 30, 36, 30, 24, 43, 29, 29, 34 | 30 | 43 | 9% |
| POST /sales · 1 line (6 sellers) | 500 | 188, 158, 167, 190, 170, 131, 253, 162, 145, 198 | 168 | 253 | 51% |
| POST /sales · 4 lines (6 sellers) | 500 | 283, 239, 244, 297, 258, 196, 346, 247, 209, 292 | 252 | 346 | 69% |
| POST /sales · same coat, 6 sellers | 500 | 160, 131, 133, 179, 141, 111, 304, 128, 242, 204 | 150 | 304 | 61% |
| POST /sales · paid in parts | 500 | 39, 34, 34, 41, 36, 28, 82, 33, 34, 41 | 35 | 82 | 16% |
| POST /sales · paid in parts (6 sellers) | 500 | 222, 191, 195, 224, 205, 157, 261, 195, 180, 234 | 200 | 261 | 52% |
| GET /catalog/stock-options · search | 300 | 27, 39, 25, 28, 26, 34, 31, 39, 38, 31 | 31 | 39 | 13% |
| GET /catalog/stock-options · search (6 sellers) | 300 | 129, 119, 122, 138, 118, 119, 144, 115, 141, 138 | 126 | 144 | 48% |
| GET /catalog/stock-options · every warehouse | 300 | 25, 22, 24, 27, 24, 38, 31, 23, 40, 29 | 26 | 40 | 13% |
| GET /catalog/stock-options · every warehouse (6 sellers) | 300 | 117, 100, 105, 126, 114, 114, 137, 104, 93, 124 | 114 | 137 | 46% |

51179017245: 0 over budget, 0 unusual
51185545970: 0 over budget, 0 unusual
51189024933: 0 over budget, 0 unusual
51189594809: 0 over budget, 0 unusual
51190100387: 0 over budget, 0 unusual
51190605875: 0 over budget, 0 unusual
51191113593: 0 over budget, 0 unusual
51191673264: 0 over budget, 0 unusual
51192153440: 0 over budget, 0 unusual
51192634102: 0 over budget, 0 unusual
