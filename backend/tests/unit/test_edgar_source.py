"""SEC EDGAR fundamentals source (ADR-017). The HTTP glue is injectable so the CIK-resolution +
fetch orchestration is unit-tested without network; the real pull is a @pytest.mark.live test."""

from typing import Any

import pytest

from app.data.sources.edgar import SecEdgarFundamentalsSource

_TICKERS = {
    "0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."},
    "1": {"cik_str": 789019, "ticker": "MSFT", "title": "Microsoft Corp"},
}


def _row(val: float, fy: int) -> dict[str, Any]:
    return {
        "val": val,
        "fy": fy,
        "fp": "FY",
        "form": "10-K",
        "accn": f"a-{fy}",
        "filed": f"{fy + 1}-02-01",
    }


def _facts() -> dict[str, Any]:
    return {
        "cik": 320193,
        "entityName": "Apple Inc.",
        "facts": {
            "us-gaap": {
                "Revenues": {"units": {"USD": [_row(350_000, 2023), _row(400_000, 2024)]}},
                "NetIncomeLoss": {"units": {"USD": [_row(90_000, 2023), _row(100_000, 2024)]}},
            }
        },
    }


def _submission(
    sic_description: str | None = "Electronic Computers", sic_code: str | None = "3571"
) -> dict[str, Any]:
    payload: dict[str, Any] = {"cik": "0000320193", "name": "Apple Inc."}
    if sic_code is not None:
        payload["sic"] = sic_code
    if sic_description is not None:
        payload["sicDescription"] = sic_description
    return payload


def _fake_fetcher(calls: list[str], submission: dict[str, Any] | None = None):
    def fetch(url: str) -> dict[str, Any]:
        calls.append(url)
        if "company_tickers" in url:
            return _TICKERS
        if "companyfacts" in url:
            return _facts()
        if "submissions" in url:
            return submission if submission is not None else _submission()
        raise AssertionError(f"unexpected url {url}")

    return fetch


def _source(
    calls: list[str], submission: dict[str, Any] | None = None
) -> SecEdgarFundamentalsSource:
    return SecEdgarFundamentalsSource(
        user_agent="QuantForge-research-bot", fetcher=_fake_fetcher(calls, submission)
    )


def test_fetch_resolves_cik_and_returns_a_snapshot() -> None:
    calls: list[str] = []
    snap = _source(calls).fetch("AAPL")
    assert snap.symbol == "AAPL"
    assert snap.cik == 320193
    assert snap.revenue == 400_000
    # CIK is zero-padded to 10 digits in the companyfacts URL.
    assert any("CIK0000320193.json" in url for url in calls)


def test_fetch_is_case_insensitive_on_ticker() -> None:
    snap = _source([]).fetch("aapl")
    assert snap.cik == 320193


def test_unknown_ticker_raises() -> None:
    with pytest.raises(ValueError, match="CIK"):
        _source([]).fetch("NOPE")


def test_ticker_map_is_fetched_once_and_cached() -> None:
    calls: list[str] = []
    source = _source(calls)
    source.fetch("AAPL")
    source.fetch("MSFT")
    assert sum("company_tickers" in url for url in calls) == 1  # cached after first resolve


def test_all_tickers_returns_the_full_sorted_universe() -> None:
    assert _source([]).all_tickers() == ["AAPL", "MSFT"]  # the CIK sweep universe, sorted


def test_primary_tickers_keeps_first_listed_ticker_per_cik_in_numeric_key_order() -> None:
    # ADR-434: SEC lists the primary (common) ticker first within a CIK. Keys are numeric
    # strings, so "10" must sort after "2", not before it.
    tickers = {
        "2": {"cik_str": 70858, "ticker": "BAC-PO", "title": "Bank of America"},
        "0": {"cik_str": 70858, "ticker": "BAC", "title": "Bank of America"},
        "1": {"cik_str": 1091667, "ticker": "CHTR", "title": "Charter"},
        "10": {"cik_str": 1091667, "ticker": "CHTRP", "title": "Charter"},
        "3": {"cik_str": 320193, "ticker": "aapl", "title": "Apple Inc."},
    }

    def fetcher(url: str) -> dict[str, Any]:
        return tickers

    source = SecEdgarFundamentalsSource(user_agent="QuantForge-research-bot", fetcher=fetcher)
    assert source.primary_tickers() == ["AAPL", "BAC", "CHTR"]
    assert source.all_tickers() == ["AAPL", "BAC", "BAC-PO", "CHTR", "CHTRP"]


def test_primary_tickers_loads_when_only_the_cik_map_was_preset() -> None:
    source = _source([])
    source._ticker_to_cik = {"AAPL": 320193}
    assert source.primary_tickers() == ["AAPL", "MSFT"]


def test_primary_tickers_keeps_issuer_whose_only_listings_are_preferreds() -> None:
    tickers = {
        "0": {"cik_str": 92103, "ticker": "SCE-PM", "title": "Southern California Edison"},
        "1": {"cik_str": 92103, "ticker": "SCE-PN", "title": "Southern California Edison"},
    }
    source = SecEdgarFundamentalsSource(
        user_agent="QuantForge-research-bot", fetcher=lambda url: tickers
    )
    assert source.primary_tickers() == ["SCE-PM"]


def test_primary_tickers_on_single_ticker_ciks_equals_all_tickers() -> None:
    assert _source([]).primary_tickers() == _source([]).all_tickers()


def test_all_tickers_shares_the_cached_map_with_cik_resolution() -> None:
    calls: list[str] = []
    source = _source(calls)
    source.all_tickers()
    source.fetch("AAPL")  # reuses the map all_tickers already loaded
    assert sum("company_tickers" in url for url in calls) == 1


def test_fetch_history_resolves_cik_and_returns_multi_year_history() -> None:
    calls: list[str] = []
    hist = _source(calls).fetch_history("AAPL")
    assert hist.symbol == "AAPL"
    assert hist.cik == 320193
    assert [y.fiscal_year for y in hist.years] == [2023, 2024]
    assert hist.years[-1].revenue == 400_000
    assert any("CIK0000320193.json" in url for url in calls)


# ---- ADR-095: SIC classification, a separate endpoint from companyfacts ---------------------
# ---- ADR-146: the raw numeric code travels alongside the description, same one call ----------


def test_fetch_sic_resolves_cik_and_returns_the_description() -> None:
    calls: list[str] = []
    assert _source(calls).fetch_sic("AAPL").description == "Electronic Computers"
    assert any("submissions/CIK0000320193.json" in url for url in calls)


def test_fetch_sic_also_returns_the_raw_code_from_the_same_response() -> None:
    calls: list[str] = []
    result = _source(calls).fetch_sic("AAPL")
    assert result.code == "3571"
    # One EDGAR call serves both fields (ADR-146) -- not a second submissions fetch.
    assert sum("submissions" in url for url in calls) == 1


def test_fetch_sic_is_case_insensitive_on_ticker() -> None:
    assert _source([]).fetch_sic("aapl").description == "Electronic Computers"


def test_fetch_sic_unknown_ticker_raises() -> None:
    with pytest.raises(ValueError, match="CIK"):
        _source([]).fetch_sic("NOPE")


def test_fetch_sic_returns_none_description_when_the_response_omits_it() -> None:
    result = _source([], submission=_submission(sic_description=None)).fetch_sic("AAPL")
    assert result.description is None
    assert result.code == "3571"  # the two fields fail independently


def test_fetch_sic_returns_none_code_when_the_response_omits_it() -> None:
    result = _source([], submission=_submission(sic_code=None)).fetch_sic("AAPL")
    assert result.code is None
    assert result.description == "Electronic Computers"


@pytest.mark.live
def test_live_edgar_fetch_sic_for_a_real_symbol() -> None:
    source = SecEdgarFundamentalsSource(user_agent="QuantForge research jjfrasca10@gmail.com")
    result = source.fetch_sic("AAPL")
    assert result.description == "Electronic Computers"
    assert result.code == "3571"


@pytest.mark.live
def test_live_edgar_fetch_for_a_real_symbol() -> None:
    source = SecEdgarFundamentalsSource(user_agent="QuantForge research jjfrasca10@gmail.com")
    snap = source.fetch("AAPL")
    assert snap.cik == 320193
    assert snap.revenue > 0
    assert snap.accession_number
    assert snap.source == "SEC EDGAR"


@pytest.mark.live
def test_live_edgar_fetch_history_for_a_real_symbol() -> None:
    source = SecEdgarFundamentalsSource(user_agent="QuantForge research jjfrasca10@gmail.com")
    hist = source.fetch_history("AAPL")
    assert hist.cik == 320193
    assert len(hist.years) >= 3  # EDGAR carries many years of 10-K facts
    assert hist.years[-1].revenue > 0
    assert hist.accession_number


@pytest.mark.live
def test_live_edgar_history_populates_balance_sheet_line_items() -> None:
    # ADR-029 Layer 1: the new quality-factor line items must populate for a real large-cap.
    source = SecEdgarFundamentalsSource(user_agent="QuantForge research jjfrasca10@gmail.com")
    latest = source.fetch_history("AAPL").years[-1]
    assert latest.total_assets is not None and latest.total_assets > 0
    assert latest.total_current_assets is not None and latest.total_current_assets > 0
    assert latest.total_current_liabilities is not None and latest.total_current_liabilities > 0
    assert latest.gross_profit is not None and latest.gross_profit > 0
    assert latest.operating_cash_flow is not None and latest.operating_cash_flow > 0
    assert latest.retained_earnings is not None
    assert latest.total_equity is not None and latest.total_equity > 0
