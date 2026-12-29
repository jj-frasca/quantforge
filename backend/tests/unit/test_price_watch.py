import math
from datetime import date

import pandas as pd
import pytest
from scripts import price_watch as script

from app.research.equity.shortlist import Entry

DAY = date(2026, 12, 24)


def _entry(price: float = 50.0, ceiling: float = 45.0) -> Entry:
    return Entry(
        symbol="ABC",
        folder="ABC-2026-12-24",
        name="Abc",
        price=price,
        base=0.05,
        stress=-0.05,
        bear=-0.2,
        ceiling=ceiling,
        view="Fair",
        halfway=None,
        corrected=None,
    )


def _closes(*values: float, start: str = "2026-12-22") -> pd.Series:
    return pd.Series(values, pd.bdate_range(start, periods=len(values)))


def test_a_price_that_fell_to_the_target_is_reached() -> None:
    found = script.look(_entry(), DAY, _closes(51.0, 50.4, 50.0, 47.0, 45.0))
    assert (found.status, found.last) == ("REACHED", 45.0)
    assert found.change == pytest.approx(-0.1)


def test_a_target_met_on_the_page_day_is_not_new() -> None:
    assert script.look(_entry(40.0), DAY, _closes(41.0, 40.5, 40.0, 39.0)).status == "below"


def test_a_price_above_the_target_is_quiet_until_it_moves_far() -> None:
    assert script.look(_entry(), DAY, _closes(51.0, 50.4, 50.0, 46.0)).status == ""
    assert script.look(_entry(ceiling=30.0), DAY, _closes(51.0, 50.4, 50.0, 42.5)).status == "moved"
    assert script.look(_entry(), DAY, _closes(51.0, 50.4, 50.0, 58.0)).status == "moved"


def test_a_page_price_that_the_closes_do_not_show_is_not_compared() -> None:
    """A split since the page would otherwise look like a fall to the target."""
    found = script.look(_entry(), DAY, _closes(25.5, 25.2, 25.0, 24.0))
    assert found.status == "CHECK"


def test_a_price_from_the_days_before_the_page_counts() -> None:
    assert script.look(_entry(51.0), DAY, _closes(51.0, 40.0, 40.0, 44.0)).status == "REACHED"


@pytest.mark.parametrize("closes", [_closes(), _closes(math.nan, math.nan)])
def test_a_company_without_prices_is_reported(closes: pd.Series) -> None:
    assert script.look(_entry(), DAY, closes).status == "NO PRICE"


def test_prices_that_stopped_are_reported() -> None:
    closes = _closes(51.0, 50.4, 50.0, 44.0, math.nan, math.nan, math.nan, math.nan, math.nan)
    assert script.look(_entry(), DAY, closes).status == "NO PRICE"


def test_the_report_counts_every_company(capsys: pytest.CaptureFixture[str]) -> None:
    script.report(
        {_entry(): DAY, _entry(ceiling=20.0)._replace(symbol="XYZ"): DAY},
        pd.DataFrame({"ABC": _closes(50.0, 50.0, 50.0, 44.0)}),
    )
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].startswith("REACHED") and "ABC" in lines[0]
    assert lines[1].startswith("NO PRICE") and "XYZ" in lines[1]
    assert lines[-1] == "2 companies: 1 REACHED, 0 below, 0 moved, 0 CHECK, 1 NO PRICE"


def test_every_page_has_the_day_of_its_price() -> None:
    days = {entry.symbol: script.price_day(entry) for entry in script.read_entries(script.EQUITY)}
    assert days["CROX"] == date(2026, 12, 8)
    assert all(day <= date.today() for day in days.values())


def test_other_share_classes_are_priced_as_the_page_did() -> None:
    assert set(script.PRICED_AS) <= {e.symbol for e in script.read_entries(script.EQUITY)}
