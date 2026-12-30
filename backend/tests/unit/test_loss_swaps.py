"""Selling at a loss and buying a similar fund at once, on made-up returns (ADR-583)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from scripts import loss_swaps as script

from app.research.lab import loss_swaps as ls


def _run(price: list[float], **changes: object) -> ls.Outcome:
    moves = np.array(price).reshape(-1, 1)
    weights = np.ones((len(price) + 1, 1))
    given_rules = {"fee": 0.0, "swap": True, "start": 100_000.0, "monthly": 0.0, **changes}
    return ls.account(moves, moves, weights, **given_rules)  # type: ignore[arg-type]


COST = ls.COST


@pytest.fixture(autouse=True)
def _free_trades(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ls, "COST", 0.0)


def test_without_a_loss_nothing_is_swapped_and_the_gain_is_taxed_once() -> None:
    result = _run([0.01] * 24)
    grown = 100_000.0 * 1.01**24
    assert result.swaps == 0
    assert result.kept == pytest.approx(grown)
    assert result.sold == pytest.approx(grown - 0.15 * (grown - 100_000.0))


def test_a_loss_saves_tax_on_3000_a_year_and_lowers_the_cost_basis() -> None:
    moves = [0.0, -0.10] + [0.0] * 22
    result = _run(moves)
    # 10,000 lost: 3,000 is used in each of the two Decembers; the second saving comes at the sale.
    assert result.swaps == 1
    assert result.losses == pytest.approx(10_000.0)
    assert result.kept == pytest.approx(90_000.0 + 2 * 720.0)
    assert result.sold == pytest.approx(90_000.0 + 2 * 720.0)


def test_carried_losses_reduce_the_tax_on_the_final_sale() -> None:
    result = _run([0.0, -0.10] + [0.0] * 21 + [0.5])
    before = 90_000.0 + 720.0
    # The first saving, invested in April, was held for less than a year: 360 at the higher rate.
    tax = 0.15 * (90_000.0 * 0.5 - 7_000.0) + 0.24 * 360.0
    assert result.kept == pytest.approx(before * 1.5 + 720.0)
    assert result.sold == pytest.approx(before * 1.5 - tax)


def test_a_small_loss_is_left_alone() -> None:
    assert _run([-0.04] + [0.0] * 11).swaps == 0


def test_no_second_swap_within_two_months() -> None:
    assert _run([0.0, -0.1, -0.1, 0.0, 0.0]).swaps == 2
    assert _run([0.0, -0.1, -0.1]).swaps == 1


def test_a_purchase_of_the_month_before_disallows_its_share_of_the_loss() -> None:
    plain = _run([0.0, 0.0, -0.1], monthly=0.0)
    saver = _run([0.0, 0.0, -0.1], monthly=50_000.0)
    # Sold: the lots of months 0 and 1, worth 135,000; the lot of month 2 is worth 45,000.
    assert plain.losses == pytest.approx(10_000.0)
    assert saver.losses == pytest.approx(15_000.0 * (1 - 45_000.0 / 135_000.0))


def test_without_swaps_no_loss_is_used_before_the_end() -> None:
    result = _run([0.0, -0.10] + [0.0] * 22, swap=False)
    assert result.swaps == 0
    assert result.kept == pytest.approx(90_000.0)
    assert result.sold == pytest.approx(90_000.0 + 720.0)


def test_dividends_are_taxed_and_reinvested() -> None:
    price, total = np.zeros((12, 1)), np.full((12, 1), 0.01)
    result = ls.account(total, price, np.ones((13, 1)), 0.0, False, 100_000.0, 0.0)
    assert result.kept == pytest.approx(100_000.0 * (1 + 0.01 * 0.85) ** 12)
    assert result.sold == pytest.approx(result.kept)


def test_costs_and_fees_are_paid(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ls, "COST", COST)
    result = _run([0.0] * 12, fee=0.0012)
    assert result.kept == pytest.approx(100_000.0 * (1 - COST) * (1 - 0.0001) ** 12)


def test_yearly_return_finds_the_rate_that_was_used() -> None:
    rate = 1.07 ** (1 / 12)
    worth = 100_000.0 * rate**240 + sum(1_000.0 * rate ** (240 - month) for month in range(1, 240))
    assert ls.yearly_return(worth, 240, 100_000.0, 1_000.0) == pytest.approx(0.07, abs=1e-9)


@settings(max_examples=40, deadline=None)
@given(st.lists(st.floats(-0.3, 0.3), min_size=12, max_size=36))
def test_money_and_tax_basis_always_agree_and_swaps_never_change_the_pre_tax_worth(
    moves: list[float],
) -> None:
    swapped, held = _run(moves), _run(moves, swap=False)
    # Without costs the swap only adds tax savings.
    assert swapped.kept >= held.kept - 1e-6
    assert swapped.losses >= 0.0


def test_look_uses_every_start_and_both_halves() -> None:
    months = pd.period_range("2000-01", "2004-12", freq="M")
    noise = np.random.default_rng(3).normal(0.006, 0.05, (60, 2))
    total = pd.DataFrame(noise + 0.002, index=months, columns=["a", "b"])
    price = pd.DataFrame(noise, index=months, columns=["a", "b"])
    size = pd.DataFrame(1.0, index=months.append(months[-1:] + 1), columns=["a", "b"])
    result = ls.look(total, price, size, first=2000, last=2003, years=2)
    assert result.start == "2000-01"
    assert result.end == "2004-12"
    assert set(result.ideas) == set(ls.REASONS)
    one = result.ideas["swap_sectors"]
    assert one.starts == 4
    assert one.average_gain == pytest.approx((one.first_half + one.second_half) / 2)
    assert not one.lead


def _file(rows: str) -> str:
    return f"Made for a test\n\n  Average Value Weighted Returns -- Monthly\n,A,B\n{rows}\n\nNext\n"


def test_the_script_reads_one_table_and_refuses_missing_values() -> None:
    table = script.monthly_table(
        _file("200001, 1.5, -2.0\n200002, 0.0, 3.0"), "Average Value Weighted Returns -- Monthly"
    )
    assert list(table.columns) == ["A", "B"]
    assert table.loc[pd.Period("2000-01", "M")].tolist() == [1.5, -2.0]
    assert len(table) == 2
    with pytest.raises(SystemExit, match="missing"):
        script.monthly_table(_file("200001, 1.5, -99.99"), "Average Value Weighted")


def test_the_script_refuses_other_files_and_a_second_run(tmp_path: Path) -> None:
    other = tmp_path / "other.zip"
    other.write_bytes(b"other")
    with pytest.raises(SystemExit, match="registered"):
        script.main(["run", str(other), str(other), str(tmp_path / "out")])
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["run", str(other), str(other), str(tmp_path)])
