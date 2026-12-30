"""ADR431: full constructed source-to-score-to-funded-account oracle."""

from fractions import Fraction

import pytest


@pytest.mark.long(30)
def test_complete_original_source_panel_funds_two_flat_segments() -> None:
    from tests.fixtures.synthetic.original_panel import constructed_panel_bundle

    from app.research.cross_sectional.original_filing_panel import evaluate_original_filing_panel

    result = evaluate_original_filing_panel(constructed_panel_bundle())
    assert len(result.segments) == 2
    for segment in result.segments:
        exact = segment.exact_screen
        for name in ("top_quintile", "eligible_equalweight", "SPY"):
            assert Fraction(exact["exact_net_returns"][name]) == Fraction(-2, 1001)
        assert exact["exact_net_returns"]["cash"] == "0"
        assert exact["exact_net_excess"]["eligible_equalweight"] == "0"
        assert exact["exact_net_excess"]["SPY"] == "0"
        assert Fraction(exact["exact_net_excess"]["cash"]) == Fraction(-2, 1001)
        assert exact["screen_passed"] is False


@pytest.mark.long(30)
def test_complete_panel_keeps_source_lineage_and_exact_disclosure_boundary() -> None:
    from tests.fixtures.synthetic.original_panel import constructed_panel_bundle

    from app.research.cross_sectional.original_filing_panel import evaluate_original_filing_panel

    bundle = constructed_panel_bundle()
    result = evaluate_original_filing_panel(bundle)
    assert len(result.observations) == 5 * 504
    assert result.financial_gates == "NOT MEASURED"
    assert result.alpha_improved is False
    assert tuple(s.selected for s in result.segments) == (("QFA",), ("QFE",))
    by_symbol = {
        symbol: [o for o in result.observations if o.symbol == symbol]
        for symbol in ("QFA", "QFB", "QFC", "QFD", "QFE")
    }
    for security in bundle.securities:
        symbol = security.prices.symbol
        path = by_symbol[symbol]
        baseline, later = security.filings
        assert path[235].source_sha256 == baseline.sha256
        assert path[236].source_sha256 == later.sha256
        assert path[236].information_cutoff == bundle.evaluation_sessions[235]
        assert path[236].execution_time == bundle.evaluation_sessions[236]
        for observation in path:
            assert observation.record.combined_score is not None
            assert observation.information_cutoff < observation.execution_time
            assert observation.record.history_citation is not None
            assert observation.record.history_citation.accession_number in (
                baseline.accession,
                later.accession,
            )
            assert all(year.price is None for year in observation.original_history.years)
            assert all(year.price == 100 for year in observation.priced_history.years)
    assert len(result.segments[0].sessions) == len(result.segments[1].sessions) == 252
    assert set(result.segments[0].sessions).isdisjoint(result.segments[1].sessions)
    assert all(segment.top_quintile.equity[0] == 1 for segment in result.segments)


@pytest.mark.long(30)
def test_later_original_fact_change_cannot_rewrite_earlier_scores_or_account() -> None:
    import hashlib
    from dataclasses import replace

    from tests.fixtures.synthetic.original_panel import constructed_panel_bundle

    from app.research.cross_sectional.original_filing_panel import evaluate_original_filing_panel

    bundle = constructed_panel_bundle()
    before = evaluate_original_filing_panel(bundle)
    security = bundle.securities[-1]
    later = security.filings[-1]
    original = b'">800</us-gaap:GrossProfit>'
    assert later.document.count(original) == 1
    document = later.document.replace(original, b'">900</us-gaap:GrossProfit>')
    changed = later.model_copy(
        update={"document": document, "sha256": hashlib.sha256(document).hexdigest()}
    )
    altered = replace(security, filings=(*security.filings[:-1], changed))
    after = evaluate_original_filing_panel(
        replace(bundle, securities=(*bundle.securities[:-1], altered))
    )
    early_before = tuple(
        o for o in before.observations if o.execution_time <= bundle.evaluation_sessions[235]
    )
    early_after = tuple(
        o for o in after.observations if o.execution_time <= bundle.evaluation_sessions[235]
    )
    assert early_before == early_after
    assert before.segments[0] == after.segments[0]
    old_quality = before.observations[-1].record.quality_score
    new_quality = after.observations[-1].record.quality_score
    assert old_quality is not None and new_quality is not None
    assert new_quality > old_quality


def test_constructed_calendar_preserves_predeclared_21utc_closes() -> None:
    from tests.fixtures.synthetic.original_panel import constructed_panel_bundle

    bundle = constructed_panel_bundle()
    assert all((t.hour, t.minute, t.second) == (21, 0, 0) for t in bundle.calendar)
    assert all((t.hour, t.minute, t.second) == (21, 0, 0) for t in bundle.evaluation_sessions)
