"""Full moons, magnetic storms and weeks without Senate votes (ADR-558), on made-up returns."""

import numpy as np
import pandas as pd
import pytest
from scripts.moods_and_votes import load_field, load_votes

from app.research.lab.bonds_on_top import END
from app.research.lab.moods_and_votes import START, days_tested, full_moons, look, positions

DAYS = pd.bdate_range("2004-11-01", "2026-10-30")
BILLS = pd.Series(0.0001, index=DAYS)
FIELD, VOTES = load_field(), load_votes()
TESTED = days_tested(BILLS, START)


def _market(edge: float) -> pd.Series:
    """Shares that earn `edge` a day more in weeks without votes, and less in the others."""
    noise = pd.Series(np.random.default_rng(3).normal(0.0004, 0.008, len(DAYS)), index=DAYS)
    part = positions(TESTED, FIELD, VOTES)["congress_away"] - 1.0
    return noise.add(2.0 * edge * part, fill_value=0.0)


def test_full_moons_match_the_almanac() -> None:
    found = full_moons(pd.Timestamp("2018-01-01"), pd.Timestamp("2026-01-31"))
    # Known days, in universal time; January 2018 had two.
    for day in ("2018-01-02", "2018-01-31", "2024-08-19", "2025-03-14", "2026-01-03"):
        assert pd.Timestamp(day) in found
    # 99 months of 29.53 days lie between the first and the last.
    assert len(found) == 100


def test_each_signal_covers_the_days_the_plan_names() -> None:
    days = pd.DatetimeIndex(pd.bdate_range("2025-03-03", "2025-03-28"))
    field = pd.Series(5.0, index=pd.date_range("2025-02-01", "2025-03-31"))
    field["2025-03-12"] = 30.0
    votes = pd.DatetimeIndex(["2025-03-04", "2025-03-13", "2025-03-30"])
    part = positions(days, field, votes)
    low = {name: [day.day for day in part.index[part[name] < 1.0]] for name in part}
    assert low["new_moon"] == [7, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21]
    assert low["quiet_field"] == [14, 17, 18, 19]
    assert low["congress_away"] == [3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 24, 25, 26, 27, 28]


def test_an_edge_is_found_and_noise_is_not() -> None:
    result = look(_market(0.0012), BILLS, FIELD, VOTES)
    assert (result.start, result.end) == (str(START), str(END))
    assert result.ideas["congress_away"].supported and not result.ideas["new_moon"].supported
    assert not any(x.supported for x in look(_market(0.0), BILLS, FIELD, VOTES).ideas.values())


def test_flat_shares_cost_the_trades_and_the_charge() -> None:
    result = look(BILLS + 1e-9 * _market(0.0), BILLS, FIELD, VOTES).ideas["quiet_field"]
    part = positions(TESTED, FIELD, VOTES)["quiet_field"]
    turns = part.diff().abs().sum() + abs(part.iloc[0] - 1.0)
    cost = part.gt(1.0).sum() * 0.5 * 0.005 / 252 + 0.0002 * turns
    assert result.yearly_vs_market == pytest.approx(-cost * 12 / 262, abs=1e-6)


def test_missing_days_are_refused() -> None:
    market = _market(0.0)
    with pytest.raises(ValueError, match="months"):
        look(market.loc[:"2026-08"], BILLS, FIELD, VOTES)
    with pytest.raises(ValueError, match="magnetic"):
        look(market, BILLS, FIELD.drop(pd.Timestamp("2015-06-22")), VOTES)
    with pytest.raises(ValueError, match="votes"):
        look(market, BILLS, FIELD, VOTES[:-200])
