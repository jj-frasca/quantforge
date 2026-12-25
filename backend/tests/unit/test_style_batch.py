"""The pre-registered large-company batch is causal, costed and run once (ADR-501)."""

import hashlib
import zipfile
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import style_batch as script

from app.research.lab import style_batch as batch
from app.research.lab.style_batch import (
    IDEAS,
    REASONS,
    SORTS,
    TURNOVER,
    Idea,
    StylePanel,
    build_panel,
    confirm,
    hold,
    mix,
    read_sort,
    screen,
)

INDEX = pd.period_range("1963-07", "2006-12", freq="M")
CUT = pd.Period("1985-06", "M")


def _panel(seed: int = 3) -> StylePanel:
    rng = np.random.default_rng(seed)
    market = pd.Series(rng.normal(0.009, 0.045, len(INDEX)), index=INDEX)
    columns = pd.MultiIndex.from_product([SORTS, range(1, 6)])
    noise = rng.normal(0.0, 0.015, (len(INDEX), len(columns)))
    returns = pd.DataFrame(market.to_numpy()[:, None] + noise, index=INDEX, columns=columns)
    weight = pd.DataFrame(rng.uniform(1.0, 3.0, returns.shape), index=INDEX, columns=columns)
    return StylePanel(returns, weight, market)


@pytest.fixture(scope="module")
def panel() -> StylePanel:
    return _panel()


def _strong(panel: StylePanel) -> StylePanel:
    returns = panel.returns.copy()
    returns[("trend", 5)] += 0.012
    return replace(panel, returns=returns)


def test_every_idea_is_named_once_with_a_reason() -> None:
    assert len({idea.name for idea in IDEAS}) == len(IDEAS)
    assert all(REASONS[idea.family] for idea in IDEAS)


@pytest.mark.parametrize("idea", IDEAS, ids=lambda idea: idea.name)
def test_a_month_never_uses_its_own_or_later_returns_to_choose(
    idea: Idea, panel: StylePanel
) -> None:
    other = _panel(seed=9)
    mixed = StylePanel(
        *(
            pd.concat([getattr(panel, name).loc[:CUT], getattr(other, name).loc[CUT + 1 :]])
            for name in ("returns", "weight", "market")
        )
    )
    pd.testing.assert_series_equal(idea.net(panel).loc[:CUT], idea.net(mixed).loc[:CUT])
    level = replace(mixed, weight=mixed.weight * 0 + 1.0)
    lifted = level.returns.copy()
    lifted.loc[CUT + 1] += 0.01
    gain = idea.net(replace(level, returns=lifted)) - idea.net(level)
    assert gain.loc[CUT + 1] == pytest.approx(0.01)


def test_a_group_pays_for_its_changes_and_the_whole_sort_does_not(panel: StylePanel) -> None:
    equal = replace(panel, weight=panel.weight * 0 + 1.0)
    winners = hold(equal, "trend", (5,))
    assert winners.turnover.iloc[0] == pytest.approx(TURNOVER["trend"] * 0.8)
    assert hold(equal, "trend", range(1, 6)).turnover.abs().max() == pytest.approx(0.0)
    shares = pd.DataFrame({"a": 1.0, "b": 0.0}, index=INDEX)
    shares.iloc[2:] = [0.0, 1.0]
    calm = hold(equal, "risk", (1,))
    net = mix(equal, [winners, calm], shares)
    steady = 2 * 0.001 * TURNOVER["trend"] * 0.8
    assert net.iloc[1] == pytest.approx(winners.gross.iloc[1] - steady)
    switched = 2 * 0.001 * TURNOVER["risk"] * 0.8 + 2 * 0.001
    assert net.iloc[2] == pytest.approx(calm.gross.iloc[2] - switched)


def test_trend_among_styles_holds_the_three_best(panel: StylePanel) -> None:
    returns = panel.returns * 0.0
    for column in (("trend", 5), ("risk", 1), ("beta", 1)):
        returns[column] = 0.02
    flat = replace(panel, returns=returns)
    assert batch.style_trend(flat, 6).iloc[20] == pytest.approx(0.02, abs=0.002)
    assert batch.style_reversal(flat, 36).iloc[60] == pytest.approx(0.0, abs=0.002)


def test_switches_follow_the_past_year_and_past_risk(panel: StylePanel) -> None:
    up = replace(panel, market=panel.market * 0 + 0.01)
    down = replace(panel, market=panel.market * 0 - 0.01)
    winners, calm = batch.blend(panel, batch.WINNERS), batch.blend(panel, batch.CALM)
    pair = (batch.WINNERS, batch.CALM)
    assert batch.after_rises(up, *pair).iloc[30] == pytest.approx(winners.iloc[30])
    assert batch.after_rises(down, *pair).iloc[30] == pytest.approx(calm.iloc[30])
    assert batch.after_calm(panel, *pair).iloc[10] == pytest.approx(calm.iloc[10])
    wild = panel.market.copy()
    wild.iloc[:60] *= 5.0
    later = batch.after_calm(replace(panel, market=wild), *pair)
    assert later.iloc[75] == pytest.approx(winners.iloc[75])


def test_the_screen_ignores_later_months_and_finds_a_real_effect(panel: StylePanel) -> None:
    few = [idea for idea in IDEAS if idea.family in ("winners", "calm", "low_beta")]
    returns = panel.returns.copy()
    returns.loc[batch.SCREEN_END + 1 :] = 0.5
    assert screen(replace(panel, returns=returns), few) == screen(panel, few)
    strong = _strong(panel)
    screened = screen(strong, few)
    assert (screened.start, screened.end) == ("1965-07", "1999-12")
    assert screened.survivors == ["winners_top"]
    result = confirm(strong, strong.market, screened, few)
    assert (result.start, result.end) == ("2000-01", "2006-12")
    assert result.leads == ["winners_top"]
    with pytest.raises(ValueError, match="holdout stays closed"):
        confirm(strong, strong.market, screened.model_copy(update={"survivors": []}), few)


def _section(title: str, frame: pd.DataFrame) -> str:
    lines = [f"  {title}", "," + ",".join(str(c) for c in frame.columns)]
    for month, row in frame.iterrows():
        lines.append(f"{str(month).replace('-', '')}," + ",".join(f"{x:.4f}" for x in row))
    return "\n".join(lines) + "\n\n"


def _text(panel: StylePanel, sort: str, size: str = "Average Market Cap") -> str:
    names = [f"S{i}" for i in range(15)] + [f"ME4 {i}" for i in range(5)]
    names += [f"BIG {i}" for i in range(5)]
    value = pd.DataFrame(-99.99, index=INDEX, columns=names)
    value[names[-5:]] = panel.returns[sort].to_numpy() * 100.0
    caps = pd.DataFrame(1.0, index=INDEX, columns=names)
    caps[names[-5:]] = panel.weight[sort].to_numpy()
    return (
        _section("Average Value Weighted Returns -- Monthly", value)
        + _section("Number of Firms in Portfolios", value * 0 + 2.0)
        + _section(size, caps)
        + "Value Weight Average of BE/ME Calculated for June\n196307, never, read\n"
    )


def test_the_library_text_is_read_up_to_the_book_values(panel: StylePanel) -> None:
    returns, weight = read_sort(_text(panel, "beta"))
    assert returns.to_numpy() == pytest.approx(panel.returns["beta"].to_numpy(), abs=1e-5)
    assert weight.to_numpy() == pytest.approx(2.0 * panel.weight["beta"].to_numpy(), abs=1e-3)
    assert read_sort(_text(panel, "beta", "Average Firm Size"))[1].equals(weight)


def test_two_sizes_are_joined_by_value() -> None:
    months = INDEX[:1]
    names = [f"C{i}" for i in range(10)]
    row = pd.DataFrame([[10.0] * 5 + [-10.0] * 5], index=months, columns=names)
    firms = row * 0 + 1.0
    size = pd.DataFrame([[1.0] * 5 + [3.0] * 5], index=months, columns=names)
    text = (
        _section("Average Value Weighted Returns -- Monthly", row)
        + _section("Number of Firms in Portfolios", firms)
        + _section("Average Firm Size", size)
    )
    returns, weight = read_sort(text)
    assert returns.loc[months[0], 1] == pytest.approx(-0.05)
    assert weight.loc[months[0], 1] == pytest.approx(4.0)


def test_a_missing_group_is_refused(panel: StylePanel) -> None:
    texts = {sort: _text(panel, sort) for sort in SORTS}
    built = build_panel(texts, panel.market)
    assert built.returns.shape == (len(INDEX), 30)
    returns = panel.returns.copy()
    returns.iloc[5, 0] = -0.9999
    texts[SORTS[0]] = _text(replace(panel, returns=returns), SORTS[0])
    with pytest.raises(ValueError, match="missing month"):
        build_panel(texts, panel.market)


def _zip(path: Path, text: str) -> str:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("data.csv", text)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_each_stage_runs_once_and_in_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, panel: StylePanel
) -> None:
    data, out = tmp_path / "data", tmp_path / "out"
    data.mkdir()
    strong = _strong(panel)
    factors = pd.DataFrame({"Mkt-RF": panel.market * 100.0, "RF": 0.0})
    files = {
        sort: (f"{sort}.zip", _zip(data / f"{sort}.zip", _text(strong, sort))) for sort in SORTS
    }
    files["market"] = ("m.zip", _zip(data / "m.zip", _section("Factors", factors)))
    monkeypatch.setattr(script, "FILES", files)
    daily = pd.date_range("1999-12-01", "2006-12-31", freq="B", tz="America/New_York")
    closes = pd.Series(np.linspace(100.0, 120.0, len(daily)), index=daily)
    monkeypatch.setattr(script, "fetch_total_return_closes", lambda: closes)
    args = [str(data), str(out)]
    with pytest.raises(SystemExit, match="screen first"):
        script.main(["confirm", *args])
    script.main(["screen", *args])
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["screen", *args])
    script.main(["confirm", *args])
    assert sorted(path.name for path in out.iterdir()) == ["confirm.json", "screen.json"]
    with pytest.raises(SystemExit, match="runs once"):
        script.main(["confirm", *args])
    (out / "confirm.json").rename(tmp_path / "old.json")
    nobody = screen(panel, IDEAS[:3]).model_copy(update={"survivors": []})
    (out / "screen.json").write_text(nobody.model_dump_json())
    with pytest.raises(SystemExit, match="holdout stays closed"):
        script.main(["confirm", *args])
    monkeypatch.setattr(script, "FILES", files | {"trend": ("m.zip", "0")})
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load_panel(data)
