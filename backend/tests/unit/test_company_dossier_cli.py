"""ADR-490 publication and read-only replay through the actual command handler."""

import json
import os
from pathlib import Path

import pytest
from scripts.company_dossier import main


@pytest.fixture
def source(tmp_path: Path) -> Path:
    path = tmp_path / "inputs-stress.json"
    path.write_text(
        json.dumps(
            {
                "symbol": "EXAMPLE",
                "price_date": "2026-12-21",
                "price": 10,
                "shares": 1,
                "cash": 0,
                "debt": 0,
                "after_tax_interest": 0,
                "revenue": 100,
                "current_margin": 0.1,
                "years": 1,
                "index_return": 0.08,
                "required_return": 0.1,
                "cases": {
                    "flat": {
                        "revenue_growth": 0,
                        "final_margin": 0.1,
                        "exit_multiple": 1,
                        "claims": 0,
                    }
                },
            }
        )
    )
    return path


def test_preview_never_publishes(source, capsys):
    main(["preview", str(source)])
    assert json.loads(capsys.readouterr().out)["flat"]["value_per_share"] == 20
    assert list(source.parent.iterdir()) == [source]


def test_evaluate_identical_bytes_does_not_rewrite(source, capsys):
    result = source.with_name("result-stress.json")
    main(["evaluate", str(source)])
    output = capsys.readouterr().out
    assert result.read_bytes() == output.encode()
    os.utime(result, (100, 100))
    before = result.stat()
    main(["evaluate", str(source)])
    assert capsys.readouterr().out == output
    assert result.stat().st_ino == before.st_ino
    assert result.stat().st_mtime_ns == before.st_mtime_ns
    assert set(source.parent.iterdir()) == {source, result}


def test_replay_preserves_different_bytes_and_allows_preview(source, capsys):
    result = source.with_name("result-stress.json")
    main(["evaluate", str(source)])
    original = capsys.readouterr().out
    saved = original.replace("\n", "\r\n").encode()
    result.write_bytes(saved)
    with pytest.raises(SystemExit, match="preview"):
        main(["evaluate", str(source)])
    assert capsys.readouterr().out == ""
    main(["preview", str(source)])
    assert capsys.readouterr().out == original
    assert result.read_bytes() == saved


@pytest.mark.parametrize("exists", [True, False])
def test_evaluate_refuses_link_without_touching_target(source, exists):
    result = source.with_name("result-stress.json")
    target = source.with_name("other")
    if exists:
        target.write_bytes(b"original")
    result.symlink_to(target)
    with pytest.raises(SystemExit):
        main(["evaluate", str(source)])
    assert result.is_symlink()
    assert target.read_bytes() == b"original" if exists else not target.exists()


def test_other_platforms_nrds_result_survives_replay(tmp_path, capsys):
    folder = Path(__file__).resolve().parents[3] / "docs/equity/NRDS-2026-12-23"
    path = tmp_path / "inputs.json"
    path.write_bytes((folder / "inputs-traffic.json").read_bytes())
    main(["preview", str(path)])
    rows = json.loads(capsys.readouterr().out)
    case = rows["margin_slips_lower_multiple"]
    (other,) = {-0.08411385262634063, -0.08411385262634075} - {case["annual_return"]}
    case.update(annual_return=other, excess_over_index=other - 0.08)
    saved = (json.dumps(rows, indent=1) + "\n").encode()
    result = tmp_path / "result.json"
    result.write_bytes(saved)
    with pytest.raises(SystemExit, match="preview"):
        main(["evaluate", str(path)])
    assert result.read_bytes() == saved


def test_directory_destination_refused(source):
    result = source.with_name("result-stress.json")
    result.mkdir()
    with pytest.raises(SystemExit, match="preview"):
        main(["evaluate", str(source)])
    assert result.is_dir()


def test_concurrent_first_publication_retains_winner(source, monkeypatch):
    link = os.link
    result = source.with_name("result-stress.json")

    def competing_link(temp, destination):
        assert json.loads(Path(temp).read_bytes())["flat"]["value_per_share"] == 20
        result.write_bytes(b"another publication")
        link(temp, destination)

    monkeypatch.setattr(os, "link", competing_link)
    with pytest.raises(SystemExit, match="preview"):
        main(["evaluate", str(source)])
    assert result.read_bytes() == b"another publication"
    assert set(source.parent.iterdir()) == {source, result}


def test_net_charges_each_side_once_without_publishing(source, capsys):
    main(["net", str(source), "100", "250"])
    report = json.loads(capsys.readouterr().out)
    assert report["entry_bps"] == 100 and report["exit_bps"] == 250
    assert report["funded_price"] == pytest.approx(10.1)
    case = report["cases"]["flat"]
    assert case["gross_annual_return"] == 1
    assert case["sale_proceeds"] == 19.5
    assert case["net_annual_return"] == pytest.approx(19.5 / 10.1 - 1)
    assert case["net_excess_over_index"] == pytest.approx(19.5 / 10.1 - 1.08)
    assert list(source.parent.iterdir()) == [source]


@pytest.mark.parametrize("bad", ["-1", "nan", "inf", "10000", "oops"])
@pytest.mark.parametrize("side", [0, 1])
def test_net_rejects_invalid_fees(source, capsys, bad, side):
    fees = ["10", "10"]
    fees[side] = bad
    with pytest.raises(SystemExit, match="basis points"):
        main(["net", str(source), *fees])
    assert capsys.readouterr().out == ""


def test_facts_records_why_a_trailing_year_is_refused(tmp_path):
    def row(start, end, val, accn, filed, form):
        return {
            "start": start,
            "end": end,
            "val": val,
            "accn": accn,
            "filed": filed,
            "form": form,
        }

    year = row("2025-01-01", "2025-12-31", 100, "k", "2026-02-20", "10-K")
    quarters = [
        row("2026-01-01", "2026-09-30", 70, "q", "2026-10-22", "10-Q"),
        row("2025-01-01", "2025-09-30", 80, "q", "2026-10-22", "10-Q"),
    ]
    tags = {"Live": [year, *quarters], "Stale": [year]}
    saved = tmp_path / "companyfacts.json"
    saved.write_text(
        json.dumps(
            {
                "entityName": "Example",
                "cik": 1,
                "facts": {"us-gaap": {k: {"units": {"USD": v}} for k, v in tags.items()}},
            }
        )
    )
    listed = tmp_path / "submissions.json"
    recent = {"form": ["8-K", "10-Q"], "reportDate": ["2026-12-01", "2026-09-30"]}
    listed.write_text(json.dumps({"cik": "1", "filings": {"recent": recent}}))
    main(["facts", str(saved), str(listed), str(tmp_path), "Live", "Stale"])
    table = json.loads((tmp_path / "facts.json").read_text())
    assert table["period_end"] == "2026-09-30"
    assert table["figures"]["Live"]["trailing_year"] == 90
    assert "trailing_year_refused" not in table["figures"]["Live"]
    stale = table["figures"]["Stale"]
    assert stale["trailing_year"] is None
    assert "not reported to 2026-09-30" in stale["trailing_year_refused"]
    assert stale["annual"]["2025-12-31"]["value"] == 100


def test_facts_refuses_the_filing_list_of_another_company(tmp_path):
    saved, listed = tmp_path / "companyfacts.json", tmp_path / "submissions.json"
    saved.write_text(json.dumps({"entityName": "Example", "cik": 1, "facts": {"us-gaap": {}}}))
    listed.write_text(json.dumps({"cik": "0000000002", "filings": {"recent": {}}}))
    with pytest.raises(SystemExit, match="different companies"):
        main(["facts", str(saved), str(listed), str(tmp_path), "Live"])
    assert not (tmp_path / "facts.json").exists()


def test_shortlist_command_writes_the_page_from_published_results(source, capsys):
    root = source.parent
    folder = root / "ABC-2026-12-23"
    folder.mkdir()
    (folder / "inputs.json").write_text('{"price": 10}')
    case = {"annual_return": 0.2, "price_for_required_return": 13.0}
    (folder / "result.json").write_text(json.dumps({"base": case, "bear": case}))
    (folder / "result-x.json").write_text(json.dumps({"base": {**case, "annual_return": 0.0}}))
    (root / "README.md").write_text(
        "| [Abc](ABC-2026-12-23/README.md) | 2026-12-23 | $10 | +20 % | $13 | Watch | May |\n"
    )
    main(["shortlist", str(root)])
    assert "1 of 1 companies" in (root / "SHORTLIST.md").read_text()
    assert "[Abc](ABC-2026-12-23/README.md)" in (root / "SHORTLIST.md").read_text()
    listed = json.loads((root / "companies.json").read_text())
    assert [c["name"] for c in listed["companies"]] == ["Abc"]


def test_capital_prints_every_year_and_the_return_on_money_added_since(tmp_path, capsys):
    def rows(first, last, **start):
        return [
            {"end": f"{y}-12-31", "val": v * 1e6, "accn": "a", "filed": f"{y + 1}-02-01"}
            | {"form": "10-K"}
            | ({"start": f"{y}-01-01"} if start else {})
            for y, v in ((2024, first), (2025, last))
        ]

    tags = {
        "OperatingIncomeLoss": rows(100, 140, flow=True),
        "StockholdersEquity": rows(1000, 1200),
    }
    saved = tmp_path / "facts.json"
    saved.write_text(
        json.dumps(
            {
                "entityName": "Example",
                "cik": 1,
                "facts": {"us-gaap": {t: {"units": {"USD": r}} for t, r in tags.items()}},
            }
        )
    )
    main(["capital", str(saved)])
    printed = json.loads(capsys.readouterr().out)
    assert printed["years"]["2025-12-31"]["equity"] == 1200
    assert printed["gaps"] == []
    assert printed["since"] == {
        "2024-12-31": {"added": 200, "profit_change": 40, "return_on_added": 0.15}
    }


def _save_ledger(source: Path, cash: float) -> None:
    where = {"url": "https://www.sec.gov/x", "as_of": "2026-09-30", "filed": "2026-11-05"}
    row = {"id": "cash", "place": "cash", "amount": cash, "status": "reported", "source": where}
    debt = {**row, "id": "debt", "place": "debt", "amount": 0}
    ledger = {"unit": "USD millions", "period_end": "2026-09-30", "items": [row, debt]}
    source.with_name("ledger.json").write_text(json.dumps(ledger))


def test_ledger_command_prints_the_summary_and_writes_nothing(tmp_path, capsys):
    case = {"revenue_growth": 0, "final_margin": 0.1, "exit_multiple": 10, "claims": 0}
    inputs = {
        "symbol": "T",
        "price": 10,
        "price_date": "2026-12-24",
        "shares": 10,
        "cash": 50,
        "debt": 0,
        "after_tax_interest": 0,
        "revenue": 100,
        "current_margin": 0.1,
        "years": 3,
        "index_return": 0.08,
        "required_return": 0.1,
        "cases": {"base": case},
    }
    source = tmp_path / "inputs.json"
    source.write_text(json.dumps(inputs))
    _save_ledger(source, 50)
    main(["ledger", str(source)])
    assert json.loads(capsys.readouterr().out)["net_cash_after_claims"] == {"base": 50}
    assert sorted(path.name for path in tmp_path.iterdir()) == ["inputs.json", "ledger.json"]
    _save_ledger(source, 49)
    with pytest.raises(SystemExit, match="the list has 49, the page has 50"):
        main(["ledger", str(source)])


def test_ledger_command_reports_unused_fee_without_modifying_inputs(source, capsys):
    raw = json.loads(source.read_text())
    raw.update(debt=100, after_tax_interest=6)
    source.write_text(json.dumps(raw))
    _save_ledger(source, 0)
    path = source.with_name("ledger.json")
    ledger = json.loads(path.read_text())
    debt = ledger["items"][1]
    debt["amount"] = 100
    fee = {
        "facility_id": "revolver",
        "commitment": 300,
        "other_usage": 0,
        "rate": 0.005,
        "day_basis": 365,
        "expires": "2029-01-01",
        "source": debt["source"],
        "rate_excludes_fee": True,
        "scenario": "Unchanged utilization and fee tier",
    }
    loan = {
        "id": "debt",
        "principal": 100,
        "fixed_rate": 0.05,
        "matures": fee["expires"],
        "commitment_fee": fee,
    }
    ledger["interest"] = {"tax_rate": 0, "why": "no shield", "loans": [loan]}
    path.write_text(json.dumps(ledger))
    main(["ledger", str(source)])
    result = json.loads(capsys.readouterr().out)["interest"]
    assert result["average_commitment_fee"] == 1
    assert result["average_after_tax"] == 6
    assert json.loads(source.read_text()) == raw
    assert json.loads(path.read_text()) == ledger


@pytest.mark.parametrize(
    "tag",
    [
        "WeightedAverageNumberOfSharesOutstandingBasic",
        "WeightedAverageNumberOfDilutedSharesOutstanding",
        "WeightedAverageNumberOfSharesOutstandingBasicAndDiluted",
    ],
)
def test_facts_does_not_add_weighted_average_shares(tmp_path, tag):
    from datetime import date

    from app.research.equity.facts import trailing_periods, trailing_year

    # Two equal 26-week halves. Averages of 100 then 80 imply 90, not 100 + 80 - 100.
    def row(start, end, value, annual=False):
        return {
            "start": start,
            "end": end,
            "val": value,
            "form": "10-K" if annual else "10-Q",
            "filed": "2026-02-01" if annual else "2026-08-01",
            "accn": "k" if annual else "q",
        }

    rows = [
        row("2024-12-29", "2025-12-27", 100, True),
        row("2024-12-29", "2025-06-28", 100),
        row("2025-12-28", "2026-06-27", 80),
    ]
    flow = "StockRepurchasedDuringPeriodShares"
    tags = {key: {"units": {"shares": rows}} for key in (tag, flow)}
    facts = {"entityName": "Example", "cik": 1, "facts": {"us-gaap": tags}}
    source = tmp_path / "companyfacts.json"
    source.write_text(json.dumps(facts))
    listed = tmp_path / "submissions.json"
    recent = {"form": ["10-Q"], "reportDate": ["2026-06-27"]}
    listed.write_text(json.dumps({"cik": 1, "filings": {"recent": recent}}))
    main(["facts", str(source), str(listed), str(tmp_path), tag, flow])
    figures = json.loads((tmp_path / "facts.json").read_text())["figures"]
    assert figures[flow]["trailing_year"] == 80
    assert figures[tag]["trailing_year"] is None
    assert "weighted average" in figures[tag]["trailing_year_refused"]
    assert figures[tag]["annual"]["2025-12-27"]["accession"] == "k"
    assert trailing_year(facts, tag, date(2025, 12, 27)) == 100
    for calculate in (trailing_periods, trailing_year):
        with pytest.raises(ValueError, match="weighted average"):
            calculate(facts, tag, date(2026, 6, 27))
        with pytest.raises(ValueError, match="reports no"):
            calculate({"facts": {"us-gaap": {}}}, tag, date(2026, 6, 27))
