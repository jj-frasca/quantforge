"""Read-only source attribution for the capital command."""

import json
from datetime import date, timedelta

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts.company_dossier import main

from app.research.equity.capital_amortization import amortization_audit
from app.research.equity.capital_returns import capital_years

TAG = "AmortizationOfIntangibleAssets"


def row(start, end, amount, accession="original", filed="2022-08-01"):
    return {
        "start": start,
        "end": end,
        "val": amount,
        "accn": accession,
        "filed": filed,
        "form": "10-K",
    }


def example(stub):
    spans = [
        ("2019-05-01", "2020-04-30"),
        ("2020-05-01", "2021-04-30"),
        ("2021-07-01", "2022-06-30"),
    ]
    flows = [row(a, b, 100_000_000) for a, b in spans]
    charges = [
        row(*spans[1], 83_400_000),
        row(*spans[1], 61_100_000, "later", "2024-08-01"),
        row(*spans[2], 0),
    ]
    if stub:
        charges.append(row("2021-05-01", "2021-06-30", 13_800_000))
    tags = {
        "OperatingIncomeLoss": flows,
        "StockholdersEquity": [{k: v for k, v in r.items() if k != "start"} for r in flows],
        TAG: charges,
    }
    return {
        "entityName": "Example",
        "cik": 1,
        "facts": {"us-gaap": {t: {"units": {"USD": rows}} for t, rows in tags.items()}},
    }


@pytest.mark.parametrize("stub", [True, False])
def test_capital_amortization_cli_reveals_conflict_and_transition(tmp_path, capsys, stub):
    saved = tmp_path / "facts.json"
    saved.write_text(json.dumps(example(stub)))
    original = saved.read_bytes()
    main(["capital", str(saved)])
    before = capsys.readouterr().out
    main(["capital-amortization", str(saved)])
    audit = json.loads(capsys.readouterr().out)
    charge = audit["years"]["2021-04-30"]
    assert charge["selected"]["usd"] == 61_100_000
    assert charge["selected"]["accession"] == "later"
    assert charge["conflicts"][0]["usd"] == 83_400_000
    assert audit["years"]["2020-04-30"]["selected"] is None
    assert audit["years"]["2022-06-30"]["selected"]["usd"] == 0
    for interval in audit["since"].values():
        (gap,) = interval["gaps"]
        assert (gap["start"], gap["end"]) == ("2021-05-01", "2021-06-30")
        assert [r["usd"] for r in gap["short_facts"]] == ([13_800_000] if stub else [])
    main(["capital", str(saved)])
    assert capsys.readouterr().out == before
    assert saved.read_bytes() == original
    assert list(tmp_path.iterdir()) == [saved]


def test_audit_tag_priority_and_filing_precedence():
    facts = example(False)
    tags = facts["facts"]["us-gaap"]
    charges = tags[TAG]["units"]["USD"]
    duplicate = dict(charges[1])
    charges.extend(
        [
            duplicate,
            dict(duplicate, val=3, form="DEF 14A", filed="2025-03-01"),
            dict(duplicate, start="2020-04-30", filed="2023-08-01"),
        ]
    )
    tags[TAG]["units"]["EUR"] = [dict(duplicate, val=77)]
    tags["AdjustmentForAmortization"] = {
        "units": {"USD": [dict(duplicate, val=42, filed="2025-04-01")]}
    }
    record = amortization_audit(facts)["years"]["2021-04-30"]
    assert record["selected"]["usd"] == 61_100_000
    assert [r["usd"] for r in record["matching_disclosures"]] == [61_100_000]
    assert {r["usd"] for r in record["conflicts"]} == {83_400_000, 3, 42}
    assert [r["start"] for r in record["other_spans"]] == ["2020-04-30"]
    assert capital_years(facts)["2021-04-30"].amortization == 61.1


def test_audit_detects_overlapping_full_years_and_clips_start():
    facts = example(False)
    tags = facts["facts"]["us-gaap"]
    tags["OperatingIncomeLoss"]["units"]["USD"].append(row("2021-04-25", "2022-04-30", 5))
    tags["StockholdersEquity"]["units"]["USD"].append(
        {"end": "2022-04-30", "val": 1, "filed": "2022-08-01"}
    )
    tags[TAG]["units"]["USD"].append(row("2021-04-25", "2022-04-30", 10))
    intervals = amortization_audit(facts)["since"]
    assert intervals["2020-04-30"]["overlaps"] == [
        {"start": "2021-04-25", "end": "2021-04-30", "count": 2},
        {"start": "2021-07-01", "end": "2022-04-30", "count": 2},
    ]
    assert intervals["2021-04-30"]["crossing_start"][0]["usd"] == 10
    assert intervals["2022-04-30"]["overlaps"] == []


def test_audit_fallback_distinguishes_absent_tag_from_reported_zero():
    facts = example(False)
    tags = facts["facts"]["us-gaap"]
    tags["AdjustmentForAmortization"] = tags.pop(TAG)
    line = amortization_audit(facts)["years"]["2022-06-30"]["selected"]
    assert line["usd"] == 0 and line["tag"] == "AdjustmentForAmortization"
    assert amortization_audit({**facts, "facts": {"us-gaap": {}}})["since"] == {}


@given(st.integers(350, 380))
def test_audit_day_coverage_matches_selected_span_across_leap_year(days):
    facts = example(False)
    tags = facts["facts"]["us-gaap"]
    end = date(2020, 4, 30)
    first = date(2019, 4, 30)
    tags["OperatingIncomeLoss"]["units"]["USD"].append(row("2018-05-01", first.isoformat(), 5))
    tags["StockholdersEquity"]["units"]["USD"].append(
        {"end": first.isoformat(), "filed": "2020-05-01", "val": 5}
    )
    start = end - timedelta(days=days)
    tags[TAG]["units"]["USD"].append(row(start.isoformat(), end.isoformat(), 15))
    interval = amortization_audit(facts)["since"][first.isoformat()]
    expected = max(0, (start - first).days - 1)
    assert bool(interval["crossing_start"]) == (start <= first)
    before = [g for g in interval["gaps"] if g["end"] < end.isoformat()]
    assert (
        sum(
            (date.fromisoformat(g["end"]) - date.fromisoformat(g["start"])).days + 1 for g in before
        )
        == expected
    )
