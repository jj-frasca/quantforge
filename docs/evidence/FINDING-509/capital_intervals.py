"""Synthetic diagnostic for the published capital command. See Finding 509."""

from __future__ import annotations

import json
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from scripts.company_dossier import main

# Each cell describes changes to added money, profit change and return, in that order.
EXPECTED = {
    "operating profit": "- PR -",
    "fallback pretax": "- PR -",
    "fallback interest": "- PR -",
    "hidden pretax": "- - -",
    "hidden interest": "- - -",
    "middle amortization": "AR PR -",
    "secondary active": "AR PR -",
    "secondary hidden": "- - -",
    "impairment crosses max": "AR PR -",
    "impairment dominated": "- - -",
    "opening amortization": "PR - -",
    "closing amortization": "APR APR APR",
    "outside table": "- - -",
    "duplicate": "- - -",
    "amended": "- - -",
    "five percent": "AR P -",
    "both below": "A P -",
    "flat earnings": "A PR -",
    "missing vs zero": "- - -",
}

PROFIT = "OperatingIncomeLoss"
PRETAX = "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
AMORT = "AmortizationOfIntangibleAssets"
ENDS = tuple(f"{year}-12-31" for year in range(2040, 2044))


def fixture(name: str, reverse: bool) -> dict[str, Any]:
    tags: dict[str, Any] = {}

    def put(tag: str, year: int, value: int, amendment: bool = False) -> None:
        row = {
            "end": f"{year}-12-31",
            "val": value * 1_000_000,
            "filed": f"{year + 1}-02-{'15' if amendment else '01'}",
            "accn": f"{year}-{'A' if amendment else 'K'}",
            "form": "10-K/A" if amendment else "10-K",
        }
        if tag not in {"StockholdersEquity", "LongTermDebtNoncurrent"}:
            row["start"] = f"{year}-01-01"
        tags.setdefault(tag, {"units": {"USD": []}})["units"]["USD"].append(row)

    year = {
        "opening amortization": 2040,
        "closing amortization": 2043,
        "outside table": 2039,
    }.get(name, 2041)
    target = {
        "operating profit": PROFIT,
        "fallback pretax": PRETAX,
        "hidden pretax": PRETAX,
        "fallback interest": "InterestExpense",
        "hidden interest": "InterestExpense",
        "secondary active": "AdjustmentForAmortization",
        "secondary hidden": "AdjustmentForAmortization",
        "impairment crosses max": "GoodwillImpairmentLoss",
        "impairment dominated": "GoodwillImpairmentLoss",
    }.get(name, AMORT)
    small = {"five percent": 105, "both below": 103}
    for i in range(4):
        y = 2040 + i
        equity = (small[name] if i == 3 else 100) if name in small else 100 + 10 * i
        put("StockholdersEquity", y, equity)
        put("LongTermDebtNoncurrent", y, 0)
        if y != year or (target != PROFIT and not name.startswith("fallback")):
            put(PROFIT, y, 10 if name == "flat earnings" else 10 + 2 * i)
        if y != year or (target != AMORT and name != "secondary active"):
            put(AMORT, y, 0)

    if name.endswith("interest"):
        put(PRETAX, year, 10)
    if name.startswith("impairment"):
        put("AssetImpairmentCharges", year, 6 if name.endswith("dominated") else 3)
    if name == "missing vs zero":
        if not reverse:
            put(AMORT, year, 0)
    else:
        pair = (0, 1) if name in small else (1, 1 if name == "duplicate" else 5)
        for amount in pair[::-1] if reverse else pair:
            put(target, year, amount)
        if name == "amended":
            put(target, year, 2, amendment=True)
    return {"entityName": "Example", "cik": 0, "facts": {"us-gaap": tags}}


def command(name: str, reverse: bool) -> dict[str, Any]:
    out, err = StringIO(), StringIO()
    with TemporaryDirectory() as folder, redirect_stdout(out), redirect_stderr(err):
        src = Path(folder) / "synthetic.json"
        src.write_text(json.dumps(fixture(name, reverse)))
        main(["capital", "--show-defaults", str(src)])
    expected_warning = name == "missing vs zero" and reverse
    assert bool(err.getvalue()) == expected_warning, (name, err.getvalue())
    if expected_warning:
        assert "2041-12-31: amortization defaulted to zero" in err.getvalue()
    table = json.loads(out.getvalue())
    assert tuple(table["years"]) == ENDS and not table["gaps"]
    assert tuple(table["since"]) == ENDS[:-1]
    intervals: dict[str, Any] = table["since"]
    return intervals


def compare(name: str) -> str:
    left, right = command(name, False), command(name, True)
    fields = {"added": "A", "profit_change": "P", "return_on_added": "R"}
    if name == "five percent":
        assert left[ENDS[0]]["return_on_added"] == 0.75
        assert right[ENDS[0]]["return_on_added"] is None
    if name == "both below":
        assert all(x[ENDS[0]]["return_on_added"] is None for x in (left, right))
    if name == "flat earnings":
        assert all(x[ENDS[0]]["return_on_added"] == 0 for x in (left, right))
    return " ".join(
        "".join(
            code
            for field, code in fields.items()
            if left[end][field] != right[end][field]
        )
        or "-"
        for end in ENDS[:-1]
    )


if __name__ == "__main__":
    for name, expected in EXPECTED.items():
        actual = compare(name)
        assert actual == expected, (name, actual, expected)
        print(name, actual)
