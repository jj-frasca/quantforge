"""Who owns shares: accounts used only once printed, and one look (ADR-536)."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from app.research.lab.share_owners import REASONS, START, STARTS, levels, shares
from app.research.lab.survey_timing import look

MONTHS = pd.period_range("1952-01", "2026-10", freq="M")
QUARTERS = pd.PeriodIndex([m for m in MONTHS if m.month % 3 == 0], freq="M")


def _accounts(seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    n = len(QUARTERS)
    return pd.DataFrame(
        {
            "held": 30.0 + rng.normal(size=n),
            "bought": rng.normal(size=n),
            "owned": 100.0,
            "issued": rng.normal(size=n),
            "worth": 200.0,
            "margin": 2.0 + 0.1 * rng.normal(size=n),
        },
        index=QUARTERS,
    )


def test_flows_are_a_year_long_and_compared_with_value() -> None:
    accounts = _accounts()
    accounts["bought"], accounts["issued"] = 1.0, -2.0
    last = levels(accounts).iloc[-1]
    assert last["households_selling"] == pytest.approx(4.0 / 100.0)
    assert last["few_new_shares"] == pytest.approx(-8.0 / 200.0)
    assert last["little_margin"] == pytest.approx(accounts["margin"].iloc[-1] / 200.0)


def test_a_quarter_is_used_three_months_after_it_ends() -> None:
    accounts = _accounts()
    before = shares(accounts, MONTHS)
    accounts.loc[pd.Period("2000-03", "M"), ["held", "bought", "issued", "margin"]] = -99.0
    after = shares(accounts, MONTHS)
    pd.testing.assert_frame_equal(before.loc[:"2000-05"], after.loc[:"2000-05"])
    assert (after.loc["2000-06"] == 1.5).all()
    assert (after.loc["2000-08"] == 1.5).all()


def test_every_idea_can_start_in_time() -> None:
    chosen = shares(_accounts(), MONTHS)
    assert set(chosen) == set(REASONS) == set(STARTS)
    assert chosen.loc[START - 1 :].notna().all().all()
    assert chosen.loc[START - 2].isna().any()


def test_a_missing_quarter_is_refused() -> None:
    with pytest.raises(ValueError, match="missing"):
        shares(_accounts().drop(pd.Period("1990-06", "M")), MONTHS)


def test_a_planted_effect_is_found_and_only_there() -> None:
    chosen = shares(_accounts(), MONTHS)
    noise = np.random.default_rng(8).normal(0.0, 0.02, len(MONTHS))
    edge = np.where(chosen["few_new_shares"].shift(1) == 1.5, 0.006, -0.006)
    market = pd.Series(noise - noise.mean() + 0.006 + edge, index=MONTHS)
    found = look(market, pd.Series(0.003, index=MONTHS), chosen, STARTS).ideas
    assert [idea for idea, result in found.items() if result.supported] == ["few_new_shares"]


def test_the_saved_accounts_cover_every_quarter() -> None:
    path = Path(__file__).parents[3] / "docs/evidence/ADR-536/accounts.csv"
    saved = pd.read_csv(path, index_col="month")
    assert list(saved.index) == [str(m) for m in QUARTERS if m <= pd.Period("2026-09", "M")]
    assert saved.notna().all().all()
    assert (saved[["held", "owned", "worth", "margin"]] > 0.0).all().all()
