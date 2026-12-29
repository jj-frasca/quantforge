"""Cash parked in blank-cheque companies below their trust value (ADR-579), on made-up shares."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.research.lab.spac_cash import COST, REDEEM_COST, account, known_values, look, trades

SPAN = pd.period_range("2020-01", "2020-12", freq="M")
NO_BILLS = pd.Series(0.0, index=SPAN)


def _prices(spac: int = 1, **closes: float) -> pd.DataFrame:
    """Closes on the 10th and 25th of months named like m01=(...)."""
    rows = []
    for name, close in closes.items():
        month, day = int(name[1:3]), int(name[4:])
        rows.append({"spac": spac, "day": pd.Timestamp(2020, month, day), "close": close})
    return pd.DataFrame(rows)


def _values(spac: int = 1, value: float = 10.0) -> pd.DataFrame:
    day = pd.Timestamp("2019-12-31")
    return pd.DataFrame([{"spac": spac, "quarter": day, "value": value, "known": day}])


def _ends(spac: int = 1, **changes: object) -> pd.DataFrame:
    row: dict[str, object] = {
        "spac": spac,
        "foreign": 1,
        "stop": pd.Timestamp("2021-06-30"),
        "paid": pd.NaT,
        "payoff": np.nan,
    }
    return pd.DataFrame([row | changes])


def test_a_known_value_grows_with_bills_after_tax() -> None:
    bills = pd.Series(0.01, index=SPAN)
    home = known_values(_values(), _ends(foreign=0), bills)
    abroad = known_values(_values(), _ends(), bills)
    assert home.loc[SPAN[1], 1] == pytest.approx(10.0 * 1.0079**2)
    assert abroad.loc[SPAN[1], 1] == pytest.approx(10.0 * 1.01**2)


def test_a_value_counts_only_once_it_is_filed() -> None:
    values = _values()
    late = values.assign(
        value=11.0, quarter=pd.Timestamp("2020-03-31"), known=pd.Timestamp("2020-05-10")
    )
    found = known_values(pd.concat([values, late]), _ends(), NO_BILLS)[1]
    assert found.loc["2020-04"] == pytest.approx(10.0)
    assert found.loc["2020-05"] == pytest.approx(11.0)


def test_buys_at_the_first_close_of_the_next_month_and_is_paid_the_trust_value() -> None:
    prices = _prices(m01_25=9.7, m02_10=9.8, m02_25=9.85)
    ends = _ends(stop=pd.Timestamp("2020-04-20"), paid=pd.Timestamp("2020-06-30"), payoff=10.1)
    found = trades(prices, _values(), ends, NO_BILLS)[1]
    assert found.dropna().index.tolist() == list(SPAN[1:6])
    assert found.loc["2020-02"] == pytest.approx(9.85 / 9.8 - 1.0 - COST)
    assert found.loc["2020-03"] == 0.0
    assert found.loc["2020-06"] == pytest.approx(10.1 / 9.85 - 1.0 - REDEEM_COST)


def test_does_not_buy_when_the_discount_is_gone_or_the_price_looks_broken() -> None:
    gone = _prices(m01_25=9.7, m02_10=9.95, m02_25=9.95)
    broken = _prices(m01_25=8.5, m02_10=8.5, m02_25=8.5)
    for prices in (gone, broken):
        assert trades(prices, _values(), _ends(), NO_BILLS).notna().sum().sum() == 0


def test_sells_in_the_month_after_the_price_reaches_the_trust_value() -> None:
    prices = _prices(m01_25=9.7, m02_10=9.7, m02_25=10.2, m03_10=10.1, m03_25=12.0)
    found = trades(prices, _values(), _ends(), NO_BILLS)[1]
    assert found.loc["2020-03"] == pytest.approx(10.1 / 10.2 - 1.0 - COST)
    assert found.loc["2020-04":].isna().all()


def test_a_company_with_no_known_payment_is_sold_at_its_last_close() -> None:
    prices = _prices(m01_25=9.7, m02_10=9.8, m02_25=9.85)
    found = trades(prices, _values(), _ends(stop=pd.Timestamp("2020-04-20")), NO_BILLS)[1]
    assert found.loc["2020-04"] == pytest.approx(-COST)
    assert found.loc["2020-05":].isna().all()


def test_the_cheapest_companies_fill_the_slots() -> None:
    parts = [
        _prices(spac, m01_25=9.0 + spac / 100, m02_10=9.0 + spac / 100) for spac in range(1, 61)
    ]
    values = pd.concat([_values(spac) for spac in range(1, 61)])
    ends = pd.concat([_ends(spac) for spac in range(1, 61)])
    held = trades(pd.concat(parts), values, ends, NO_BILLS).loc["2020-02"].dropna()
    assert sorted(held.index) == list(range(1, 41))


def test_few_holdings_leave_the_rest_in_bills() -> None:
    held = pd.DataFrame({1: [0.10, np.nan], 2: [0.10, np.nan]}, index=SPAN[:2])
    bills = pd.Series(0.01, index=SPAN[:2])
    found = account(held, bills)
    assert found.iloc[0] == pytest.approx(0.1 * 0.10 + 0.9 * 0.01)
    assert found.iloc[1] == pytest.approx(0.01)


@settings(max_examples=25, deadline=None)
@given(st.integers(0, 10_000))
def test_no_holding_when_every_price_is_at_the_trust_value(seed: int) -> None:
    rng = np.random.default_rng(seed)
    closes = {f"m{m:02d}_{d}": 10.0 + rng.random() for m in range(1, 13) for d in (10, 25)}
    assert trades(_prices(**closes), _values(), _ends(), NO_BILLS).notna().sum().sum() == 0


def test_the_look_reports_the_gain_over_bills_after_the_futures_cost() -> None:
    prices = _prices(m01_25=9.7, m02_10=9.8, m02_25=9.85)
    result = look(prices, _values(), _ends(), NO_BILLS, "2020-01", "2020-12").ideas["spac_cash"]
    assert result.purchases == 1
    assert result.points_a_year == pytest.approx(5.0 * (9.85 / 9.8 - 1.0 - COST) - 0.3)
    assert not result.supported


def test_the_registered_tables_load_and_the_run_happens_once(tmp_path: Path) -> None:
    from scripts.spac_cash import load_tables, main

    prices, values, ends = load_tables()
    assert set(prices["spac"]) == set(ends["spac"]) == set(values["spac"])
    joined = prices.merge(ends, on="spac")
    assert (joined["day"] < joined["stop"]).all()
    assert prices["day"].max() <= pd.Timestamp("2026-06-30")
    (tmp_path / "result.json").write_text("{}")
    with pytest.raises(SystemExit, match="once"):
        main(["run", "missing.zip", str(tmp_path)])
