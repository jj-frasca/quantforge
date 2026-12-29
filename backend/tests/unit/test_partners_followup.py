"""The follow-up asks what partners add to an industry's own trend, on unseen years."""

import gzip
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import linked_table
from scripts import partners_followup as script

from app.research.lab import linked_industries as linked
from app.research.lab import partners_followup as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1926-07", "2026-10", freq="M")
GROUPS = list(linked.GROUPS)
NAMES = [name for members in linked.GROUPS.values() for name in members]
PLACE = [next(i for i, g in enumerate(GROUPS) if n in linked.GROUPS[g]) for n in NAMES]
World = tuple[IndustryPanel, pd.DataFrame, pd.DataFrame]


def _sales(tables: dict[int, int]) -> pd.DataFrame:
    """Each group trades only with the one half a circle away, in both directions."""
    half = len(GROUPS) // 2
    rows = [
        (table, seller, GROUPS[(place + half) % len(GROUPS)], 1.0)
        for table in tables
        for place, seller in enumerate(GROUPS)
    ]
    return pd.DataFrame(rows, columns=["table", "seller", "buyer", "value"])


def _panel(value: np.ndarray) -> IndustryPanel:
    frame = pd.DataFrame(value, MONTHS, NAMES)
    firms, size = (pd.DataFrame(1.0, MONTHS, NAMES) for _ in range(2))
    return IndustryPanel(frame, frame, firms, size, pd.Series(0.01, MONTHS))


def _world(from_partners: float, from_own: float, until: str = "2026-10") -> World:
    """The ten best by partners' year, or by own year, earn more in the next month."""
    rng = np.random.default_rng(11)
    value = 0.01 + rng.normal(0.0, 0.03, (len(MONTHS), len(GROUPS)))[:, PLACE]
    first = [PLACE.index(i) for i in range(len(GROUPS))]
    half = len(GROUPS) // 2
    for month in range(12, MONTHS.get_loc(pd.Period(until, "M")) + 1):
        year = np.log1p(value[month - 12 : month, first]).sum(axis=0)
        for score, edge in ((np.roll(year, half), from_partners), (year, from_own)):
            value[month, np.argsort(-score[PLACE], kind="stable")[:10]] += edge
    return _panel(value), _sales(lab.EARLY_PRINTED), _sales(linked.PRINTED)


def test_news_from_partners_is_found_in_unseen_years() -> None:
    result = lab.run_once(*_world(0.01, 0.0))
    assert (result.unseen.start, result.unseen.end) == ("1927-07", "1974-12")
    assert (result.seen.start, result.seen.end) == ("1975-01", "2026-10")
    assert result.unseen.added_by_partners > 0.05
    assert result.supported


def test_plain_industry_momentum_is_not_mistaken_for_partners() -> None:
    result = lab.run_once(*_world(0.0, 0.01))
    assert result.unseen.own_trend_vs_market > 0.05
    assert result.unseen.added_p > lab.ALPHA
    assert not result.supported


def test_an_effect_that_ends_in_1974_is_not_supported() -> None:
    result = lab.run_once(*_world(0.01, 0.0, until="1974-12"))
    assert result.unseen.added_p <= lab.ALPHA and result.seen.added_by_partners < 0.0
    assert not result.supported


def test_the_usual_share_of_the_other_portfolio_is_taken_out() -> None:
    rng = np.random.default_rng(3)
    own = pd.Series(rng.normal(0.005, 0.02, 400))
    left, share = lab.added(0.6 * own + 0.002, own)
    assert share == pytest.approx(0.6)
    assert np.allclose(left, 0.002)


def test_own_trend_is_shared_like_partners_scores() -> None:
    panel, _, _ = _world(0.0, 0.0)
    trend = lab.own_trend(panel)
    assert trend.iloc[:11].isna().all().all()
    expected = np.log1p(panel.value["Coal"].iloc[:12]).sum()
    assert trend["Coal"].iloc[11] == pytest.approx(expected)
    pd.testing.assert_series_equal(trend["Food"], trend["Beer"], check_names=False)


def test_an_industry_with_no_companies_next_month_is_not_chosen() -> None:
    panel, early, late = _world(0.0, 0.01)
    held = lab.run_once(panel, early, late)
    gap = slice("1943-07", "1944-06")
    best = lab.own_trend(panel).loc["1943-06"].idxmax()
    panel.value.loc[gap, best] = np.nan
    with pytest.raises(ValueError, match="no usable return"):
        lab.run_once(panel, early, late)
    panel.firms.loc[gap, best] = 0.0
    assert lab.run_once(panel, early, late).unseen != held.unseen


def test_a_month_with_few_industries_is_refused() -> None:
    panel, early, late = _world(0.0, 0.0)
    panel.firms.loc["1950-01", NAMES[:20]] = 0.0
    with pytest.raises(ValueError, match="too few"):
        lab.run_once(panel, early, late)


def test_early_tables_are_in_thousands_and_code_74_is_dropped(tmp_path: Path) -> None:
    lines = {
        1947: "07             37                                  2398343                   2741904                  1.2\n",
        1958: "07              37                           4152571\n"
        "74              37                           4152571\n"
        "07              74                           4152571\n"
        "07              14                                49\n",
        1963: "07              37                       4749817    1.3196272\n",
    }
    for year, name in linked_table.EARLY_SOURCES.items():
        (tmp_path / name).write_text(lines[year])
    out = tmp_path / "out.csv.gz"
    linked_table.main([str(out), str(tmp_path), "--early"])
    assert gzip.decompress(out.read_bytes()).decode().splitlines() == [
        "table,seller,buyer,value",
        "1947,Coal,Steel,2398.3",
        "1958,Coal,Steel,4152.6",
        "1963,Coal,Steel,4749.8",
    ]


def test_the_registered_tables_are_complete() -> None:
    early, late = script.sales()
    assert set(early["table"]) == set(lab.EARLY_PRINTED)
    assert set(early["seller"]) | set(early["buyer"]) == set(GROUPS) - {"Meals"}
    assert set(late["table"]) == set(linked.PRINTED)
    assert (early["value"] > 0.0).all() and (late["value"] > 0.0).all()


def test_the_script_runs_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(script, "load", lambda *_: _world(0.0, 0.0))
    args = ["i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"unseen"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)
