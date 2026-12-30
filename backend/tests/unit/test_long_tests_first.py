"""Long tests start first, so that no worker sits idle at the end of a parallel run."""

import pytest
from hypothesis import given
from hypothesis import strategies as st
from tests.conftest import long_first


def _shares(items: list[int], workers: int) -> list[list[int]]:
    """How pytest-xdist splits a run at its start."""
    shares, rest = [], list(items)
    for left in range(workers, 0, -1):
        size = len(rest) // left
        shares.append(rest[:size])
        rest = rest[size:]
    return shares


def test_each_worker_starts_with_the_longest_tests_left() -> None:
    order = long_first(list(range(12)), {(9,): 30.0, (3,): 60.0, (5,): 45.0}, workers=2)
    assert _shares(order, 2) == [[3, 9, 0, 1, 2, 4], [5, 6, 7, 8, 10, 11]]


def test_tests_that_share_a_setup_stay_with_one_worker() -> None:
    order = long_first(list(range(9)), {(4, 6, 7): 40.0, (8,): 50.0}, workers=3)
    assert _shares(order, 3)[1] == [4, 6, 7]


@pytest.mark.parametrize("workers", [0, 1])
def test_nothing_moves_without_parallel_workers(workers: int) -> None:
    assert long_first([1, 2, 3], {(3,): 9.0}, workers) == [1, 2, 3]


def test_nothing_moves_if_a_share_is_too_small() -> None:
    assert long_first([1, 2, 3, 4], {(2, 3, 4): 9.0}, 2) == [1, 2, 3, 4]


@given(
    count=st.integers(0, 60),
    workers=st.integers(0, 9),
    long=st.sets(st.integers(0, 59), max_size=20),
)
def test_every_test_still_runs_once(count: int, workers: int, long: set[int]) -> None:
    items = list(range(count))
    units = {(item,): float(item % 7) for item in long if item < count}
    assert sorted(long_first(items, units, workers)) == items
