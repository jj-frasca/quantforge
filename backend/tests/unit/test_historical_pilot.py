"""ADR452 financial kernel tests; constructed inputs are not source-conformance evidence."""

import importlib
from datetime import date

import pytest
from hypothesis import given
from hypothesis import strategies as st


def api():
    return importlib.import_module("app.research.cross_sectional.historical_pilot")


def test_explicit_original_filing_split_factor():
    module = api()
    assert (
        module.filing_basis_factor(date(2020, 3, 2), date(2026, 12, 8), ((date(2020, 8, 31), 4.0),))
        == 4.0
    )


@pytest.mark.parametrize("ratio", [-1.0, 1.0, 1.05, float("nan"), float("inf")])
def test_nonclean_observed_actions_refuse(ratio):
    with pytest.raises(ValueError, match="split"):
        api().filing_basis_factor(
            date(2020, 3, 2), date(2026, 12, 8), ((date(2020, 8, 31), ratio),)
        )


@given(st.sampled_from([2.0, 3.0, 4.0, 0.5]), st.integers(min_value=1, max_value=7))
def test_clean_actions_in_ambiguous_postfiling_week_refuse(ratio, days):
    from datetime import timedelta

    filed = date(2020, 3, 2)
    with pytest.raises(ValueError, match="ambiguous"):
        api().filing_basis_factor(
            filed, date(2026, 12, 8), ((filed + timedelta(days=days), ratio),)
        )


def test_zero_action_rows_are_no_event_and_prefiling_actions_do_not_rescale():
    assert (
        api().filing_basis_factor(
            date(2020, 3, 2),
            date(2026, 12, 8),
            ((date(2019, 8, 1), 2.0), (date(2020, 3, 3), 0.0), (date(2020, 8, 31), 4.0)),
        )
        == 4.0
    )


@pytest.fixture
def constructed(monkeypatch):
    """Stub only source binding to isolate financial geometry, not authentic documents."""
    import csv
    import gzip
    import hashlib
    import io
    from datetime import UTC, datetime
    from decimal import Decimal
    from pathlib import Path
    from types import SimpleNamespace
    from zoneinfo import ZoneInfo

    from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory
    from app.data.models import PriceBar

    module = api()
    path = Path(__file__).resolve().parents[3] / "docs/evidence/ADR-453/calendar/sessions.csv.gz"
    rows = csv.DictReader(io.StringIO(gzip.decompress(path.read_bytes()).decode()))
    calendar = tuple(datetime.fromisoformat(r["close_utc"]) for r in rows)
    securities = []
    originals = {}
    calls = []

    def prices(symbol, dates):
        bars = tuple(
            PriceBar(
                symbol=symbol,
                timestamp_utc=datetime.combine(
                    d, datetime.min.time(), ZoneInfo("America/New_York")
                ),
                open=Decimal(100),
                high=Decimal(100),
                low=Decimal(100),
                close=Decimal(100),
                adj_factor=Decimal(1),
                volume=1000,
                source="yfinance",
            )
            for d in dates
        )
        return module.PilotPrice(
            symbol,
            bars,
            (),
            date(2026, 12, 8),
            "constructed raw table and subset",
            datetime(2017, 1, 1, tzinfo=UTC),
            datetime(2026, 12, 9, tzinfo=UTC),
            "constructed-1",
            "a" * 40,
            datetime(2023, 1, 4, tzinfo=UTC),
        )

    for cik, symbol in enumerate(("QFA", "QFB", "QFC", "QFD", "QFE"), 1):
        snapshots = []
        for ordinal, filed in enumerate((date(2020, 3, 2), date(2021, 3, 2))):
            years = tuple(
                AnnualFundamentals(
                    fiscal_year=year,
                    period_end=date(year, 12, 31),
                    revenue=1000 + 100 * index,
                    net_income=100 + 10 * index,
                    eps=10 + index,
                    shares_diluted=10,
                    free_cash_flow=150 + 10 * index,
                    total_assets=2000 + 100 * index,
                    total_current_assets=400 + 10 * index,
                    total_current_liabilities=200,
                    long_term_debt=100,
                    gross_profit=400 + 20 * index,
                    operating_cash_flow=200 + 10 * index,
                    retained_earnings=500,
                    total_equity=1000,
                )
                for index, year in enumerate((2018 + ordinal, 2019 + ordinal))
            )
            history = FundamentalsHistory(
                symbol=symbol,
                cik=cik,
                entity_name=f"Constructed {symbol}",
                form="10-K",
                accession_number=f"constructed-{symbol}-{ordinal}",
                source_url="constructed://unit",
                years=years,
            )
            raw = f"constructed-{symbol}-{ordinal}".encode()
            original = SimpleNamespace(
                history=history,
                symbol=symbol,
                cik=cik,
                filed_date=filed,
                source_sha256=hashlib.sha256(raw).hexdigest(),
                audit_reference="constructed unit only",
                class_identity="ordinary class A",
                raw_title="Common shares",
                exchange="NYSE",
                common_class_kind="ordinary_common",
                exact_values=(),
                derivations=(),
            )
            originals[raw] = original
            snapshots.append(module.PilotSnapshot(raw, None, None))
        securities.append(
            module.PilotSecurity(
                symbol,
                cik,
                "3571",
                tuple(snapshots),
                prices(symbol, [t.date() for t in calendar]),
                "Conditional same class between observations",
                "Conditional complete vendor actions/prices",
            )
        )

    def verify(raw, identity, claim):
        calls.append(raw)
        return originals[raw]

    monkeypatch.setattr(module, "verify_original_claim", verify)
    bundle = module.PilotBundle(
        calendar,
        tuple(securities),
        prices("SPY", [t.date() for t in calendar if t.year >= 2021]),
        "sealed actual XNYS schedule; constructed financial test",
    )
    return module, bundle, originals, calls


def test_complete_ten_cells_two_independent_accounts_and_exact_flat_oracle(constructed):
    from fractions import Fraction

    module, bundle, _, calls = constructed
    result = module.evaluate_historical_pilot(bundle)
    assert len(calls) == 10
    assert len(result.observations) == 10
    assert len(result.validated_prices) == 6
    assert result.verdict == "NOT_SUPPORTED"
    assert result.financial_gates == "NOT MEASURED"
    assert result.economic_trials == result.source_attempts == 1
    assert result.related_episodes == 2
    for observation in result.observations:
        assert observation.information_cutoff < observation.execution_time
        assert observation.record.combined_score is not None
        assert observation.record.quality_score == observation.quality_components.score
        assert observation.record.value_score == observation.valuation_components.score
        assert all(y.price is None for y in observation.original_history.years)
        assert all(y.price == 100 for y in observation.priced_history.years)
        assert observation.quotes[-1].native_timestamp.hour == 5
        assert observation.quotes[-1].session_close.hour == 21
    for segment in result.segments:
        assert segment.selected == ("QFA",)
        assert len(segment.sessions) == 252
        for account in (segment.top_quintile, segment.eligible_equalweight, segment.spy):
            assert len(account.gross.equity) == len(account.net.equity) == 254
            assert account.gross.equity == (1.0,) * 254
            assert account.net.equity[0] == 1
            assert account.net.fees == pytest.approx(2 / 1001)
            assert account.net.turnover == pytest.approx(2000 / 1001)
            assert account.net.max_drawdown == pytest.approx(-2 / 1001)
            assert account.exposure == (0.0, *((1.0,) * 252), 0.0)
        exact = segment.exact_screen
        assert exact["screen_passed"] is False
        assert Fraction(exact["exact_net_returns"]["top_quintile"]) == Fraction(-2, 1001)
        assert Fraction(exact["exact_net_excess"]["SPY"]) == 0
        assert Fraction(exact["exact_net_excess"]["cash"]) == Fraction(-2, 1001)
    native = bundle.securities[0].prices.bars
    evidence = result.validated_prices[0]
    assert evidence.claim.bars is native
    assert any(bar.timestamp_utc.hour == 4 for bar in native)
    assert any("stale" in issue.check for issue in evidence.evidence.quality_report.issues)


@pytest.mark.parametrize(
    "case",
    [
        "missing_account",
        "missing_fiscal",
        "missing_cutoff",
        "duplicate_day",
        "wrong_symbol",
        "short_roster",
        "empty_assumption",
        "fake_calendar",
    ],
)
def test_invalid_evidence_refuses_before_any_account(constructed, monkeypatch, case):
    from dataclasses import replace
    from datetime import timedelta

    module, bundle, _, _ = constructed
    security = bundle.securities[0]
    prices = security.prices
    if case in {"missing_account", "missing_fiscal", "missing_cutoff"}:
        day = {
            "missing_account": date(2022, 8, 1),
            "missing_fiscal": date(2018, 12, 31),
            "missing_cutoff": date(2020, 12, 31),
        }[case]
        prices = replace(
            prices, bars=tuple(b for b in prices.bars if b.timestamp_utc.date() != day)
        )
    elif case == "duplicate_day":
        prices = replace(prices, bars=(prices.bars[0], *prices.bars))
    elif case == "wrong_symbol":
        prices = replace(
            prices, bars=(prices.bars[0].model_copy(update={"symbol": "OTHER"}), *prices.bars[1:])
        )
    elif case == "short_roster":
        bundle = replace(bundle, securities=bundle.securities[:-1])
    elif case == "empty_assumption":
        security = replace(security, class_continuity_assumption="")
    elif case == "fake_calendar":
        bundle = replace(
            bundle, calendar=(bundle.calendar[0] + timedelta(minutes=1), *bundle.calendar[1:])
        )
    if case not in {"short_roster", "fake_calendar"}:
        security = replace(security, prices=prices)
        bundle = replace(bundle, securities=(security, *bundle.securities[1:]))

    def forbidden(*args, **kwargs):
        pytest.fail("account must not precede complete evidence")

    monkeypatch.setattr(module, "funded_hold", forbidden)
    with pytest.raises(ValueError):
        module.evaluate_historical_pilot(bundle)


@pytest.mark.parametrize(
    "case", ["source_failure", "missing_operand", "future_original", "class_change", "none_score"]
)
def test_all_ten_source_score_cells_complete_before_accounts(constructed, monkeypatch, case):
    module, bundle, originals, _ = constructed
    # Corrupt the final issuer's second original: nine earlier cells cannot authorize accounts.
    raw = bundle.securities[-1].snapshots[1].raw_primary
    original = originals[raw]
    if case == "source_failure":
        verifier = module.verify_original_claim

        def fail_final(raw_primary, identity, claim):
            if raw_primary == raw:
                raise ValueError("constructed source contradiction")
            return verifier(raw_primary, identity, claim)

        monkeypatch.setattr(module, "verify_original_claim", fail_final)
    elif case == "missing_operand":
        year = original.history.years[-1].model_copy(update={"free_cash_flow": None})
        original.history = original.history.model_copy(
            update={"years": (*original.history.years[:-1], year)}
        )
    elif case == "future_original":
        original.filed_date = date(2021, 12, 31)
    elif case == "class_change":
        original.class_identity = "Other economic class"
    elif case == "none_score":
        scorer = module.compute_fundamental_record

        def none_final(history, *args, **kwargs):
            record = scorer(history, *args, **kwargs)
            if history.symbol == "QFE" and history.years[-1].fiscal_year == 2020:
                return record.model_copy(update={"combined_score": None})
            return record

        monkeypatch.setattr(module, "compute_fundamental_record", none_final)

    def forbidden(*args, **kwargs):
        pytest.fail("account must not precede complete financial evidence")

    monkeypatch.setattr(module, "funded_hold", forbidden)
    with pytest.raises(ValueError):
        module.evaluate_historical_pilot(bundle)


@pytest.mark.parametrize("both", [False, True])
def test_exact_independent_endpoint_oracle_requires_both_episodes(constructed, both):
    from dataclasses import replace
    from decimal import Decimal
    from fractions import Fraction

    module, bundle, _, _ = constructed
    security = bundle.securities[0]
    days = {date(2021, 1, 4)}
    if both:
        days.add(date(2022, 1, 3))
    bars = tuple(
        b.model_copy(
            update={
                "open": Decimal(50),
                "high": Decimal(50),
                "low": Decimal(50),
                "close": Decimal(50),
            }
        )
        if b.timestamp_utc.date() in days
        else b
        for b in security.prices.bars
    )
    security = replace(security, prices=replace(security.prices, bars=bars))
    result = module.evaluate_historical_pilot(
        replace(bundle, securities=(security, *bundle.securities[1:]))
    )
    first, second = result.segments
    assert first.selected == second.selected == ("QFA",)
    assert first.exact_screen["screen_passed"] is True
    assert second.exact_screen["screen_passed"] is both
    # Independent rational endpoint oracle: two dollars before funded liquidation.
    assert Fraction(first.exact_screen["exact_net_returns"]["top_quintile"]) == Fraction(997, 1001)
    assert Fraction(first.exact_screen["exact_net_returns"]["eligible_equalweight"]) == Fraction(
        989, 5005
    )
    assert result.verdict == ("SUPPORT" if both else "NOT_SUPPORTED")


def test_known_nonpositive_eps_fcf_remain_zero_components_without_percentile_requirement(
    constructed,
):
    module, bundle, originals, _ = constructed
    for original in originals.values():
        years = tuple(
            year.model_copy(update={"net_income": -100.0, "eps": -10.0, "free_cash_flow": -150.0})
            for year in original.history.years
        )
        original.history = original.history.model_copy(update={"years": years})
    result = module.evaluate_historical_pilot(bundle)
    assert len(result.observations) == 10
    for observation in result.observations:
        value = observation.valuation_components
        assert value.pe_percentile is None
        assert value.margin_of_safety == 0
        assert value.score is not None
        assert observation.record.combined_score is not None
        assert any("non-positive latest EPS" in flag for flag in observation.record.flags)
        assert any("non-positive DCF base" in flag for flag in observation.record.flags)


def test_later_original_cannot_change_first_episode_scores(constructed):
    module, bundle, originals, _ = constructed
    before = module.evaluate_historical_pilot(bundle)
    for security in bundle.securities:
        original = originals[security.snapshots[1].raw_primary]
        years = tuple(
            year.model_copy(update={"free_cash_flow": 350.0}) for year in original.history.years
        )
        original.history = original.history.model_copy(update={"years": years})
    after = module.evaluate_historical_pilot(bundle)
    first_before = [o for o in before.observations if o.filed_date.year == 2020]
    first_after = [o for o in after.observations if o.filed_date.year == 2020]
    assert first_before == first_after
    assert before.segments[0] == after.segments[0]


def test_complete_kernel_reverifies_real_binder_and_refuses_changed_original(
    constructed, monkeypatch
):
    from dataclasses import replace

    from tests.unit.test_historical_original import constructed_claim, constructed_submission

    from app.data.historical_original import extract_primary, verify_original_claim

    module, bundle, _, _ = constructed
    securities = []
    for security in bundle.securities:
        snapshots = []
        for latest in (2019, 2020):
            raw, identity, primary = constructed_submission(
                symbol=security.symbol, cik=security.cik, latest=latest, gross_derived=True
            )
            assert extract_primary(raw, identity).primary == primary
            claim = constructed_claim(primary, identity, symbol=security.symbol, gross_derived=True)
            snapshots.append(module.PilotSnapshot(primary, identity, claim))
        securities.append(replace(security, snapshots=tuple(snapshots)))
    bundle = replace(bundle, securities=tuple(securities))
    monkeypatch.setattr(module, "verify_original_claim", verify_original_claim)
    result = module.evaluate_historical_pilot(bundle)
    assert len(result.observations) == 10
    assert all(o.source_claim.primary_sha256 == o.source_sha256 for o in result.observations)
    assert all(o.source_exact_values and o.source_derivations for o in result.observations)
    assert all(o.original_history.years[-1].gross_profit == 40 for o in result.observations)
    final = bundle.securities[-1]
    snapshot = replace(final.snapshots[1], raw_primary=final.snapshots[1].raw_primary + b" ")
    altered = replace(final, snapshots=(final.snapshots[0], snapshot))

    def forbidden(*args, **kwargs):
        pytest.fail("changed source bytes must refuse before accounts")

    monkeypatch.setattr(module, "funded_hold", forbidden)
    with pytest.raises(ValueError, match=r"SHA|hash|bytes"):
        module.evaluate_historical_pilot(
            replace(bundle, securities=(*bundle.securities[:-1], altered))
        )


@given(st.sampled_from([2.0, 3.0, 4.0, 0.5]), st.integers(min_value=1, max_value=10000))
def test_filing_price_split_invariance_uses_same_factor_for_both_quotes(ratio, price):
    from datetime import UTC, datetime
    from decimal import Decimal

    from app.data.models import PriceBar

    module = api()
    # The vendor's backwards-adjusted rawClose proxy has divided both quotes by the
    # same later split; the explicit original filing factor restores original units.
    bar = PriceBar(
        symbol="QFA",
        timestamp_utc=datetime(2020, 12, 31, 5, tzinfo=UTC),
        open=Decimal(price),
        high=Decimal(price),
        low=Decimal(price),
        close=Decimal(price),
        adj_factor=Decimal(str(ratio)),
        volume=1,
        source="yfinance",
    )
    factor = module.filing_basis_factor(
        date(2020, 3, 2), date(2026, 12, 8), ((date(2020, 8, 31), ratio),)
    )
    quote = module._quote(bar, datetime(2020, 12, 31, 21, tzinfo=UTC), factor, "decision")
    assert quote.filing_basis_price == pytest.approx(price)
    assert bar.close == Decimal(price)  # Canonical return price remains unchanged.


def test_only_required_quote_union_is_mandatory_and_titles_can_change_with_same_class(constructed):
    from dataclasses import replace

    module, bundle, originals, _ = constructed
    required = {t.date() for t in bundle.calendar if t.date() >= date(2021, 1, 4)}
    required.update(
        (date(2020, 12, 31), date(2021, 12, 31), date(2018, 12, 31), date(2019, 12, 31))
    )
    securities = []
    for security in bundle.securities:
        # Par-value disclosure changes are not proof of a class change.
        originals[security.snapshots[1].raw_primary].raw_title = "Common shares, changed par value"
        prices = replace(
            security.prices,
            bars=tuple(b for b in security.prices.bars if b.timestamp_utc.date() in required),
        )
        securities.append(replace(security, prices=prices))
    result = module.evaluate_historical_pilot(replace(bundle, securities=tuple(securities)))
    assert len(result.observations) == 10
    assert len(result.validated_prices[0].claim.bars) == 507
    assert {o.raw_title for o in result.observations} == {
        "Common shares",
        "Common shares, changed par value",
    }
