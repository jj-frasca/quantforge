"""The analyst must be able to distinguish an absent component from a filed zero."""

import json

import pytest
from scripts.company_dossier import main


def disclosure(end, value, start=None):
    row = {"filed": "2026-02-01", "form": "10-K", "accn": "example", "end": end, "val": value}
    if start:
        row["start"] = start
    return row


def run_check(tmp_path, capsys, tags):
    saved = tmp_path / "facts.json"
    original = json.dumps({"entityName": "Example", "cik": 1, "facts": {"us-gaap": tags}})
    saved.write_text(original)
    main(["capital", str(saved)])
    before = capsys.readouterr()
    assert not before.err
    for _ in range(2):
        main(["capital", "--show-defaults", str(saved)])
        after = capsys.readouterr()
        assert after.out == before.out
        yield after.err.splitlines(), json.loads(after.out)
    assert saved.read_text() == original
    assert list(tmp_path.iterdir()) == [saved]


def usd(*rows):
    return {"units": {"USD": list(rows)}}


OPEN = "2022-12-31"
MID = "2023-12-30"
END = "2024-12-28"


def base():
    return {
        "StockholdersEquity": usd(*[disclosure(day, 100_000_000) for day in (OPEN, MID, END)]),
        "OperatingIncomeLoss": usd(
            disclosure(OPEN, 10_000_000, "2022-01-01"),
            disclosure(MID, 12_000_000, "2023-01-01"),
            disclosure(END, 15_000_000, "2023-12-31"),
        ),
    }


def test_defaulted_opening_debt_and_ending_amortization(tmp_path, capsys):
    tags = base() | {
        "LongTermDebtNoncurrent": usd(disclosure(MID, 0), disclosure(END, 50_000_000)),
        "DebtCurrent": {"units": {"EUR": [disclosure(OPEN, 10)]}},
        "AmortizationOfIntangibleAssets": usd(
            disclosure(OPEN, 0, "2022-01-01"),
            disclosure(MID, 1_000_000, "2023-01-01"),
            disclosure(END, 500_000, "2024-10-01"),
        ),
    }
    for lines, table in run_check(tmp_path, capsys, tags):
        assert lines == [
            f"{OPEN}: debt defaulted to zero (no recognized USD balance)",
            f"{END}: amortization defaulted to zero (no eligible annual USD fact)",
        ]
        assert table["since"][OPEN]["added"] == 51
        assert table["since"][OPEN]["profit_change"] == 5


@pytest.mark.parametrize("tag", ["LongTermDebt", "ShortTermBorrowings"])
def test_partial_debt_and_alternate_annual_zero_are_observed(tmp_path, capsys, tag):
    tags = base()
    tags[tag] = usd(*[disclosure(day, 0) for day in (OPEN, MID, END)])
    tags["AdjustmentForAmortization"] = usd(
        *[dict(r, val=0) for r in tags["OperatingIncomeLoss"]["units"]["USD"]]
    )
    for lines, _ in run_check(tmp_path, capsys, tags):
        assert not lines


def test_both_missing_in_date_order(tmp_path, capsys):
    for lines, _ in run_check(tmp_path, capsys, base()):
        assert [line.split(" defaulted")[0] for line in lines] == [
            f"{day}: {item}" for day in (OPEN, MID, END) for item in ("debt", "amortization")
        ]


def test_unused_current_debt_lines_prompt_reconciliation_without_changing_totals(tmp_path, capsys):
    tags = base() | {
        "LongTermDebtNoncurrent": usd(disclosure(OPEN, 95_281_000_000)),
        "LongTermDebtCurrent": usd(disclosure(OPEN, 9_822_000_000)),
        "CommercialPaper": usd(disclosure(OPEN, 5_985_000_000), disclosure(END, 0)),
        "DebtCurrent": usd(disclosure(MID, 20_879_000_000)),
        "ShortTermBorrowings": usd(disclosure(MID, 9_967_000_000), disclosure(END, 10_000_000)),
        "AdjustmentForAmortization": usd(
            *[dict(r, val=0) for r in base()["OperatingIncomeLoss"]["units"]["USD"]]
        ),
    }
    for lines, table in run_check(tmp_path, capsys, tags):
        assert lines == [
            f"{OPEN}: reconcile CommercialPaper with LongTermDebtCurrent (possible overlap)",
            f"{MID}: reconcile ShortTermBorrowings with DebtCurrent (possible overlap)",
        ]
        assert [row["debt"] for row in table["years"].values()] == [105103, 20879, 10]


def test_paper_alone_is_disclosed_even_when_debt_defaults(tmp_path, capsys):
    tags = base()
    tags["CommercialPaper"] = usd(disclosure(OPEN, 1_000_000))
    tags["CommercialPaper"]["units"]["EUR"] = [disclosure(MID, 1_000_000)]
    for lines, table in run_check(tmp_path, capsys, tags):
        assert lines[0] == f"{OPEN}: debt defaulted to zero (no recognized USD balance)"
        assert [line for line in lines if "CommercialPaper" in line] == [
            f"{OPEN}: CommercialPaper reported without a selected current debt line"
        ]
        assert table["years"][OPEN]["debt"] == 0
