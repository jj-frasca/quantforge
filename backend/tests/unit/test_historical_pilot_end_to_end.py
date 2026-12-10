"""Constructed full SGML/canonical financial path; no real issuer or vendor evidence."""

import importlib
from fractions import Fraction

import pytest

from app.data.historical_original import cover_admission_packet, verify_original_claim
from app.research.cross_sectional.historical_capture import parse_index, select_candidates
from app.research.cross_sectional.historical_pilot import evaluate_historical_pilot


@pytest.fixture(scope="module")
def captured():
    return importlib.import_module("tests.fixtures.historical_pilot").constructed_historical_pilot()


def test_twenty_header_packets_freeze_first_five_then_evaluate_ten_originals(captured):
    assert len(captured.original_submissions) == 20
    assert len(captured.update_submissions) == 5
    candidates = select_candidates(captured.daily_index, set())
    assert len(candidates) == 20
    packets = [cover_admission_packet(s.raw, s.identity) for s in captured.original_submissions]
    assert [p.cik for p in packets] == [r["cik"] for r in candidates]
    assert len({p.accession for p in packets}) == 20
    assert all(p.sic == "3571" for p in packets)
    assert all(not hasattr(p, "history") and not hasattr(p, "primary") for p in packets)
    financial_concepts = {
        "Revenues",
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "NetIncomeLoss",
        "GrossProfit",
        "Assets",
        "EarningsPerShareDiluted",
    }
    assert all(not financial_concepts.intersection(f.concept for f in p.facts) for p in packets)
    # Freeze identities on cover-only packets before inspecting claims/annual operands.
    frozen = tuple(p.cik for p in packets[:5])
    assert frozen == tuple(s.cik for s in captured.bundle.securities)
    assert len(parse_index(captured.quarterly_index)) == 5
    for security in captured.bundle.securities:
        for snapshot in security.snapshots:
            original = verify_original_claim(
                snapshot.raw_primary, snapshot.identity, snapshot.claim
            )
            assert original.cik in frozen
            assert len(original.history.years) == 2
            assert original.exact_values and original.derivations
    result = evaluate_historical_pilot(captured.bundle)
    assert len(result.observations) == 10
    assert [s.selected for s in result.segments] == [("QFS001",), ("QFS001",)]
    assert result.verdict == "NOT_SUPPORTED"
    assert result.financial_gates == "NOT MEASURED"
    for segment in result.segments:
        assert len(segment.sessions) == 252
        for account in (segment.top_quintile, segment.eligible_equalweight, segment.spy):
            assert len(account.gross.equity) == len(account.net.equity) == 254
            assert account.net.fees == pytest.approx(2 / 1001)
        assert Fraction(segment.exact_screen["exact_net_returns"]["top_quintile"]) == Fraction(
            -2, 1001
        )
        assert Fraction(segment.exact_screen["exact_net_excess"]["SPY"]) == 0


def test_preserved_wide_vendor_prices_are_not_canonicalized_after_historical_end(captured):
    symbol = captured.bundle.securities[0].symbol
    whole_table = captured.vendor_tables[symbol]
    assert whole_table.iloc[-1]["Close"] == 999999.0
    result = evaluate_historical_pilot(captured.bundle)
    for evidence in result.validated_prices:
        assert all(b.close == 100 for b in evidence.claim.bars)
        assert all(
            b.timestamp_utc < evidence.claim.historical_processing_end for b in evidence.claim.bars
        )
        assert (
            len(evidence.evidence.quality_report.issues) > 0
        )  # Warnings are retained, not repaired.
        assert evidence.evidence.quality_report.passed
    assert captured.vendor_tables[symbol].equals(whole_table)
    assert len(captured.sec_payloads) == 28  # Index+20, current identity+quarterly index+5.
