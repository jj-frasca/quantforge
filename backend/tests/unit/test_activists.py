"""Closed-end funds after an outside investor's report (ADR-568), on made-up prices."""

import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import activists as script

from app.research.lab import activists as lab
from app.research.lab.bonds_on_top import END
from app.research.lab.fund_discounts import HEDGES, SIZE, START, FundPanel

MONTHS = pd.period_range("2009-02", END, freq="M")
NAMES = [f"F{number:02d}" for number in range(40)]
RANDOM = np.random.default_rng(7)
BILLS = pd.Series(0.001, MONTHS)
HEDGE = pd.DataFrame(
    RANDOM.normal(0.004, [0.045, 0.02, 0.025, 0.015], (len(MONTHS), 4)), MONTHS, list(HEDGES)
)


def _filings() -> pd.DataFrame:
    """Two investors' reports a month, and one of a bank that must not count."""
    rows = []
    for number, month in enumerate(pd.period_range("2011-01", END, freq="M")):
        for step, kind in ((0, "investor"), (7, "investor"), (19, "bank or insurer")):
            rows.append((f"{month}-15", NAMES[(number * 3 + step) % 40], kind))
    return pd.DataFrame(rows, columns=["filed", "fund", "kind"])


def _table(values: np.ndarray) -> pd.DataFrame:
    return pd.DataFrame(values, MONTHS, NAMES)


def _world(edge: float) -> script.Data:
    """Funds follow shares. Those with a report in the last twelve months earn `edge` more."""
    noise = np.random.default_rng(1).normal(0.0, 0.01, (len(MONTHS), 40))
    value = _table(HEDGE["SPY"].to_numpy()[:, None] + noise)
    arrived = lab.arrivals(_filings(), value.columns, MONTHS).astype(float)
    lead = (arrived.rolling(12, min_periods=1).max() > 0.0).shift(1, fill_value=False)
    price = value + edge * lead.to_numpy(dtype=float)
    flat = _table(np.full(value.shape, 1e6))
    panel = FundPanel(_table(np.full(value.shape, -0.1)), price, value, flat)
    return HEDGE["SPY"], BILLS, panel, HEDGE, _filings()


def test_a_report_on_the_last_weekday_counts_for_the_next_month() -> None:
    rows = [
        ("2020-01-30", "F00", "investor"),
        ("2020-01-31", "F01", "investor"),
        ("2020-02-28", "F02", "investor"),
        ("2020-01-10", "F03", "bank or insurer"),
        ("2020-01-10", "F04", "own manager"),
        ("2020-01-10", "XX", "investor"),
    ]
    filings = pd.DataFrame(rows, columns=["filed", "fund", "kind"])
    months = pd.period_range("2020-01", "2020-03", freq="M")
    found = lab.arrivals(filings, pd.Index(NAMES), months)
    assert [list(found.columns[found.loc[month]]) for month in months] == [
        ["F00"],
        ["F01"],
        ["F02"],
    ]


def test_a_fund_is_held_for_twelve_months_with_a_tenth_at_most() -> None:
    months = pd.period_range("2020-01", periods=15, freq="M")
    arrived = pd.DataFrame(False, months, NAMES)
    arrived.iloc[0, 0] = arrived.iloc[5, 0] = arrived.iloc[2, 1] = True
    arrived.iloc[14, 2:22] = True
    allowed = pd.DataFrame(True, months, NAMES)
    allowed.iloc[3, 1] = False
    parts = lab.choose(arrived, allowed)
    assert (parts["F00"] > 0.0).tolist() == [True] * 15
    assert (parts["F01"] > 0.0).tolist() == [False] * 2 + [True, False] + [True] * 10 + [False]
    assert parts.iloc[4, 0] == pytest.approx(0.1)
    assert parts.iloc[14].sum() == pytest.approx(1.0) and parts.iloc[14, 0] == pytest.approx(1 / 21)


def test_an_edge_is_found_and_noise_is_not() -> None:
    found = lab.look(*_world(0.01))
    assert (found.look.start, found.look.end) == (str(START), str(END))
    idea = found.look.ideas["activists_arrive"]
    assert idea.supported
    assert found.average_funds_held > 15.0 and found.average_part_used == pytest.approx(1.0)
    costs = 2.0 * found.yearly_turnover * 0.0025 + 2.0 * 0.005
    assert idea.yearly_vs_market == pytest.approx(SIZE * (0.12 - costs), abs=0.01)
    assert found.yearly_vs_all_funds > 0.0
    assert not lab.look(*_world(0.0)).look.ideas["activists_arrive"].supported


def test_unused_money_earns_and_costs_nothing() -> None:
    _, bills, panel, hedges, _ = _world(0.0)
    found = lab.exposures(panel, hedges, bills)
    none = lab.allowed_funds(panel, found).astype(float) * 0.0
    gain, turnover = lab._hedged(none, panel, hedges, bills, found)
    assert (gain == 0.0).all() and turnover == 0.0


def test_data_that_does_not_cover_the_span_is_refused() -> None:
    market, bills, panel, hedges, filings = _world(0.0)
    with pytest.raises(ValueError, match="tested months"):
        lab.look(market.iloc[:-1], bills, panel, hedges, filings)
    late = FundPanel(*(frame.loc["2010-01":] for frame in panel))
    with pytest.raises(ValueError, match="no history"):
        lab.look(market, bills, late, hedges, filings)


def test_the_stored_filings_are_whole() -> None:
    filings = script.load_filings()
    assert len(filings) == 265
    assert (filings["kind"] == "investor").sum() == 153
    assert not filings["accession"].isna().any() and filings["filed"].is_monotonic_increasing


def test_the_script_reads_the_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    funds, hedges, factors = (tmp_path / name for name in ("f.csv", "h.csv", "k.zip"))
    funds.write_text(
        "month,fund,discount,price_return,value_return,daily_dollars\n2020-01,A,-0.1,0.02,0.01,5\n"
    )
    hedges.write_text("month,fund,price_return\n2020-01,SPY,0.03\n")
    with zipfile.ZipFile(factors, "w") as archive:
        archive.writestr("F.csv", "x\n\n,Mkt-RF,SMB,HML,RF\n202001, 3.0, 0, 0, 0.5\n")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(funds, hedges, factors)
    monkeypatch.setattr(script, "registered", lambda path, _: path)
    market, bills, panel, owed, _ = script.load(funds, hedges, factors)
    assert market.iloc[0] == pytest.approx(0.035) and bills.iloc[0] == pytest.approx(0.005)
    assert panel.price_return["A"].tolist() == [0.02] and owed["SPY"].tolist() == [0.03]


def test_the_script_checks_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.01))
    script.main(["check", "f.csv", "h.csv", "k.zip"])
    assert "0 missing returns of held funds" in capsys.readouterr().out
    args = ["run", "f.csv", "h.csv", "k.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"activists_arrive"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    with pytest.raises(SystemExit):
        script.main(args[:4])
