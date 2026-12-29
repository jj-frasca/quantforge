"""The filing batch uses only filings known in time, and looks at returns once (ADR-503)."""

import gzip
import hashlib
import zipfile
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import filing_batch as script
from scripts import filing_counts as counts

from app.research.lab import filing_batch as batch
from app.research.lab.filing_batch import (
    REASONS,
    FilingPanel,
    build_filing_panel,
    run_once,
    scores,
)
from app.research.lab.industry_batch import IndustryPanel

MONTHS = pd.period_range("1994-01", "2026-10", freq="M")
NAMES = [f"I{i:02d}" for i in range(25)]


def _panel(seed: int = 2) -> FilingPanel:
    rng = np.random.default_rng(seed)
    shape = (len(MONTHS), len(NAMES))

    def frame(values: np.ndarray) -> pd.DataFrame:
        return pd.DataFrame(values, index=MONTHS, columns=NAMES)

    market = pd.Series(rng.normal(0.008, 0.04, len(MONTHS)), index=MONTHS)
    value = frame(market.to_numpy()[:, None] + rng.normal(0.0, 0.03, shape))
    industries = IndustryPanel(value, value, frame(np.ones(shape)), frame(np.ones(shape)), market)
    groups = [*counts.GROUPS, "active", "new", "quiet", "days_late"]
    table = {name: frame(rng.poisson(4.0, shape).astype(float)) for name in groups}
    table["active"] = frame(np.full(shape, 50.0))
    return FilingPanel(industries, table)


@pytest.fixture(scope="module")
def panel() -> FilingPanel:
    return _panel()


def test_every_setting_has_a_family_with_a_reason(panel: FilingPanel) -> None:
    made = scores(panel)
    assert len(made) == 28
    assert {family for family, _ in made.values()} == set(REASONS)


def test_no_score_uses_a_later_month(panel: FilingPanel) -> None:
    cut = pd.Period("2010-03", "M")
    other = _panel(seed=7).counts
    mixed = {
        name: pd.concat([frame.loc[:cut], other[name].loc[cut + 1 :]])
        for name, frame in panel.counts.items()
    }
    before, after = scores(panel), scores(replace(panel, counts=mixed))
    for name, (_, score) in before.items():
        pd.testing.assert_frame_equal(score.loc[:cut], after[name][1].loc[:cut])


def test_known_scores(panel: FilingPanel) -> None:
    one = {name: frame * 0.0 for name, frame in panel.counts.items()}
    one["active"] = one["active"] + 10.0
    one["listing"].loc["2005-06", "I03"] = 5.0
    one["new"].loc["2005-06", "I04"] = 2.0
    one["quiet"].loc["2005-06", "I05"] = 3.0
    made = scores(replace(panel, counts=one))
    at = pd.Period("2005-09", "M")
    assert made["few_listing_level"][1].loc[at, "I03"] == pytest.approx(-0.5)
    assert made["few_listing_change"][1].loc[at + 12, "I03"] == pytest.approx(0.5)
    assert made["few_newcomers"][1].loc[at, "I04"] == pytest.approx(-0.2)
    assert made["net_exit"][1].loc[at, "I05"] == pytest.approx(0.3)
    assert made["little_supply"][1].loc[at].idxmin() == "I03"
    one["quarterly"] = one["quarterly"] + 1.0
    one["days_late"] = one["days_late"] + 40.0
    one["days_late"].loc["2006-01":, "I06"] = 30.0
    made = scores(replace(panel, counts=one))
    assert made["faster_reports"][1].loc["2006-06", "I06"] == pytest.approx(10.0)


def test_a_real_effect_is_a_lead_and_noise_is_not(panel: FilingPanel) -> None:
    few = ["few_late_level", "few_plan_level", "more_news"]
    market = panel.industries.market
    assert run_once(panel, market, few).leads == []
    good = scores(panel)["few_late_level"][1].rank(axis=1, ascending=False) <= 10
    value = panel.industries.value + 0.01 * good.shift(1, fill_value=False)
    strong = replace(panel, industries=replace(panel.industries, value=value))
    result = run_once(strong, market, few)
    assert result.leads == ["few_late_level"]
    assert (result.screen.start, result.screen.end) == ("1998-07", "2026-10")
    faded = value.copy()
    faded.loc[batch.MIDDLE + 1 :] -= 0.014 * good.shift(1, fill_value=False)
    half = replace(panel, industries=replace(panel.industries, value=faded))
    assert run_once(half, market, few).active_by_half["few_late_level"].second < 0.0
    assert run_once(half, market, few).leads == []


def test_other_industries_are_refused(panel: FilingPanel) -> None:
    index = pd.MultiIndex.from_product([MONTHS[:1], ["X"]], names=["month", "industry"])
    with pytest.raises(ValueError, match="other industries"):
        build_filing_panel(panel.industries, pd.DataFrame({"active": [1]}, index=index))


HEAD = "Form Type   Company Name      CIK         Date Filed  File Name\n---\n"


def test_index_lines_are_read_by_form() -> None:
    text = HEAD + (
        "NT 10-K     A 10-Q CO 12      77          1999-03-31  edgar/data/77/a.txt   \n"
        "4           SOMEONE           78          1999-03-31  edgar/data/78/b.txt\n"
        "10-Q        B CO              79          19990402    edgar/data/79/c.txt\n"
    )
    assert counts.read_index(text.splitlines()) == {
        (77, "late", "19990331"),
        (79, "quarterly", "19990402"),
    }
    with pytest.raises(ValueError, match="unreadable"):
        counts.read_index((HEAD + "10-Q        B CO    no numbers").splitlines())


DEFINITIONS = """ 1 Agric  Agriculture
          0100-0199 Crops

 2 Food   Food Products
          2000-2009 Food
"""


def test_companies_get_an_industry_and_trusts_get_none() -> None:
    codes = pd.Series({1: 150, 2: 2005, 3: 9999, 4: 6189, 5: 6770})
    assert counts.industry_of(codes, DEFINITIONS).to_dict() == {1: "Agric", 2: "Food", 3: "Other"}


def test_a_filing_on_the_last_weekday_counts_a_month_later() -> None:
    filed = pd.Series(pd.to_datetime(["2024-06-27", "2024-06-28", "2024-06-30", "2024-07-30"]))
    assert counts.decision_month(filed).astype(str).tolist() == [
        "2024-06",
        "2024-07",
        "2024-07",
        "2024-07",
    ]


def _events(rows: list[tuple[int, str, str, str]]) -> pd.DataFrame:
    frame = pd.DataFrame(rows, columns=["company", "group", "filed", "industry"])
    return frame.assign(filed=pd.to_datetime(frame["filed"]))


def test_companies_are_counted_as_active_new_and_quiet() -> None:
    table = counts.count(
        _events(
            [
                (1, "quarterly", "2020-02-10", "A"),
                (1, "quarterly", "2020-05-11", "A"),
                (2, "quarterly", "2020-02-10", "B"),
                (2, "news", "2021-06-10", "B"),
            ]
        )
    )
    a, b = table.xs("A", level="industry"), table.xs("B", level="industry")
    assert a["new"].sum() == 1
    assert a.loc["2020-02", "days_late"] == 41
    assert a["active"].loc["2020-02":"2021-04"].eq(1).all()
    assert a["active"].loc["2021-05":].eq(0).all()
    assert list(a.index[a["quiet"] == 1].astype(str)) == ["2021-02"]
    assert list(b.index[b["quiet"] == 1].astype(str)) == ["2020-11"]
    assert b.loc["2021-06", "news"] == 1


def _zip(path: Path, text: str) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("d.txt", text)
    return path


def test_the_builder_writes_the_same_file_each_time(tmp_path: Path) -> None:
    indexes = tmp_path / "idx"
    indexes.mkdir()
    line = "10-Q        B CO              79          1999-04-02  edgar/data/79/c.txt\n"
    with gzip.open(indexes / "1999-2.gz", "wt") as out:
        out.write(HEAD + line)
    (tmp_path / "sic.csv").write_text("79,2001\n")
    definitions = _zip(tmp_path / "d.zip", DEFINITIONS)
    written = []
    for name in ("one.csv.gz", "two.csv.gz"):
        counts.main([str(p) for p in (indexes, tmp_path / "sic.csv", definitions, tmp_path / name)])
        written.append((tmp_path / name).read_bytes())
    assert written[0] == written[1]
    assert pd.read_csv(tmp_path / "one.csv.gz")["industry"].tolist() == ["Food"]


def test_the_batch_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, panel: FilingPanel
) -> None:
    table = pd.DataFrame({name: frame.stack() for name, frame in panel.counts.items()})
    table.index.names = ["month", "industry"]
    path = tmp_path / "counts.csv.gz"
    table.to_csv(path)
    monkeypatch.setattr(script, "COUNTS", path)
    monkeypatch.setattr(script, "SHA256", hashlib.sha256(path.read_bytes()).hexdigest())
    zips = [_zip(tmp_path / name, "text") for name in ("i.zip", "f.zip")]
    for name, file in zip(("INDUSTRY_SHA256", "FACTOR_SHA256"), zips, strict=True):
        monkeypatch.setattr(script, name, hashlib.sha256(file.read_bytes()).hexdigest())
    monkeypatch.setattr(script, "build_panel", lambda *_: panel.industries)
    days = pd.date_range("1998-05-01", "2026-10-31", freq="B", tz="America/New_York")
    closes = pd.Series(np.linspace(100.0, 900.0, len(days)), index=days)
    monkeypatch.setattr(script, "fetch_total_return_closes", lambda start: closes)
    args = [*map(str, zips), str(tmp_path / "out")]
    script.main(args)
    assert [p.name for p in (tmp_path / "out").iterdir()] == ["result.json"]
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    monkeypatch.setattr(script, "SHA256", "0")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(Path("i.zip"), Path("f.zip"))
