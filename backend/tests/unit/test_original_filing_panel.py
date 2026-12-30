"""ADR431: original-source causal panels and independently funded accounts."""

import importlib
from datetime import date

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st


def test_panel_refuses_a_geometry_other_than_504_closes() -> None:
    panel = importlib.import_module("app.research.cross_sectional.original_filing_panel")
    benchmark = panel.PriceEvidence("SPY", (), (), date(2024, 1, 1), "synthetic")
    bundle = panel.OriginalPanelBundle((), (), (), benchmark, "synthetic complete calendar")
    with pytest.raises(ValueError, match="504"):
        panel.evaluate_original_filing_panel(bundle)


@pytest.fixture(scope="module")
def bundle():
    from tests.fixtures.synthetic.original_panel import constructed_panel_bundle

    return constructed_panel_bundle()


@pytest.fixture(scope="module")
def result(bundle):
    panel = importlib.import_module("app.research.cross_sectional.original_filing_panel")
    return panel.evaluate_original_filing_panel(bundle)


def test_complete_panel_keeps_all_prior_close_scores_and_both_funded_accounts(result) -> None:
    from fractions import Fraction

    assert len(result.observations) == 5 * 504
    assert [s.selected for s in result.segments] == [("QFA",), ("QFE",)]
    assert len(result.prices) == 6
    assert result.financial_gates == "NOT MEASURED" and not result.alpha_improved
    for observation in result.observations:
        assert observation.information_cutoff < observation.execution_time
        assert observation.record.combined_score is not None
        assert observation.source_sha256 in result.filing_hashes
    for segment in result.segments:
        assert len(segment.sessions) == 252
        assert len(segment.top_quintile.equity) == 254
        assert segment.top_quintile.equity[0] == 1
        assert segment.top_quintile.fees == pytest.approx(2 / 1001)
        assert segment.top_quintile.turnover == pytest.approx(2000 / 1001)
        assert segment.top_quintile.max_drawdown == pytest.approx(-2 / 1001)
        assert segment.exposure == (0.0, *((1.0,) * 252), 0.0)
        assert segment.exact_screen["screen_passed"] is False
        assert Fraction(segment.exact_screen["exact_net_returns"]["top_quintile"]) == Fraction(
            -2, 1001
        )
        assert Fraction(segment.exact_screen["exact_net_excess"]["SPY"]) == 0
        assert Fraction(segment.exact_screen["exact_net_excess"]["cash"]) == Fraction(-2, 1001)


@pytest.mark.parametrize(
    "case,match",
    [
        ("missing_bar", "calendar coverage"),
        ("wrong_symbol", "quality"),
        ("no_inventory", "inventory"),
        ("no_continuity", "continuity"),
        ("short_audit", "basis vintage"),
        ("old_vintage", "vintage"),
        ("split", "disposition"),
        ("bad_event_hash", "event bytes"),
        ("missing_event_reference", "event bytes"),
        ("duplicate_cik", "unique"),
        ("no_filings", "filing"),
        ("duplicate_filing", "duplicate filing"),
        ("no_eligible_filing", "eligible"),
        ("missing_calendar_assertion", "calendar"),
        ("nonconsecutive_evaluation", "consecutive"),
        ("bad_benchmark", "benchmark"),
        ("fewer_issuers", "five"),
    ],
)
def test_invalid_complete_object_refuses_before_any_account(
    bundle, monkeypatch, case: str, match: str
) -> None:
    from dataclasses import replace
    from datetime import timedelta

    panel = importlib.import_module("app.research.cross_sectional.original_filing_panel")
    security = bundle.securities[0]
    if case == "missing_bar":
        security = replace(
            security, prices=replace(security.prices, bars=security.prices.bars[:-1])
        )
    elif case == "wrong_symbol":
        bars = security.prices.bars
        bad = bars[0].model_copy(update={"symbol": "WRONG"})
        security = replace(security, prices=replace(security.prices, bars=(bad, *bars[1:])))
    elif case == "no_inventory":
        security = replace(security, audit=replace(security.audit, inventory_complete=False))
    elif case == "no_continuity":
        security = replace(security, audit=replace(security.audit, continuity_assumption=""))
    elif case == "short_audit":
        security = replace(
            security,
            audit=replace(
                security.audit,
                span_end=security.audit.adjustment_basis_vintage - timedelta(days=1),
            ),
        )
    elif case == "old_vintage":
        security = replace(
            security,
            prices=replace(
                security.prices,
                adjustment_basis_vintage=security.prices.expected_sessions[-1].date()
                - timedelta(days=1),
            ),
        )
    elif case in {"split", "bad_event_hash", "missing_event_reference"}:
        event = security.audit.events[0]
        changes = {
            "split": {"disposition": "SPLIT"},
            "bad_event_hash": {"sha256": "0" * 64},
            "missing_event_reference": {"audit_reference": ""},
        }
        security = replace(
            security, audit=replace(security.audit, events=(replace(event, **changes[case]),))
        )
    elif case == "duplicate_cik":
        altered = replace(bundle, securities=(security, security, *bundle.securities[2:]))
    elif case == "no_filings":
        security = replace(security, filings=())
    elif case == "duplicate_filing":
        security = replace(security, filings=(*security.filings, security.filings[0]))
    elif case == "no_eligible_filing":
        security = replace(security, filings=(security.filings[-1],))
    elif case == "missing_calendar_assertion":
        altered = replace(bundle, calendar_complete_assertion="")
    elif case == "nonconsecutive_evaluation":
        sessions = bundle.evaluation_sessions
        altered = replace(bundle, evaluation_sessions=(sessions[1], sessions[0], *sessions[2:]))
        match = "ordered"
    elif case == "bad_benchmark":
        altered = replace(bundle, benchmark=replace(bundle.benchmark, symbol="BAD"))
    elif case == "fewer_issuers":
        altered = replace(bundle, securities=bundle.securities[:-1])
    if case not in {
        "duplicate_cik",
        "missing_calendar_assertion",
        "nonconsecutive_evaluation",
        "bad_benchmark",
        "fewer_issuers",
    }:
        altered = replace(bundle, securities=(security, *bundle.securities[1:]))

    def no_account(*args, **kwargs):
        pytest.fail("invalid evidence reached economics")

    monkeypatch.setattr(panel, "funded_hold", no_account)
    with pytest.raises(ValueError, match=match):
        panel.evaluate_original_filing_panel(altered)


def test_actual_original_claim_is_revalidated_at_panel_boundary(bundle, monkeypatch) -> None:
    from dataclasses import replace

    panel = importlib.import_module("app.research.cross_sectional.original_filing_panel")
    security = bundle.securities[0]
    claim = security.filings[0].model_copy(update={"sha256": "0" * 64})
    security = replace(security, filings=(claim, *security.filings[1:]))
    altered = replace(bundle, securities=(security, *bundle.securities[1:]))
    with pytest.raises(ValueError):
        panel.evaluate_original_filing_panel(altered)


def test_predeclared_quote_calendar_cannot_drop_a_historical_session(bundle) -> None:
    from dataclasses import replace

    panel = importlib.import_module("app.research.cross_sectional.original_filing_panel")
    security = bundle.securities[0]
    prices = security.prices
    # A declared omission in both arrays must not disguise an incomplete source range.
    prices = replace(
        prices,
        bars=(*prices.bars[:10], *prices.bars[11:]),
        expected_sessions=(*prices.expected_sessions[:10], *prices.expected_sessions[11:]),
    )
    security = replace(security, prices=prices)
    altered = replace(bundle, securities=(security, *bundle.securities[1:]))
    with pytest.raises(ValueError, match="contiguous quote"):
        panel.evaluate_original_filing_panel(altered)


@pytest.mark.parametrize("index", [0, 235, 236, 252, 503])
def test_exact_five_complete_session_eligibility_boundary(bundle, result, index: int) -> None:
    observations = [o for o in result.observations if o.symbol == "QFE"]
    expected = bundle.securities[-1].filings[0 if index < 236 else 1]
    assert observations[index].source_sha256 == expected.sha256
    assert observations[index].filed_date == expected.filed_date


def test_future_filing_fact_perturbation_preserves_prior_scores_and_first_selection(
    bundle, result
) -> None:
    from dataclasses import replace

    from tests.fixtures.synthetic.original_panel import constructed_filing

    panel = importlib.import_module("app.research.cross_sectional.original_filing_panel")
    before = result
    security = bundle.securities[-1]
    changed = constructed_filing(
        "QFE", 5, updated=True, filed_date=security.filings[-1].filed_date, improved=False
    )
    security = replace(security, filings=(security.filings[0], changed))
    after = panel.evaluate_original_filing_panel(
        replace(bundle, securities=(*bundle.securities[:-1], security))
    )
    prior_before = [
        o for o in before.observations if o.execution_time <= bundle.evaluation_sessions[235]
    ]
    prior_after = [
        o for o in after.observations if o.execution_time <= bundle.evaluation_sessions[235]
    ]
    assert prior_before == prior_after
    assert before.segments[0] == after.segments[0]
    assert before.segments[1].selected == ("QFE",)
    assert after.segments[1].selected == ("QFA",)


@pytest.mark.long(130)
# Five full panels: 55 s alone, over the 300 s hang limit when a second gate shares the machine.
@pytest.mark.timeout(1200)
@given(
    exit_price=st.integers(min_value=50, max_value=150),
    filed_index=st.integers(min_value=225, max_value=235),
)
@settings(max_examples=5)
def test_actual_account_cost_and_terminal_wealth_fraction_oracle(
    bundle, exit_price: int, filed_index: int
) -> None:
    from dataclasses import replace
    from decimal import Decimal
    from fractions import Fraction

    panel = importlib.import_module("app.research.cross_sectional.original_filing_panel")
    terminal = bundle.evaluation_sessions[-1]

    def changed(claim):
        bars = tuple(
            b.model_copy(update={k: Decimal(exit_price) for k in ("open", "high", "low", "close")})
            if b.timestamp_utc == terminal
            else b
            for b in claim.bars
        )
        return replace(claim, bars=bars)

    altered = replace(
        bundle,
        securities=tuple(replace(s, prices=changed(s.prices)) for s in bundle.securities),
        benchmark=changed(bundle.benchmark),
    )
    security = altered.securities[-1]
    changed_filing = security.filings[-1].model_copy(
        update={"filed_date": altered.evaluation_sessions[filed_index].date()}
    )
    security = replace(security, filings=(security.filings[0], changed_filing))
    altered = replace(altered, securities=(*altered.securities[:-1], security))
    result = panel.evaluate_original_filing_panel(altered)
    observations = [o for o in result.observations if o.symbol == "QFE"]
    # Five whole sessions AFTER filing, then one preceding-close execution lag.
    assert observations[filed_index + 5].source_sha256 == security.filings[0].sha256
    assert observations[filed_index + 5].filed_date == security.filings[0].filed_date
    assert observations[filed_index + 6].filed_date == changed_filing.filed_date
    account = result.segments[-1]
    exact = Fraction(exit_price, 100) * Fraction(999, 1001) - 1
    assert Fraction(account.exact_screen["exact_net_returns"]["top_quintile"]) == exact
    assert Fraction(account.exact_screen["exact_net_excess"]["eligible_equalweight"]) == 0
    assert Fraction(account.exact_screen["exact_net_excess"]["SPY"]) == 0
    assert account.top_quintile.net_return == pytest.approx(float(exact))
    assert account.top_quintile.net_return < account.top_quintile.gross_return
    assert account.top_quintile.fees == pytest.approx(
        float(Fraction(1, 1001) + Fraction(exit_price, 100100))
    )
