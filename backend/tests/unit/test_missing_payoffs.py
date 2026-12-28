import math

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.cross_sectional.missing_payoffs import (
    active_return_range,
    decided_without_missing,
    tolerable_missing_weight,
)


def _equal(names: list[str]) -> dict[str, float]:
    return dict.fromkeys(names, 1.0 / len(names))


def test_one_lost_payoff_in_thirty_erases_a_two_point_lead() -> None:
    names = [f"S{i}" for i in range(30)]
    known = dict.fromkeys(names[1:], 0.10)
    low, _ = active_return_range(_equal(names), {"INDEX": 1.0}, known | {"INDEX": 0.08}, most=1.0)
    assert low == pytest.approx(0.063333 - 0.08, abs=1e-6)


def test_a_missing_name_held_equally_by_both_sides_changes_nothing() -> None:
    weights = {"A": 0.5, "GONE": 0.5}
    low, high = active_return_range(weights, weights, {"A": 0.1}, most=5.0)
    assert (low, high) == (0.0, 0.0)


def test_a_missing_name_only_in_the_benchmark_hurts_when_it_rises() -> None:
    low, high = active_return_range({"A": 1.0}, {"A": 0.9, "GONE": 0.1}, {"A": 0.0}, most=2.0)
    assert low == pytest.approx(-0.2)
    assert high == pytest.approx(0.1)


def test_unknown_upside_in_the_benchmark_is_never_decided() -> None:
    book, bench, known = {"A": 1.0}, {"B": 0.9, "GONE": 0.1}, {"A": 0.2, "B": 0.0}
    assert active_return_range(book, bench, known)[0] == -math.inf
    assert not decided_without_missing(book, bench, known, hurdle=0.0)
    assert decided_without_missing(book, bench, known, hurdle=0.0, most=1.0)
    assert not decided_without_missing(book, bench, known, hurdle=0.0, most=3.0)


def test_unknown_upside_in_the_book_does_not_block_a_result() -> None:
    book, bench, known = {"A": 0.98, "GONE": 0.02}, {"INDEX": 1.0}, {"A": 0.1, "INDEX": 0.05}
    low, high = active_return_range(book, bench, known)
    assert low == pytest.approx(0.98 * 0.1 - 0.02 - 0.05)
    assert high == math.inf
    assert decided_without_missing(book, bench, known, hurdle=0.0)


def test_two_point_lead_is_gone_at_the_stated_missing_weight() -> None:
    assert tolerable_missing_weight(0.10, 0.08) == pytest.approx(0.0181818, abs=1e-6)


def test_no_weight_may_be_missing_when_there_is_no_lead() -> None:
    assert tolerable_missing_weight(0.08, 0.08) == 0.0
    assert tolerable_missing_weight(0.05, 0.08) == 0.0


def test_a_result_is_decided_only_if_the_worst_case_clears_the_hurdle() -> None:
    book, bench = {"A": 0.98, "GONE": 0.02}, {"INDEX": 1.0}
    known = {"A": 0.10, "INDEX": 0.05}
    assert decided_without_missing(book, bench, known, hurdle=0.0, most=1.0)
    assert not decided_without_missing(book, bench, known, hurdle=0.03, most=1.0)
    assert not decided_without_missing(book, bench, {"A": 0.07, "INDEX": 0.05}, 0.0, most=1.0)


@pytest.mark.parametrize(
    ("book", "bench", "known", "most"),
    [
        ({}, {"A": 1.0}, {"A": 0.1}, 1.0),
        ({"A": 0.9}, {"A": 1.0}, {"A": 0.1}, 1.0),
        ({"A": 1.5, "B": -0.5}, {"A": 1.0}, {"A": 0.1, "B": 0.1}, 1.0),
        ({"A": 1.0}, {"A": 1.0}, {"A": math.nan}, 1.0),
        ({"A": 1.0}, {"A": 1.0}, {"A": -1.1}, 1.0),
        ({"A": 1.0}, {"A": 1.0}, {"A": 0.1}, math.nan),
        ({"A": 1.0}, {"A": 1.0}, {"A": 0.1}, -0.5),
        ({"A": math.nan}, {"A": 1.0}, {"A": 0.1}, 1.0),
    ],
)
def test_impossible_inputs_are_refused(
    book: dict[str, float], bench: dict[str, float], known: dict[str, float], most: float
) -> None:
    with pytest.raises(ValueError):
        active_return_range(book, bench, known, most=most)


@pytest.mark.parametrize("bad", [math.nan, math.inf, -1.0, -1.5])
def test_tolerable_weight_refuses_impossible_returns(bad: float) -> None:
    with pytest.raises(ValueError):
        tolerable_missing_weight(bad, 0.0)
    with pytest.raises(ValueError):
        tolerable_missing_weight(0.1, bad)


def test_a_hurdle_must_be_finite() -> None:
    with pytest.raises(ValueError):
        decided_without_missing({"A": 1.0}, {"A": 1.0}, {"A": 0.0}, hurdle=math.nan, most=1.0)


_RETURNS = st.floats(-1.0, 3.0)


@given(
    returns=st.lists(_RETURNS, min_size=4, max_size=4),
    raw=st.lists(st.floats(0.01, 1.0), min_size=8, max_size=8),
    n_missing=st.integers(0, 4),
)
def test_the_true_result_always_lies_in_the_range(
    returns: list[float], raw: list[float], n_missing: int
) -> None:
    names = ["A", "B", "C", "D"]
    book = {n: w / sum(raw[:4]) for n, w in zip(names, raw[:4], strict=True)}
    bench = {n: w / sum(raw[4:]) for n, w in zip(names, raw[4:], strict=True)}
    truth = dict(zip(names, returns, strict=True))
    known = {n: truth[n] for n in names[n_missing:]}
    low, high = active_return_range(book, bench, known, most=3.0)
    active = sum((book[n] - bench[n]) * truth[n] for n in names)
    assert low - 1e-9 <= active <= high + 1e-9
    if n_missing == 0:
        assert low == high
