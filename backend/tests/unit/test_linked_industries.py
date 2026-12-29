"""The linked-industry batch uses only printed tables and decides by its fixed rule."""

import gzip
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import linked_batch as script
from scripts import linked_table

from app.research.lab import linked_industries as lab
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1973-01", "2026-10", freq="M")
LINKED = [name for members in lab.GROUPS.values() for name in members]
NAMES = [*LINKED, "Gold", "Other"]


def _panel(value: np.ndarray, market: float = 0.01) -> IndustryPanel:
    frame = pd.DataFrame(value, MONTHS, NAMES)
    firms, size = (pd.DataFrame(1.0, MONTHS, NAMES) for _ in range(2))
    return IndustryPanel(frame, frame, firms, size, pd.Series(market, MONTHS))


def _sales() -> pd.DataFrame:
    """Each group sells to the next two, and the partners differ between tables."""
    names = list(lab.GROUPS)
    rows = [
        (table, seller, names[(place + step + shift) % len(names)], 3.0 / shift)
        for step, table in enumerate(lab.PRINTED)
        for place, seller in enumerate(names)
        for shift in (1, 2)
    ]
    return pd.DataFrame(rows, columns=["table", "seller", "buyer", "value"])


def _world(edge: float) -> tuple[IndustryPanel, pd.DataFrame]:
    """Industries whose customers did best last month earn `edge` more this month."""
    sales = _sales()
    value = 0.01 + np.random.default_rng(7).normal(0.0, 0.02, (len(MONTHS), len(NAMES)))
    names = list(lab.GROUPS)
    place = [names.index(next(g for g in names if n in lab.GROUPS[g])) for n in LINKED]
    members = [[NAMES.index(n) for n in lab.GROUPS[g]] for g in names]
    for month in range(24, len(MONTHS)):
        decided = MONTHS[month - 1]
        step = sum(decided >= pd.Period(f"{year}-12", "M") for year in lab.PRINTED.values()) - 1
        if step >= 0:
            last = np.array([value[month - 1, columns].mean() for columns in members])
            news = (2.0 * np.roll(last, -step - 1) + np.roll(last, -step - 2)) / 3.0
            value[month, np.argsort(-news[place], kind="stable")[:10]] += edge
    return _panel(value), sales


@pytest.fixture(scope="module")
def strong() -> tuple[IndustryPanel, pd.DataFrame]:
    return _world(0.01)


def test_every_paired_industry_is_used_once() -> None:
    assert len(LINKED) == len(set(LINKED)) == 47
    assert set(linked_table.CODES) == set(lab.GROUPS)
    codes = [code for group in linked_table.CODES.values() for code in group.split()]
    assert len(codes) == len(set(codes))


def test_customers_and_suppliers_are_weighted_by_sales() -> None:
    value = np.zeros((len(MONTHS), len(NAMES)))
    month = MONTHS.get_loc(pd.Period("1975-06", "M"))
    value[month, NAMES.index("Coal")] = 0.10
    sales = _sales()
    sales = sales[sales["table"] != 1967]
    first = pd.DataFrame(
        [
            (1967, "Mines", "Coal", 30.0),
            (1967, "Mines", "Oil", 10.0),
            (1967, "Coal", "Steel", 5.0),
        ],
        columns=sales.columns,
    )
    scores = lab.scores(_panel(value), pd.concat([first, sales]))
    assert set(scores) == set(lab.REASONS)
    assert scores["customers_month"].iloc[month]["Mines"] == pytest.approx(0.075)
    assert scores["suppliers_month"].iloc[month]["Steel"] == pytest.approx(0.10)
    assert np.isnan(scores["customers_month"].iloc[month]["Steel"])
    assert scores["customers_month"].iloc[month + 1]["Mines"] == 0.0


def test_a_table_is_used_only_once_it_is_printed() -> None:
    value = np.random.default_rng(1).normal(0.0, 0.05, (len(MONTHS), len(NAMES)))
    sales = _sales()
    changed = sales.copy()
    changed.loc[changed["table"] == 1972, "value"] = np.arange(80.0) + 1.0
    before, after = (lab.scores(_panel(value), table) for table in (sales, changed))
    for idea in lab.REASONS:
        moved = (before[idea] - after[idea]).abs().max(axis=1) > 1e-12
        assert moved[moved].index[0] == pd.Period("1979-12", "M")
        assert moved[moved].index[-1] == pd.Period("1984-11", "M")
        assert before[idea].loc[:"1974-11"].isna().all().all()


def test_shared_industries_are_weighted_by_size() -> None:
    value = np.zeros((len(MONTHS), len(NAMES)))
    value[:, NAMES.index("Food")] = 0.03
    value[:3, NAMES.index("Soda")] = np.nan
    panel = _panel(value)
    panel.size.loc[:, "Beer"] = 3.0
    found = lab.group_returns(panel)["Food"]
    assert found.iloc[0] == pytest.approx(0.03 / 4.0)
    assert found.iloc[5] == pytest.approx(0.03 / 5.0)


def test_scores_do_not_look_ahead() -> None:
    value = np.random.default_rng(2).normal(0.0, 0.05, (len(MONTHS), len(NAMES)))
    later = value.copy()
    later[300:] += 0.5
    old, new = (lab.scores(_panel(v), _sales()) for v in (value, later))
    for idea in lab.REASONS:
        pd.testing.assert_frame_equal(old[idea].iloc[:300], new[idea].iloc[:300])


def test_a_real_effect_is_found(strong: tuple[IndustryPanel, pd.DataFrame]) -> None:
    result = lab.run_once(*strong)
    assert (result.start, result.end) == ("1975-01", "2026-10")
    found = result.ideas["customers_month"]
    assert found.supported
    assert found.yearly_vs_linked_industries > 0.05
    for idea in result.ideas.values():
        assert idea.adjusted_p >= idea.p_vs_market
        assert 0.0 < idea.yearly_turnover <= 12.0


def test_an_effect_that_ends_with_the_studied_years_is_not_supported(
    strong: tuple[IndustryPanel, pd.DataFrame],
) -> None:
    value = strong[0].value.copy()
    value.loc[lab.STUDIED_UNTIL + 1 :] = 0.0099
    idea = lab.run_once(_panel(value.to_numpy()), strong[1]).ideas["customers_month"]
    assert idea.adjusted_p <= lab.ALPHA and idea.later_years_vs_market < 0.0
    assert not idea.supported


def test_beating_the_market_with_every_industry_is_not_support() -> None:
    panel, sales = _world(0.0)
    result = lab.run_once(_panel(panel.value.to_numpy() + 0.01), sales)
    worse = [i for i in result.ideas.values() if i.yearly_vs_linked_industries <= 0.0]
    assert worse and all(i.adjusted_p <= lab.ALPHA for i in result.ideas.values())
    assert not any(i.supported for i in worse)


def test_unusable_data_is_refused() -> None:
    panel, sales = _world(0.0)
    with pytest.raises(ValueError, match="every registered table"):
        lab.scores(panel, sales[sales["table"] != 1982])
    with pytest.raises(ValueError, match="different groups"):
        lab.scores(panel, sales.assign(buyer=sales["seller"]))
    with pytest.raises(ValueError, match="positive"):
        lab.scores(panel, sales.assign(value=0.0))
    lacking = IndustryPanel(
        *(
            getattr(panel, name).drop(columns="Coal")
            for name in ("value", "equal", "firms", "size")
        ),
        panel.market,
    )
    with pytest.raises(ValueError, match="lack"):
        lab.run_once(lacking, sales)
    holed = _panel(panel.value.to_numpy().copy())
    holed.value.loc["2010-01"] = np.nan
    with pytest.raises(ValueError, match=r"no usable return|too few"):
        lab.run_once(holed, sales)
    panel.firms.loc["2000-01":, LINKED[:20]] = 0.0
    with pytest.raises(ValueError, match="too few"):
        lab.run_once(panel, sales)


@pytest.mark.parametrize(
    ("code", "group"),
    [
        ("05", "Mines"),
        ("  5+6", "Mines"),
        ("29", "Drugs"),
        ("29A", "Drugs"),
        ("29B", "Hshld"),
        ("65A  ", "Trans"),
        ("80", None),
        ("91", None),
    ],
)
def test_codes_of_every_table_find_their_group(code: str, group: str | None) -> None:
    assert linked_table.group_of(code) == group


def test_the_table_reads_the_official_files(tmp_path: Path) -> None:
    text = {
        1967: "07              37                         507.5           0.18986          0.23337\n",
        1972: "07     37     26.4      0         0.0436093 0.0424742 \n",
        1977: "07          37          1336.3        0         0.0315851     0.0337406\n",
        1982: " 737    163578    765547         0\n 737                    12\n",
        1987: "    7    37 2       100.0       0.0\n    7    38 2        20.5       0.0\n",
        1992: "07   ,37   ,2,1213,0,1\n07   ,07   ,2,5,0,0\n07   ,91   ,2,5,0,0\n07   ,14   ,2,-3,0,0\n",
    }
    for year, name in linked_table.SOURCES.items():
        (tmp_path / name).write_text(text[year])
    out = tmp_path / "out.csv.gz"
    linked_table.main([str(out), str(tmp_path)])
    assert gzip.decompress(out.read_bytes()).decode().splitlines() == [
        "table,seller,buyer,value",
        "1967,Coal,Steel,507.5",
        "1972,Coal,Steel,26.4",
        "1977,Coal,Steel,1336.3",
        "1982,Coal,Steel,16357.8",
        "1987,Coal,Steel,120.5",
        "1992,Coal,Steel,1213.0",
    ]


def test_the_script_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, strong: tuple[IndustryPanel, pd.DataFrame]
) -> None:
    monkeypatch.setattr(script, "load", lambda *_: strong)
    args = ["i.zip", "f.zip", str(tmp_path / "out")]
    script.main(args)
    assert '"customers_month"' in (tmp_path / "out" / "result.json").read_text()
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)


def test_the_registered_table_is_complete() -> None:
    sales = script.sales()
    assert set(sales["table"]) == set(lab.PRINTED)
    assert set(sales["seller"]) | set(sales["buyer"]) == set(lab.GROUPS)


def test_an_unregistered_file_is_refused(tmp_path: Path) -> None:
    wrong = tmp_path / "wrong.zip"
    wrong.write_bytes(b"x")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(wrong, wrong)
