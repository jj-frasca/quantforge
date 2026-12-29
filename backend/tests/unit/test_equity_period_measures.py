"""The dossier facts command may bridge flows only when the reported measure is additive."""

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest
from scripts.company_dossier import main

from app.research.equity.facts import trailing_periods, trailing_year

_FY = date(2040, 12, 29)
_END = date(2041, 6, 29)


def _periods(year: float, prior: float, current: float) -> list[dict[str, Any]]:
    def row(start: str, end: date, value: float, annual: bool = False) -> dict[str, Any]:
        return {
            "start": start,
            "end": end.isoformat(),
            "val": value,
            "form": "10-K" if annual else "10-Q",
            "filed": "2041-01-23" if annual else "2041-07-23",
            "accn": "K" if annual else "Q",
        }

    return [
        row("2040-01-01", _FY, year, True),
        row("2040-01-01", date(2040, 6, 30), prior),
        row("2040-12-30", _END, current),
    ]


# Three 26-week blocks. Net income 180, 420, 160 on 200, 100, 100 basic shares gives
# trailing EPS of 580 / 100. The reported 4 + 1.6 - 0.9 gives 4.7 instead.
@pytest.mark.parametrize(
    ("tag", "unit", "values", "expected"),
    [
        ("EarningsPerShareBasic", "USD/shares", (4, 0.9, 1.6), None),
        ("EarningsPerShareDiluted", "USD/shares", (3.2, 0.72, 1.28), None),
        ("IncomeLossFromContinuingOperationsPerBasicShare", "USD/shares", (4, 0.9, 1.6), None),
        (
            "IncomeLossFromContinuingOperationsPerDilutedShare",
            "USD/shares",
            (3.2, 0.72, 1.28),
            None,
        ),
        ("EffectiveIncomeTaxRateContinuingOperations", "pure", (0.25, 0.1, 0.2), None),
        ("LineOfCreditFacilityAverageOutstandingAmount", "USD", (70, 100, 20), None),
        ("ShorttermDebtAverageOutstandingAmount", "USD", (90, 120, 40), None),
        ("NetIncomeLoss", "USD", (600, 180, 160), 580),
        ("StockRepurchasedDuringPeriodShares", "shares", (110, 10, 0), 100),
        # Constant share basis and distinct declarations.
        ("CommonStockDividendsPerShareDeclared", "USD/shares", (0.75, 0.25, 0.125), 0.625),
    ],
)
def test_period_measure(
    tmp_path: Path,
    tag: str,
    unit: str,
    values: tuple[float, float, float],
    expected: float | None,
) -> None:
    tags = {tag: {"units": {unit: _periods(*values)}}}
    facts = {"cik": 0, "entityName": "Example", "facts": {"us-gaap": tags}}
    recent = {"form": ["10-Q"], "reportDate": [_END.isoformat()]}
    source, listed = tmp_path / "source.json", tmp_path / "listed.json"
    source.write_text(json.dumps(facts))
    listed.write_text(json.dumps({"cik": 0, "filings": {"recent": recent}}))
    main(["facts", str(source), str(listed), str(tmp_path), tag])
    saved = json.loads((tmp_path / "facts.json").read_text())["figures"][tag]
    annual = {"value": values[0], "filed": "2041-01-23", "accession": "K"}
    assert saved["annual"] == {_FY.isoformat(): annual}
    assert trailing_year(facts, tag, _FY) == values[0]
    assert trailing_periods(facts, tag, _FY).interim is None
    assert saved["trailing_year"] == expected
    if expected is None:
        for calculate in (trailing_periods, trailing_year):
            with pytest.raises(ValueError, match="cannot be added across periods") as error:
                calculate(facts, tag, _END)
            assert str(error.value) == saved["trailing_year_refused"]
    else:
        assert "trailing_year_refused" not in saved
        assert trailing_periods(facts, tag, _END).value == expected


def test_instant_balances_do_not_make_an_annual_flow() -> None:
    rows = _periods(40, 100, 20)
    for row in rows:
        del row["start"]
    facts = {"facts": {"us-gaap": {"ShortTermBorrowings": {"units": {"USD": rows}}}}}
    for end in (_FY, _END):
        with pytest.raises(ValueError, match="no full year"):
            trailing_year(facts, "ShortTermBorrowings", end)


def test_direct_annual_zero_eps_is_kept() -> None:
    tag = "EarningsPerShareBasic"
    rows = _periods(0, 0.1, -0.1)
    facts = {"facts": {"us-gaap": {tag: {"units": {"USD/shares": rows}}}}}
    assert trailing_year(facts, tag, _FY) == 0
