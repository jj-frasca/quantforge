"""Two ideas from counts of newspaper articles (ADR-553), on made-up counts."""

import numpy as np
import pandas as pd
import pytest
from scripts.news_timing import load_news

from app.research.lab.bonds_on_top import END
from app.research.lab.news_timing import REASONS, START, look, positions

MONTHS = pd.period_range("1900-01", END, freq="M")
RANDOM = np.random.default_rng(4)
NEWS = pd.DataFrame(
    np.exp(RANDOM.normal(0.0, 0.3, (len(MONTHS), 2)).cumsum(axis=0) * 0.2 + 4.0),
    index=MONTHS,
    columns=list(REASONS),
)
BILLS = pd.Series(0.002, index=MONTHS)


def _market(edge: float) -> pd.Series:
    """Shares that earn `edge` more in months after much news of danger, and less after little."""
    part = positions(NEWS)["danger"].fillna(1.0) - 1.0
    noise = np.random.default_rng(8).normal(0.008, 0.05, len(MONTHS))
    return pd.Series(noise, index=MONTHS) + 2.0 * edge * part


def test_a_choice_uses_the_count_of_the_month_before_the_last() -> None:
    news = pd.DataFrame(1.0, index=MONTHS, columns=list(REASONS))
    news.loc["1950-03", "danger"] = 9.0
    part = positions(news).loc["1949":"1951"]
    assert part["danger"].eq(1.5).to_numpy().nonzero()[0].tolist() == [16]  # May 1950
    assert part["doubt"].eq(0.5).all()


def test_an_edge_is_found_and_noise_is_not() -> None:
    result = look(_market(0.01), BILLS, NEWS)
    assert (result.start, result.end) == (str(START), str(END))
    assert result.ideas["danger"].supported and not result.ideas["doubt"].supported
    assert not any(found.supported for found in look(_market(0.0), BILLS, NEWS).ideas.values())


def test_flat_shares_cost_the_trades_and_the_charge() -> None:
    result = look(BILLS + 1e-9 * _market(0.0), BILLS, NEWS).ideas["danger"]
    part = positions(NEWS)["danger"].loc[START:]
    expected = part.gt(1.0).mean() * 0.5 * 0.005 + 0.001 * result.changes * 12 / len(part)
    assert result.yearly_vs_market == pytest.approx(-expected, abs=2e-5)


def test_missing_months_are_refused() -> None:
    with pytest.raises(ValueError, match="cover"):
        look(_market(0.0), BILLS, NEWS.drop(pd.Period("1950-05", "M")))
    with pytest.raises(ValueError, match="no count"):
        look(_market(0.0), BILLS, NEWS.loc[:"2020"])


def test_the_registered_counts_are_whole() -> None:
    news = load_news()
    assert list(news.columns) == list(REASONS) and news.notna().all().all()
    assert news.index.equals(MONTHS)
    # Both peaks are well known: August and September 1914, and spring 2020.
    assert news["danger"].idxmax() in pd.period_range("1914-08", "1944-12", freq="M")
