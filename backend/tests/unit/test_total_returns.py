"""Monthly total returns per class from marks, splits, separations, dividends and endings (ADR-479)."""

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.data.total_returns import Ending, class_steps, monthly_dividends

MARKS = {"2012-01": 100.0, "2012-02": 110.0, "2012-03": 55.0, "2012-05": 60.0}


def _steps(**changes: object) -> list:  # type: ignore[type-arg]
    fields: dict[str, object] = {
        "class_key": "0000000001:A",
        "marks": MARKS,
        "splits": {},
        "unconfirmed": set(),
        "separations": {},
        "quarters": {},
        "review_quarters": set(),
        "large_moves": set(),
        "ending": None,
    }
    fields.update(changes)
    return class_steps(**fields)  # type: ignore[arg-type]


def test_a_step_is_two_consecutive_marks_and_a_gap_is_kept_whole() -> None:
    steps = _steps()
    assert [(s.after, s.by, s.months) for s in steps] == [
        ("2012-01", "2012-02", 1),
        ("2012-02", "2012-03", 1),
        ("2012-03", "2012-05", 2),
    ]
    assert steps[0].gross == pytest.approx(0.10)
    assert steps[2].flags == ("gap",)


def test_a_split_puts_the_later_price_on_the_earlier_basis() -> None:
    steps = _steps(splits={"2012-03": 2.0})
    assert steps[1].gross == pytest.approx(0.0)
    assert steps[1].split == 2.0


def test_an_unconfirmed_ratio_is_not_used_and_is_flagged() -> None:
    steps = _steps(unconfirmed={"2012-03"})
    assert steps[1].gross == pytest.approx(55 / 110 - 1)
    assert "split unconfirmed" in steps[1].flags


def test_a_separation_adds_the_received_value_per_old_share() -> None:
    steps = _steps(separations={"2012-03": 50.0})
    assert steps[1].gross == pytest.approx((55 + 50) / 110 - 1)


def test_an_unpriced_separation_leaves_the_return_uncomputed() -> None:
    step = _steps(separations={"2012-03": None})[1]
    assert step.gross is None
    assert "separation unpriced" in step.flags


def test_a_quarter_is_spread_over_its_three_months() -> None:
    assert monthly_dividends({"2012-03": 0.9}) == {
        "2012-01": pytest.approx(0.3),
        "2012-02": pytest.approx(0.3),
        "2012-03": pytest.approx(0.3),
    }


def test_dividends_after_a_split_are_restated_to_the_earlier_basis() -> None:
    """ADR-477 gives the final basis; one share at 2012-02 became two at 2012-03."""
    steps = _steps(splits={"2012-03": 2.0}, quarters={"2012-03": 0.9})
    assert steps[0].dividends == pytest.approx(0.3 * 2)
    assert steps[1].dividends == pytest.approx(0.3 * 2)
    assert steps[2].dividends == 0.0
    assert steps[1].gross == pytest.approx((55 * 2 + 0.6) / 110 - 1)


def test_a_review_quarter_is_not_used_and_flags_its_steps() -> None:
    steps = _steps(quarters={"2012-03": 0.9}, review_quarters={"2012-03"})
    assert all(s.dividends == 0.0 for s in steps)
    assert "dividend under review" in steps[0].flags
    assert "dividend under review" not in steps[2].flags


def test_a_large_move_without_a_split_or_separation_is_flagged() -> None:
    assert "large move" in _steps(large_moves={"2012-03"})[1].flags
    explained = _steps(large_moves={"2012-03"}, separations={"2012-03": 50.0})[1]
    assert "large move" not in explained.flags


def test_an_ending_adds_one_step_from_the_last_mark() -> None:
    ending = Ending("2012-06", 66.0, lower_bound=False, months_after_effective=0)
    last = _steps(ending=ending)[-1]
    assert (last.after, last.by, last.ending) == ("2012-05", "2012-06", True)
    assert last.gross == pytest.approx(0.10)


def test_an_ending_lower_bound_or_unpriced_value_is_flagged() -> None:
    lower = _steps(ending=Ending("2012-06", 66.0, True, 0))[-1]
    assert "ending lower bound" in lower.flags
    unpriced = _steps(ending=Ending("2012-06", None, False, 0))[-1]
    assert unpriced.gross is None
    assert "ending unpriced" in unpriced.flags
    late = _steps(ending=Ending("2012-07", 66.0, False, 1))[-1]
    assert "ending after effective month" in late.flags


prices = st.floats(min_value=0.01, max_value=1e5, allow_nan=False)


@given(prices, prices, st.sampled_from([0.5, 2.0, 3.0, 10.0]))
def test_a_split_never_changes_the_return(before: float, after: float, ratio: float) -> None:
    plain = class_steps("k", {"2012-01": before, "2012-02": after}, {}, set(), {}, {}, set(), set())
    split = class_steps(
        "k",
        {"2012-01": before, "2012-02": after / ratio},
        {"2012-02": ratio},
        set(),
        {},
        {},
        set(),
        set(),
    )
    assert split[0].gross == pytest.approx(plain[0].gross)


@given(prices, prices, st.floats(min_value=0, max_value=100, allow_nan=False))
def test_a_dividend_never_lowers_the_return(before: float, after: float, paid: float) -> None:
    marks = {"2012-01": before, "2012-02": after}
    without = class_steps("k", marks, {}, set(), {}, {}, set(), set())[0].gross
    with_paid = class_steps("k", marks, {}, set(), {}, {"2012-03": paid}, set(), set())[0].gross
    assert without is not None and with_paid is not None
    assert with_paid >= without
    assert with_paid >= -1
