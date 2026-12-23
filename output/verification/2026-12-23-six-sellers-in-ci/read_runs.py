"""What six sellers saw in several CI runs: each case's p95 against its budget.

Usage, from backend/: python ../output/verification/2026-12-23-six-sellers-in-ci/read_runs.py <runs dir>
Each folder of the directory is one run's `hot-path` artifact.
"""

from __future__ import annotations

import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "backend"))
from scripts import hot_path_notes as notes  # noqa: E402

runs = {d.name: notes.rows_in((d / "hot-path.txt").read_text()) for d in sorted(Path(sys.argv[1]).iterdir()) if d.is_dir()}
print(f"{len(runs)} runs: {', '.join(runs)}\n")
print("| Case | Budget, ms | p95 of each run, ms | Median | Worst | Worst, of its budget |\n|---|---|---|---|---|---|")
for case in [row["case"] for row in next(iter(runs.values())) if row["budget"]]:
    rows = [next(row for row in run if row["case"] == case) for run in runs.values()]
    p95 = [row["p95"] for row in rows]
    budget = rows[0]["budget"]
    print(f"| {case} | {budget:.0f} | {', '.join(f'{v:.0f}' for v in p95)} | {median(p95):.0f} | {max(p95):.0f} | {max(p95) / budget:.0%} |")
print()
for name, rows in runs.items():
    print(f"{name}: {len(notes.over_budget(rows))} over budget, {len(notes.unusual(rows))} unusual")
