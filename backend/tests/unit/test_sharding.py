"""CI's parallel backend jobs share the test files out by tests/sharding.py."""

from __future__ import annotations

import pytest

from tests.sharding import assign, parse

COUNTS = {
    f"tests/integration/test_{name}.py": count
    for name, count in zip("abcdefg", [5, 3, 8, 1, 2, 9, 4], strict=True)
}


@pytest.mark.parametrize("total", [1, 2, 3, 4, 7, 9])
def test_every_file_falls_to_exactly_one_part(total: int) -> None:
    parts = assign(COUNTS, {}, total)
    assert set(parts) == set(COUNTS)
    assert all(0 <= part < total for part in parts.values())


def test_the_heaviest_file_goes_first_to_the_lightest_part() -> None:
    weights = {
        "tests/integration/test_a.py": 100.0,
        "tests/integration/test_b.py": 60.0,
        "tests/integration/test_c.py": 50.0,
        "tests/integration/test_d.py": 10.0,
    }
    counts = dict.fromkeys(weights, 1)
    parts = assign(counts, weights, 2)
    assert parts == {
        "tests/integration/test_a.py": 0,
        "tests/integration/test_b.py": 1,
        "tests/integration/test_c.py": 1,
        "tests/integration/test_d.py": 0,
    }


def test_a_new_file_weighs_what_the_weighed_ones_take_per_test() -> None:
    weights = {"tests/integration/test_a.py": 50.0, "tests/integration/test_b.py": 50.0}
    counts = {
        "tests/integration/test_a.py": 5,
        "tests/integration/test_b.py": 5,
        "tests/integration/test_new.py": 20,
    }
    parts = assign(counts, weights, 2)
    # 20 tests at 10 s each outweigh both others together: alone in its part.
    assert parts["tests/integration/test_new.py"] != parts["tests/integration/test_a.py"]
    assert parts["tests/integration/test_a.py"] == parts["tests/integration/test_b.py"]


def test_the_same_files_and_weights_always_split_the_same_way() -> None:
    assert assign(COUNTS, {}, 3) == assign(dict(reversed(COUNTS.items())), {}, 3)


@pytest.mark.parametrize("value", ["0/3", "4/3", "2", "a/b", "1/0"])
def test_a_part_that_is_not_one_of_n_is_refused(value: str) -> None:
    with pytest.raises(pytest.UsageError):
        parse(value)
