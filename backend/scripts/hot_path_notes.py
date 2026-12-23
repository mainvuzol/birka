"""What CI says about the hot path's figures beside failing on a budget.

Every case is gated in CI since 2026-12-23, six sellers at once included:
`measure_hot_path` fails on a p95 over its budget. GitHub's machine is shared,
though, and from run to run its speed differs twofold and more, so a queue
between sellers can hide inside the budget on a fast one. What such a machine
does not move is how many times longer six sellers wait than one, by their
medians: in 48 green runs (read 2026-12-22) no case went more than 8 % over
its usual. So a warning is for a case whose six sellers wait `UNUSUAL` times
longer than usual against one, which is what a lock or a queue does.

A run with `BIRKA_PERF_GATE=one-seller` fails on one seller's cases alone; of
the rest, a p95 over twice its budget is a warning here, and one merely over
it a line in the run's summary.

Usage: python -m scripts.hot_path_notes <measure_hot_path's output>
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

READ = "GET /catalog/stock-options"
SALE = "POST /sales · 1 line"

#: Each six-seller case: the one-seller case beside it, and how many times
#: longer its median usually is (the median of 48 green CI runs, 2026-12-15
#: to 2026-12-22; hot-path-budget-report.md). When a change is meant to move
#: one, read it again from the next runs' `hot-path` artifacts.
USUAL: dict[str, tuple[str, float]] = {
    f"{READ} (6 sellers)": (READ, 3.4),
    f"{SALE} (6 sellers)": (SALE, 4.0),
    "POST /sales · 4 lines (6 sellers)": (SALE, 5.9),
    "POST /sales · same coat, 6 sellers": (SALE, 4.6),
    "POST /sales · paid in parts (6 sellers)": ("POST /sales · paid in parts", 4.0),
    f"{READ} · search (6 sellers)": (f"{READ} · search", 4.1),
    f"{READ} · every warehouse (6 sellers)": (f"{READ} · every warehouse", 3.9),
}
UNUSUAL = 1.25
FAR_OVER = 2.0

Row = dict[str, Any]


def rows_in(output: str) -> list[Row]:
    """The harness ends with its rows, one JSON list."""
    at = output.rfind("\n[\n")
    if at < 0:
        return []
    try:
        rows, _ = json.JSONDecoder().raw_decode(output, at + 1)
    except ValueError:
        return []
    return rows if all(isinstance(row, dict) for row in rows) else []


def unusual(rows: list[Row]) -> list[str]:
    by_case = {row["case"]: row for row in rows}
    said = []
    for row in rows:
        if row["concurrency"] == 1:
            continue
        if not row["gated"] and row["budget"] and row["p95"] > FAR_OVER * row["budget"]:
            said.append(
                f"{row['case']}: p95 {row['p95']:.1f} ms, "
                f"over twice its {row['budget']:.0f} ms budget"
            )
        beside, usual = USUAL.get(row["case"], ("", 0.0))
        if beside not in by_case:
            said.append(f"{row['case']}: nothing to compare it with (scripts/hot_path_notes.py)")
            continue
        times = row["p50"] / by_case[beside]["p50"]
        if times > UNUSUAL * usual:
            said.append(
                f"{row['case']}: its median is {times:.1f} times one seller's, "
                f"usually {usual:.1f}: do sellers wait for each other?"
            )
    return said


def over_budget(rows: list[Row]) -> list[str]:
    return [
        f"{row['case']}: p95 {row['p95']:.1f} ms, over its {row['budget']:.0f} ms budget"
        for row in rows
        if row["verdict"] == "FAIL" and not row["gated"]
    ]


def main(figures: Path) -> None:
    output = figures.read_text(encoding="utf-8", errors="replace") if figures.exists() else ""
    rows = rows_in(output)
    if not rows:
        print("no figures to read")
        return
    warned, slow = unusual(rows), over_budget(rows)
    for line in warned:
        escaped = line.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
        print(f"::warning title=Hot path unusual::{escaped}")
    print(f"{len(warned)} unusual; {len(slow)} case(s) over budget and not gated")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if not summary:
        return
    with open(summary, "a", encoding="utf-8") as out:
        if warned:
            out.write("### Hot path: unusual\n\n" + "".join(f"- {line}\n" for line in warned))
        if slow:
            out.write(
                "### Hot path: over budget on this machine, not gated\n\n"
                + "".join(f"- {line}\n" for line in slow)
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
