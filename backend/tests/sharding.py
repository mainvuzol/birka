"""Split the collected tests into parts by file, for CI's parallel jobs.

`pytest --shard I/N` keeps the tests of the files that fall to part I of N and
deselects the rest. A file is never split: its module fixtures and the order
of its tests stay as they are. Every part reads the same weights
(`durations.json`: seconds per file, measured on CI's runner) and hands files
out by the same rule — the heaviest file first, to the lightest part so far, a
tie to the lower part — so the N parts of one commit run every collected test
exactly once, whatever else the command line selects (`-m integration`).

A file with no weight yet (a new one) weighs what the weighed files take per
test, times its tests; with no weights at all, each test weighs the same.

Refresh the weights from a run that wrote JUnit XML (CI keeps one per part):

    python -m tests.sharding junit-1.xml junit-2.xml … > tests/durations.json
"""

from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import pytest

DURATIONS = Path(__file__).with_name("durations.json")
ROOT = Path(__file__).resolve().parent.parent
SUMMARY = pytest.StashKey[str]()


def parse(value: str) -> tuple[int, int]:
    try:
        current, total = (int(part) for part in value.split("/"))
    except ValueError:
        raise pytest.UsageError(f"--shard takes I/N, such as 2/3, not {value!r}") from None
    if not 1 <= current <= total:
        raise pytest.UsageError(f"--shard {value}: I must be from 1 to N")
    return current, total


def assign(counts: dict[str, int], weights: dict[str, float], total: int) -> dict[str, int]:
    """The part (0-based) each file falls to."""
    weighed = [name for name in counts if name in weights]
    per_test = (
        sum(weights[name] for name in weighed) / sum(counts[name] for name in weighed)
        if weighed
        else 1.0
    )
    weight = {name: weights.get(name, per_test * counts[name]) for name in counts}
    loads = [0.0] * total
    parts: dict[str, int] = {}
    for name in sorted(counts, key=lambda name: (-weight[name], name)):
        part = min(range(total), key=lambda index: (loads[index], index))
        parts[name] = part
        loads[part] += weight[name]
    return parts


def file_of(item: pytest.Item) -> str:
    return item.nodeid.split("::", 1)[0]


def keep_shard(config: pytest.Config, items: list[pytest.Item]) -> None:
    value = config.getoption("shard")
    if not value:
        return
    current, total = parse(value)
    weights = json.loads(DURATIONS.read_text()) if DURATIONS.exists() else {}
    counts = Counter(file_of(item) for item in items)
    parts = assign(counts, weights, total)
    kept = [item for item in items if parts[file_of(item)] == current - 1]
    dropped = [item for item in items if parts[file_of(item)] != current - 1]
    if dropped:
        config.hook.pytest_deselected(items=dropped)
    items[:] = kept
    files = sum(1 for part in parts.values() if part == current - 1)
    config.stash[SUMMARY] = (
        f"shard {current}/{total}: {files} of {len(parts)} files, {len(kept)} tests"
    )


def summary(config: pytest.Config) -> str | None:
    return config.stash.get(SUMMARY, None)


def durations(reports: list[Path]) -> dict[str, float]:
    """Seconds per test file, summed from JUnit XML (xunit2's classname)."""
    seconds: dict[str, float] = {}
    for report in reports:
        # CI's own reports, of this repository's own tests.
        for case in ET.parse(report).getroot().iter("testcase"):  # noqa: S314
            parts = case.get("classname", "").split(".")
            while parts and not (ROOT / Path(*parts).with_suffix(".py")).exists():
                parts.pop()
            if not parts:
                continue
            name = Path(*parts).with_suffix(".py").as_posix()
            seconds[name] = seconds.get(name, 0.0) + float(case.get("time", "0"))
    return {name: round(seconds[name], 1) for name in sorted(seconds)}


if __name__ == "__main__":
    json.dump(durations([Path(arg) for arg in sys.argv[1:]]), sys.stdout, indent=1)
    sys.stdout.write("\n")
