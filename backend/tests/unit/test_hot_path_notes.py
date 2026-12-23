"""When CI warns about the speed, beside failing on a budget, and when it only says."""

from __future__ import annotations

import json
import re
import uuid
from pathlib import Path

import pytest
from scripts import hot_path_notes as notes
from scripts import measure_hot_path as harness

#: The medians and p95 of a green CI run (the middle of 48, 2026-12-22): three reads were
#: over their budget, as on most runs.
A_USUAL_RUN = {
    "GET /catalog/stock-options": (26.5, 30.0),
    "GET /catalog/stock-options (6 sellers)": (89.3, 312.0),
    "POST /sales · 1 line": (29.8, 36.5),
    "POST /sales · 1 line (6 sellers)": (120.9, 194.6),
    "POST /sales · 4 lines (6 sellers)": (179.2, 303.2),
    "POST /sales · same coat, 6 sellers": (142.2, 250.0),
    "POST /sales · paid in parts": (35.7, 43.3),
    "POST /sales · paid in parts (6 sellers)": (140.3, 257.8),
    "GET /catalog/stock-options · search": (25.3, 30.8),
    "GET /catalog/stock-options · search (6 sellers)": (95.8, 327.6),
    "GET /catalog/stock-options · every warehouse": (22.7, 27.7),
    "GET /catalog/stock-options · every warehouse (6 sellers)": (85.0, 311.2),
}


@pytest.fixture(autouse=True)
def _one_seller_gated(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(harness, "GATE", "one-seller")
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)


def a_run(slower: float = 1.0, **changed: tuple[float, float]) -> list[notes.Row]:
    """The harness's own rows: nine samples at the median, one at the p95."""
    figures = A_USUAL_RUN | changed
    return [
        harness.summarise(
            case, 6 if "6 sellers" in case else 1, [p50 * slower] * 9 + [p95 * slower]
        )
        for case, (p50, p95) in figures.items()
    ]


@pytest.mark.parametrize("slower", [0.7, 1.0, 1.4])
def test_a_slow_machine_is_no_warning(slower: float) -> None:
    assert notes.unusual(a_run(slower)) == []


def test_sellers_waiting_for_each_other_are_a_warning() -> None:
    """A queue in one case, on a fast machine: every case inside its budget."""
    queued = {"POST /sales · 1 line (6 sellers)": (29.8 * 5.5, 200.0)}
    rows = a_run(0.6, **queued)

    assert notes.over_budget(rows) == []
    assert notes.unusual(rows) == [
        "POST /sales · 1 line (6 sellers): its median is 5.5 times one seller's, "
        "usually 4.0: do sellers wait for each other?"
    ]


def test_a_p95_over_twice_its_budget_is_a_warning() -> None:
    case = "GET /catalog/stock-options (6 sellers)"
    assert notes.unusual(a_run(**{case: (89.3, 600.0)})) == []
    assert notes.unusual(a_run(**{case: (89.3, 600.1)})) == [
        f"{case}: p95 600.1 ms, over twice its 300 ms budget"
    ]


def test_a_queue_is_heard_where_every_case_is_gated_and_a_breach_is_the_gate_s(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """As CI runs since 2026-12-23: over its budget fails the run, not said twice."""
    monkeypatch.setattr(harness, "GATE", "all")
    queued = {"POST /sales · 1 line (6 sellers)": (29.8 * 5.5, 200.0)}
    assert [line.split(":")[0] for line in notes.unusual(a_run(0.6, **queued))] == [*queued]

    rows = a_run(**{"GET /catalog/stock-options (6 sellers)": (89.3, 900.0)})
    assert notes.unusual(rows) == [] and notes.over_budget(rows) == []


def test_what_one_seller_sees_is_the_gate_s_not_a_warning() -> None:
    rows = a_run(**{"POST /sales · 1 line": (29.8, 1200.0)})
    assert next(row for row in rows if row["p95"] == 1200.0)["gated"]
    assert notes.unusual(rows) == [] and "1 line:" not in "\n".join(notes.over_budget(rows))


def test_every_case_by_six_sellers_has_its_usual_beside_it() -> None:
    world = harness.World(1, uuid.uuid4(), uuid.uuid4(), [(uuid.uuid4(), uuid.uuid4())] * 10)
    sellers = {name: at_once for name, _, _, at_once in harness.cases(world, {})}

    assert set(notes.USUAL) == {name for name, at_once in sellers.items() if at_once == 6}
    assert {sellers[beside] for beside, _ in notes.USUAL.values()} == {1}


def test_a_case_nobody_gave_a_usual_says_so() -> None:
    new = harness.summarise("POST /sales · by moonlight (6 sellers)", 6, [1.0])
    assert notes.unusual([*a_run(), new]) == [
        "POST /sales · by moonlight (6 sellers): "
        "nothing to compare it with (scripts/hot_path_notes.py)"
    ]


def test_the_run_prints_its_warnings_and_its_summary_lists_what_is_over(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    figures, summary = tmp_path / "hot-path.txt", tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    head = "gate: one-seller; 4 CPUs\n[not the figures]\n\n"

    figures.write_text(head + json.dumps(a_run(), indent=2) + "\n")
    notes.main(figures)
    assert "::warning" not in capsys.readouterr().out
    said = summary.read_text()
    assert "unusual" not in said and len(re.findall(r"^- ", said, re.M)) == 3
    assert "- GET /catalog/stock-options (6 sellers): p95 312.0 ms, over its 300 ms budget" in said

    case = "GET /catalog/stock-options (6 sellers)"
    figures.write_text(head + json.dumps(a_run(**{case: (200.0, 312.0)}), indent=2) + "\n")
    notes.main(figures)
    out = capsys.readouterr().out
    assert out.startswith(f"::warning title=Hot path unusual::{case}: its median is 7.5")
    assert "### Hot path: unusual" in summary.read_text()


@pytest.mark.parametrize("output", [None, "", "Traceback\n", "gate: all\n\n[\n  {\n"])
def test_a_run_without_figures_says_so_and_fails_nothing(
    tmp_path: Path, output: str | None, capsys: pytest.CaptureFixture[str]
) -> None:
    figures = tmp_path / "hot-path.txt"
    if output is not None:
        figures.write_text(output)
    notes.main(figures)
    assert capsys.readouterr().out == "no figures to read\n"
