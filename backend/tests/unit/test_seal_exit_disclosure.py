from datetime import UTC, datetime, timedelta

import pytest

from app.research.cross_sectional.seal_exit_disclosure import (
    ExitFiling,
    classify,
    equity_class,
    exit_filings,
)

SEAL = datetime(2026, 12, 8, 8, 15, tzinfo=UTC)


def _submissions(*rows: tuple[str, str, str, str]) -> dict[str, object]:
    return {
        "cik": 874761,
        "filings": {
            "recent": {
                "form": [r[0] for r in rows],
                "items": [r[1] for r in rows],
                "acceptanceDateTime": [r[2] for r in rows],
                "accessionNumber": [r[3] for r in rows],
            }
        },
    }


def _filing(form: str, items: str = "", day: int = 2, accession: str = "a") -> ExitFiling:
    return ExitFiling(form, items, datetime(2026, 12, day, 16, tzinfo=UTC), accession)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Common Stock", "equity"),
        ("Common Stock, par value $0.01 per share", "equity"),
        ("Class A Ordinary Shares", "equity"),
        ("Shares of Beneficial Interest", "equity"),
        ("4.875% Senior Notes due 2031", "other"),
        ("Depositary Shares, each representing 1/1000th of a share of Preferred Stock", "other"),
        ("Warrants to purchase Common Stock", "other"),
        ("Equity Units", "unclear"),
        ("", "unclear"),
    ],
)
def test_equity_class(text: str, expected: str) -> None:
    assert equity_class(text) == expected


def test_exit_filings_keeps_only_exit_forms_accepted_before_the_seal() -> None:
    subs = _submissions(
        ("15-12G", "", "2026-12-14T11:00:53.000Z", "late"),
        ("25-NSE", "", "2026-12-02T16:05:12.000Z", "nse"),
        ("8-K", "2.01,3.01,5.01", "2026-12-02T12:00:00.000Z", "eightk"),
        ("8-K", "2.02,9.01", "2026-11-01T12:00:00.000Z", "earnings"),
        ("4", "", "2026-12-04T11:04:38.000Z", "insider"),
        ("25", "", "2025-01-01T12:00:00.000Z", "too-old"),
    )
    found = exit_filings(subs, SEAL, lookback=timedelta(days=365))
    assert [f.accession for f in found] == ["eightk", "nse"]


def test_exit_filings_treats_seal_instant_as_exclusive() -> None:
    subs = _submissions(("25", "", "2026-12-08T08:15:00.000Z", "at-seal"))
    assert exit_filings(subs, SEAL, lookback=timedelta(days=30)) == []


def test_exit_filings_refuses_misaligned_columns() -> None:
    subs = _submissions(("25", "", "2026-12-02T16:05:12.000Z", "x"))
    recent = subs["filings"]["recent"]  # type: ignore[index]
    recent["items"] = []
    with pytest.raises(ValueError, match="aligned"):
        exit_filings(subs, SEAL, lookback=timedelta(days=30))


def test_classify_equity_removal() -> None:
    d = classify(1, 1, [_filing("25-NSE", accession="n")], {"n": "Common Stock"})
    assert d.category == "equity_removal_filed"


def test_classify_debt_only_removal_is_not_an_exit() -> None:
    d = classify(1, 1, [_filing("25", accession="n")], {"n": "1.375% Notes due 2026"})
    assert d.category == "none"
    assert d.filings == ("25 n 2026-12-02T16:00:00Z other: 1.375% Notes due 2026",)


def test_classify_unread_or_unclear_removal_is_unknown() -> None:
    assert classify(1, 1, [_filing("25", accession="n")], {}).category == "unknown"
    unclear = classify(1, 1, [_filing("25", accession="n")], {"n": "Units"})
    assert unclear.category == "unknown"


def test_classify_same_symbol_successor_wins_over_everything() -> None:
    d = classify(1, 2, [_filing("25", accession="n")], {"n": "Common Stock"})
    assert d.category == "same_symbol_successor"


def test_classify_symbol_missing_from_map_without_filings_is_unknown() -> None:
    assert classify(1, None, [], {}).category == "unknown"


def test_classify_notice_alone() -> None:
    assert classify(1, 1, [_filing("8-K", "3.01")], {}).category == "notice_only"
    assert classify(1, 1, [_filing("15-12B")], {}).category == "notice_only"


def test_classify_acquirer_side_2_01_alone_is_not_a_notice() -> None:
    assert classify(1, 1, [_filing("8-K", "2.01,9.01")], {}).category == "none"


def test_classify_nothing() -> None:
    assert classify(1, 1, [], {}).category == "none"


def test_classify_labels_an_unread_removal_class() -> None:
    d = classify(1, 1, [_filing("25", accession="n")], {})
    assert d.filings == ("25 n 2026-12-02T16:00:00Z class unread",)


def test_exit_filings_keeps_new_exchange_registrations() -> None:
    subs = _submissions(
        ("25", "", "2026-11-16T16:30:00.000Z", "issuer25"),
        ("8-A12B", "", "2026-11-16T16:10:00.000Z", "eight-a"),
    )
    found = exit_filings(subs, SEAL, lookback=timedelta(days=365))
    assert [f.accession for f in found] == ["eight-a", "issuer25"]


def test_classify_issuer_removal_pair_is_only_a_possible_transfer() -> None:
    filings = [_filing("8-K", "3.01", day=1), _filing("8-A12B", accession="r"), _filing("25")]
    d = classify(1, 1, filings, {})
    assert d.category == "possible_venue_transfer"


def test_classify_equity_removal_pair_is_only_a_possible_transfer() -> None:
    filings = [_filing("8-A12B", accession="r"), _filing("25", accession="n")]
    assert classify(1, 1, filings, {"n": "Common Stock"}).category == "possible_venue_transfer"


def test_classify_registration_more_than_three_days_away_does_not_pair() -> None:
    filings = [_filing("8-A12B", day=1, accession="r"), _filing("25", day=5, accession="n")]
    assert classify(1, 1, filings, {}).category == "unknown"


def test_classify_exchange_filed_25_nse_never_pairs_as_a_transfer() -> None:
    filings = [_filing("8-A12B", accession="r"), _filing("25-NSE", accession="n")]
    assert classify(1, 1, filings, {"n": "Common Stock"}).category == "equity_removal_filed"


def test_classify_an_unpaired_equity_removal_outranks_a_transfer() -> None:
    filings = [
        _filing("8-A12B", day=1, accession="r"),
        _filing("25", day=1, accession="t"),
        _filing("25-NSE", day=6, accession="n"),
    ]
    d = classify(1, 1, filings, {"n": "Common Stock"})
    assert d.category == "equity_removal_filed"


def test_classify_registration_alone_is_not_an_exit() -> None:
    assert classify(1, 1, [_filing("8-A12B", accession="r")], {}).category == "none"


def test_classify_paired_debt_removal_is_not_a_transfer() -> None:
    filings = [_filing("8-A12B", accession="r"), _filing("25", accession="n")]
    assert classify(1, 1, filings, {"n": "2.5% Notes due 2030"}).category == "none"


@pytest.mark.parametrize("removal_class", [None, "Common Stock", "Units"])
def test_classify_nearby_registration_only_supports_possible_transfer(
    removal_class: str | None,
) -> None:
    filings = [_filing("8-A12B", accession="r"), _filing("25", accession="n")]
    # Same issuer/time does not link the registration's security to the removal.
    classes = {"r": "2.5% Notes due 2030"}
    if removal_class is not None:
        classes["n"] = removal_class
    disclosure = classify(1, 1, filings, classes)
    assert disclosure.category == "possible_venue_transfer"
    assert "Notes due 2030" in disclosure.filings[0]
    assert ("class unread" if removal_class is None else removal_class) in disclosure.filings[1]


def test_exit_filings_keeps_successor_issuer_8ks() -> None:
    subs = _submissions(
        ("8-K12B", "3.01,3.03,5.03", "2026-09-10T12:00:00.000Z", "succ-b"),
        ("8-K12G3", "", "2026-09-11T12:00:00.000Z", "succ-g"),
        ("25-NSE", "", "2026-09-18T12:00:00.000Z", "nse"),
    )
    found = exit_filings(subs, SEAL, lookback=timedelta(days=365))
    assert [f.accession for f in found] == ["succ-b", "succ-g", "nse"]


@pytest.mark.parametrize("form", ["8-K12B", "8-K12G3"])
def test_classify_equity_removal_after_successor_8k_is_possible_succession(form: str) -> None:
    filings = [_filing(form, day=1, accession="s"), _filing("25-NSE", day=9, accession="n")]
    d = classify(1, 1, filings, {"n": "Common Stock"})
    assert d.category == "possible_issuer_succession"


def test_classify_successor_8k_more_than_thirty_days_before_does_not_pair() -> None:
    filings = [
        ExitFiling("8-K12B", "", datetime(2026, 10, 1, 16, tzinfo=UTC), "s"),
        _filing("25-NSE", day=2, accession="n"),
    ]
    assert classify(1, 1, filings, {"n": "Common Stock"}).category == "equity_removal_filed"


def test_classify_successor_8k_after_the_removal_does_not_pair() -> None:
    filings = [_filing("25-NSE", day=1, accession="n"), _filing("8-K12B", day=3, accession="s")]
    assert classify(1, 1, filings, {"n": "Common Stock"}).category == "equity_removal_filed"


def test_classify_unpaired_equity_removal_outranks_a_succession() -> None:
    filings = [
        ExitFiling("25-NSE", "", datetime(2026, 9, 1, 16, tzinfo=UTC), "old"),
        _filing("8-K12B", day=1, accession="s"),
        _filing("25-NSE", day=2, accession="n"),
    ]
    d = classify(1, 1, filings, {"old": "Common Stock", "n": "Common Stock"})
    assert d.category == "equity_removal_filed"


def test_classify_successor_8k_alone_or_with_debt_removal_is_not_an_exit() -> None:
    assert classify(1, 1, [_filing("8-K12B", accession="s")], {}).category == "none"
    filings = [_filing("8-K12B", day=1, accession="s"), _filing("25", day=2, accession="n")]
    assert classify(1, 1, filings, {"n": "2.5% Notes due 2030"}).category == "none"


def test_classify_same_symbol_successor_outranks_possible_succession() -> None:
    filings = [_filing("8-K12B", day=1, accession="s"), _filing("25-NSE", day=2, accession="n")]
    assert classify(1, 2, filings, {"n": "Common Stock"}).category == "same_symbol_successor"


@pytest.mark.parametrize("form", ["8-K12B", "8-K12G3"])
@pytest.mark.parametrize("days", [0, 8, 30, 31])
def test_classify_one_equity_removal_matching_both_registrations(form: str, days: int) -> None:
    removal = _filing("25", accession="n")
    succession = ExitFiling(form, "", removal.accepted - timedelta(days=days), "s")
    filings = [succession, _filing("8-A12B", day=1, accession="r"), removal]
    result = classify(1, 1, filings, {"n": "Common Stock"})
    expected = "possible_issuer_succession" if days <= 30 else "possible_venue_transfer"
    assert result.category == expected
    assert result.filings == (succession.label(), filings[1].label(), removal.label("Common Stock"))


@pytest.mark.parametrize(
    ("classes", "expected"),
    [
        ({}, "possible_venue_transfer"),
        ({"n": "Units"}, "possible_venue_transfer"),
        ({"n": "Notes due 2030"}, "none"),
    ],
)
def test_classify_overlap_requires_read_equity_for_succession(
    classes: dict[str, str], expected: str
) -> None:
    filings = [
        _filing("8-K12B", accession="s"),
        _filing("8-A12B", accession="r"),
        _filing("25", accession="n"),
    ]
    assert classify(1, 1, filings, classes).category == expected
