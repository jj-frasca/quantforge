from datetime import date

import pandas as pd
import pytest

from app.research.cross_sectional.preregistered_formation import (
    AnnualFiling,
    Member,
    form_gp_portfolio,
    gross_profitability_of,
)

SESSIONS = pd.bdate_range("2020-01-01", "2020-07-31")
FORMATION = pd.Timestamp("2020-06-30")


def _filing(cik: str, gp: float | None = 10.0, **kw: object) -> AnnualFiling:
    base: dict[str, object] = {
        "cik": cik,
        "form": "10-K",
        "filed": date(2020, 2, 20),
        "fiscal_year_end": date(2019, 12, 31),
        "gross_profit": gp,
        "revenues": None,
        "cost_of_revenue": None,
        "total_assets": 100.0,
    }
    base.update(kw)
    return AnnualFiling(**base)  # type: ignore[arg-type]


def _member(cik: str, symbol: str, sic: int = 3570, dv: float = 1.0) -> Member:
    return Member(cik=cik, symbol=symbol, sic=sic, dollar_volume=dv)


def test_gp_prefers_reported_gross_profit_then_revenue_minus_cost() -> None:
    assert gross_profitability_of(_filing("1", gp=20.0)) == pytest.approx(0.2)
    derived = _filing("1", gp=None, revenues=50.0, cost_of_revenue=45.0)
    assert gross_profitability_of(derived) == pytest.approx(0.05)
    assert gross_profitability_of(_filing("1", gp=None, revenues=50.0)) is None
    assert gross_profitability_of(_filing("1", gp=-5.0)) == pytest.approx(-0.05)


@pytest.mark.parametrize("assets", [0.0, -1.0, None])
def test_gp_unscorable_without_positive_assets(assets: float | None) -> None:
    assert gross_profitability_of(_filing("1", total_assets=assets)) is None


def _universe(n: int) -> tuple[list[Member], list[AnnualFiling]]:
    members = [_member(str(i), f"S{i:02d}") for i in range(n)]
    filings = [_filing(str(i), gp=float(i)) for i in range(n)]
    return members, filings


def test_form_selects_top_quintile_of_scorable_names() -> None:
    members, filings = _universe(10)
    result = form_gp_portfolio(FORMATION, SESSIONS, members, filings)
    assert result.holdings == ["S08", "S09"]
    assert result.benchmark == [f"S{i:02d}" for i in range(10)]
    assert result.n_scorable == 10


def test_form_excludes_financials() -> None:
    members, filings = _universe(10)
    members[9] = _member("9", "S09", sic=6022)
    result = form_gp_portfolio(FORMATION, SESSIONS, members, filings)
    assert "S09" not in result.benchmark
    assert result.holdings == ["S08"]
    assert result.n_excluded_financial == 1


def test_form_requires_five_complete_sessions_after_filing() -> None:
    members, filings = _universe(5)
    # Filed 2020-06-23 (Tue): sessions strictly between it and 06-30 are 24,25,26,29 = four.
    filings[4] = _filing("4", gp=99.0, filed=date(2020, 6, 23))
    late = form_gp_portfolio(FORMATION, SESSIONS, members, filings)
    assert "S04" not in late.benchmark
    filings[4] = _filing("4", gp=99.0, filed=date(2020, 6, 22))
    on_time = form_gp_portfolio(FORMATION, SESSIONS, members, filings)
    assert on_time.holdings == ["S04"]


def test_form_uses_latest_eligible_original_10k_and_ignores_amendments() -> None:
    members, filings = _universe(5)
    filings.append(_filing("0", gp=1000.0, form="10-K/A", filed=date(2020, 3, 1)))
    older = _filing("1", gp=500.0, filed=date(2019, 2, 20), fiscal_year_end=date(2018, 12, 31))
    filings.append(older)
    result = form_gp_portfolio(FORMATION, SESSIONS, members, filings)
    assert result.holdings == ["S04"]


def test_form_drops_stale_fiscal_year() -> None:
    members, filings = _universe(5)
    filings[4] = _filing("4", gp=99.0, fiscal_year_end=date(2018, 12, 29))
    result = form_gp_portfolio(FORMATION, SESSIONS, members, filings)
    assert "S04" not in result.benchmark
    assert result.n_unscorable == 1


def test_form_keeps_one_share_class_per_issuer_by_dollar_volume() -> None:
    members, filings = _universe(5)
    members.append(_member("4", "S04B", dv=5.0))
    result = form_gp_portfolio(FORMATION, SESSIONS, members, filings)
    assert result.holdings == ["S04B"]
    assert "S04" not in result.benchmark


def test_form_ties_break_lexicographically() -> None:
    members = [_member("a", "ZZZ"), _member("b", "AAA")] + [
        _member(str(i), f"M{i}") for i in range(3)
    ]
    filings = [_filing("a", gp=50.0), _filing("b", gp=50.0)] + [
        _filing(str(i), gp=1.0 + i) for i in range(3)
    ]
    result = form_gp_portfolio(FORMATION, SESSIONS, members, filings)
    assert result.holdings == ["ZZZ"]


def test_form_rejects_formation_off_calendar() -> None:
    members, filings = _universe(5)
    with pytest.raises(ValueError):
        form_gp_portfolio(pd.Timestamp("2020-06-27"), SESSIONS, members, filings)


def test_form_rejects_duplicate_symbols() -> None:
    members, filings = _universe(5)
    members.append(_member("9", "S01"))
    with pytest.raises(ValueError):
        form_gp_portfolio(FORMATION, SESSIONS, members, filings)


def test_form_with_no_scorable_names_is_empty() -> None:
    members, _ = _universe(3)
    result = form_gp_portfolio(FORMATION, SESSIONS, members, [])
    assert result.holdings == []
    assert result.benchmark == []
