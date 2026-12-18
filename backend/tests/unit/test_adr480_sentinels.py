"""ADR-480 §5 sentinels on the committed tables: where each ending lands, never what it returns."""

from functools import cache
from pathlib import Path

import pandas as pd

from app.research.cross_sectional.adr480_inputs import Panel, month_end, total_return_panel
from app.research.cross_sectional.adr480_tables import read_acquired, read_steps

EVIDENCE = Path(__file__).resolve().parents[3] / "docs" / "evidence"
NICOR, AGL = "0000072020:GAS", "0001004155:GAS"
FOREST, CCE, COVENTRY = "0000038074:FRX", "0001491675:CCE", "0001054833:CVH"
STILL_TRADING = ("0001108827:QEP", "0001011006:YHOO")


@cache
def _panel() -> Panel:
    steps = read_steps(sorted((EVIDENCE / "ADR-479").glob("returns-*.csv.gz")))
    return total_return_panel(steps, None, read_acquired(EVIDENCE / "ADR-478" / "terminals.json"))


def _last(key: str) -> pd.Timestamp:
    last = _panel().prices[key].last_valid_index()
    assert last is not None
    return pd.Timestamp(last)


def test_sentinel_nicor_and_agl_are_two_classes_and_nicor_ends_in_2011_12() -> None:
    panel = _panel()
    assert {NICOR, AGL} <= set(panel.prices.columns)
    assert _last(NICOR) == month_end("2011-11")
    event = panel.events[NICOR]
    assert event.last_close == month_end("2011-11") and event.delisting_return is not None


def test_sentinel_forest_keeps_its_june_2014_price_and_ends_in_july() -> None:
    panel = _panel()
    assert _last(FOREST) == month_end("2014-06")
    event = panel.events[FOREST]
    assert event.last_close == month_end("2014-06") and event.delisting_return is not None
    assert FOREST not in panel.fallbacks


def test_sentinel_coca_cola_enterprises_falls_back_to_its_last_mark() -> None:
    assert CCE in _panel().fallbacks


def test_sentinel_coventry_ends_inside_the_2012_13_year() -> None:
    panel = _panel()
    event = panel.events[COVENTRY]
    assert event.last_close == month_end("2013-04") and event.delisting_return is not None
    assert COVENTRY not in panel.fallbacks


def test_sentinel_still_trading_classes_have_no_ending_so_holding_them_refuses() -> None:
    panel = _panel()
    for key in STILL_TRADING:
        assert key not in panel.events
        assert key not in panel.fallbacks
        assert _last(key) < month_end("2026-06")
