"""How dossier cases compare with what listed companies did (ADR-492)."""

import gzip
import json
from pathlib import Path

import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from app.research.equity.base_rates import (
    BANDS,
    Window,
    case_ratio,
    company_windows,
    owner_earnings,
    ratio_needed,
    share_at_least,
    share_interval,
)
from app.research.equity.scenario import DossierInputs, evaluate

M = 1e6


def _years(margins: dict[int, float], revenue: float = 1000 * M) -> dict[int, tuple[float, float]]:
    return {year: (revenue, revenue * margin) for year, margin in margins.items()}


def test_owner_earnings_are_before_interest_and_after_stock_pay() -> None:
    row = {
        "NetCashProvidedByUsedInOperatingActivities": 100.0,
        "PaymentsToAcquirePropertyPlantAndEquipment": 30.0,
        "PaymentsToAcquireProductiveAssets": 35.0,
        "ShareBasedCompensation": 10.0,
        "InterestPaidNet": 20.0,
        "InterestPaid": 99.0,
        "Revenues": 400.0,
        "SalesRevenueNet": 390.0,
    }
    assert owner_earnings(row) == (400.0, 100.0 - 35.0 - 10.0 + 15.0)


@pytest.mark.parametrize(
    "missing",
    ["Revenues", "NetCashProvidedByUsedInOperatingActivities", "ShareBasedCompensation"],
)
def test_a_year_missing_a_required_item_is_dropped(missing: str) -> None:
    row = {
        "NetCashProvidedByUsedInOperatingActivities": 100.0,
        "PaymentsToAcquirePropertyPlantAndEquipment": 30.0,
        "ShareBasedCompensation": 10.0,
        "Revenues": 400.0,
    }
    del row[missing]
    assert owner_earnings(row) is None


def test_missing_interest_counts_as_zero() -> None:
    row = {
        "NetCashProvidedByUsedInOperatingActivities": 100.0,
        "PaymentsToAcquirePropertyPlantAndEquipment": 30.0,
        "ShareBasedCompensation": 10.0,
        "Revenues": 400.0,
    }
    assert owner_earnings(row) == (400.0, 60.0)


def test_a_window_uses_two_year_mean_margins_and_the_end_revenue() -> None:
    rows = _years({2010: 0.08, 2011: 0.12, 2013: 0.05, 2014: 0.15})
    rows[2014] = (2000 * M, 2000 * M * 0.15)
    window = company_windows(7, rows, set(), [2011])
    assert window == [Window(cik=7, year=2011, start_margin=pytest.approx(0.10), ratio=2.0)]


def test_a_company_that_stops_filing_keeps_its_window_without_a_ratio() -> None:
    window = company_windows(7, _years({2010: 0.1, 2011: 0.1, 2012: 0.1}), set(), [2011])
    assert [w.ratio for w in window] == [None]


@pytest.mark.parametrize(
    ("rows", "excluded"),
    [
        (_years({2011: 0.1, 2013: 0.1, 2014: 0.1}), set()),
        (_years({2010: 0.1, 2011: 0.1}, revenue=99 * M), set()),
        (_years({2010: 0.1, 2011: 0.1}, revenue=20_001 * M), set()),
        (_years({2010: 0.01, 2011: 0.01}), set()),
        (_years({2010: 0.5, 2011: 0.5}), set()),
        (_years({2010: 0.1, 2011: 0.1}), {2011}),
    ],
)
def test_ineligible_starts_make_no_window(
    rows: dict[int, tuple[float, float]], excluded: set[int]
) -> None:
    assert company_windows(7, rows, excluded, [2011]) == []


def _window(ratio: float | None, margin: float = 0.1, cik: int = 1) -> Window:
    return Window(cik=cik, year=2015, start_margin=margin, ratio=ratio)


def test_share_uses_the_same_margin_band_and_shows_both_bounds() -> None:
    windows = [_window(0.5), _window(1.0), _window(2.0), _window(None), _window(9.0, margin=0.3)]
    share = share_at_least(windows, start_margin=0.08, ratio=1.0)
    assert (share.known, share.missing) == (3, 1)
    assert share.share == pytest.approx(2 / 3)
    assert (share.low, share.high) == (pytest.approx(2 / 4), pytest.approx(3 / 4))


def test_a_start_margin_outside_every_band_is_refused() -> None:
    with pytest.raises(ValueError, match="band"):
        share_at_least([_window(1.0)], start_margin=0.45, ratio=1.0)


def _inputs(**changes: float) -> DossierInputs:
    case = {"revenue_growth": 0.1, "final_margin": 0.12, "exit_multiple": 10.0, "claims": 0.0}
    values = {
        "symbol": "XYZ",
        "price": 10.0,
        "price_date": "2026-12-21",
        "shares": 100.0,
        "cash": 0.0,
        "debt": 0.0,
        "after_tax_interest": 0.0,
        "revenue": 1000.0,
        "current_margin": 0.1,
        "years": 3,
        "index_return": 0.08,
        "required_return": 0.10,
    }
    case.update({k: v for k, v in changes.items() if k in case})
    values.update({k: v for k, v in changes.items() if k in values})
    return DossierInputs.model_validate({**values, "cases": {"base": case}})


def test_a_case_ratio_combines_growth_and_margin() -> None:
    assert case_ratio(_inputs(), "base") == pytest.approx(1.1**3 * 1.2)


@given(
    price=st.floats(2, 40),
    multiple=st.floats(2, 30),
    claims=st.floats(0, 200),
    debt=st.floats(1, 300),
    hurdle=st.floats(0, 0.2),
    years=st.integers(1, 5),
)
def test_the_needed_ratio_earns_exactly_the_hurdle(
    price: float, multiple: float, claims: float, debt: float, hurdle: float, years: int
) -> None:
    changes = {"price": price, "exit_multiple": multiple, "claims": claims, "years": years}
    changes |= {"debt": debt, "after_tax_interest": debt * 0.05, "cash": 40.0}
    needed = ratio_needed(_inputs(**changes), "base", hurdle)
    assume(needed < 10)  # a final margin of 100 % or more is not a valid case
    flat = _inputs(**changes, revenue_growth=0.0, final_margin=0.1 * needed)
    assert evaluate(flat)["base"].annual_return == pytest.approx(hurdle, abs=1e-9)


def test_the_interval_resamples_companies_not_windows() -> None:
    """One company with many windows cannot make the answer look precise."""
    windows = [_window(2.0, cik=1)] * 50 + [_window(0.5, cik=2)] * 50
    low, high = share_interval(windows, start_margin=0.1, ratio=1.0, draws=400, seed=1)
    assert (low, high) == (0.0, 1.0)


@given(
    ratios=st.lists(st.one_of(st.none(), st.floats(-5, 5)), min_size=1, max_size=40),
    low=st.floats(-3, 3),
    step=st.floats(0, 3),
)
def test_a_harder_case_is_never_met_more_often(
    ratios: list[float | None], low: float, step: float
) -> None:
    windows = [_window(r) for r in ratios] + [_window(1.0)]
    easy = share_at_least(windows, start_margin=0.1, ratio=low)
    hard = share_at_least(windows, start_margin=0.1, ratio=low + step)
    assert hard.share <= easy.share
    assert easy.low <= easy.share <= easy.high


def test_pages_admit_a_base_case_that_few_similar_companies_matched() -> None:
    """The page rule of ADR-492: below 35 %, the page must say so."""
    docs = Path(__file__).resolve().parents[3] / "docs"
    saved = gzip.decompress((docs / "evidence/ADR-492/windows.json.gz").read_bytes())
    windows = [Window(*row) for row in json.loads(saved)]
    by_band = {b: [w for w in windows if b[0] <= w.start_margin < b[1]] for b in BANDS}
    silent = []
    for path in sorted((docs / "equity").glob("*/inputs.json")):
        inputs = DossierInputs.model_validate_json(path.read_text())
        in_range = BANDS[0][0] <= inputs.current_margin < BANDS[-1][1]
        if inputs.years != 3 or not in_range or "base" not in inputs.cases:
            continue
        ratio = case_ratio(inputs, "base")
        band = next(b for b in BANDS if b[0] <= inputs.current_margin < b[1])
        share = share_at_least(by_band[band], inputs.current_margin, ratio).share
        page = path.with_name("README.md").read_text()
        if share < 0.35 and "similar compan" not in page and "FINDING-414" not in page:
            silent.append((path.parent.name, round(ratio, 2), round(share, 2)))
    assert silent == []
