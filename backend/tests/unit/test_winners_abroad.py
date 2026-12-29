"""The foreign test of large winners is costed, complete and run once (ADR-504)."""

import hashlib
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import winners_abroad as script

from app.research.lab import winners_abroad as module
from app.research.lab.winners_abroad import region_returns, run_once

INDEX = pd.period_range("1990-11", "2026-10", freq="M")
NAMES = [f"S{i}" for i in range(15)] + [f"C{i}" for i in range(10)]


def _section(title: str, frame: pd.DataFrame) -> str:
    lines = [f"  {title}", "," + ",".join(str(c) for c in frame.columns)]
    for month, row in frame.iterrows():
        lines.append(f"{str(month).replace('-', '')}  ," + ",".join(f"{x:.6f}" for x in row))
    return "\n".join(lines) + "\n\n"


def _region(seed: int, boost: float = 0.0) -> tuple[str, pd.Series]:
    rng = np.random.default_rng(seed)
    market = pd.Series(rng.normal(0.006, 0.05, len(INDEX)), index=INDEX)
    noise = rng.normal(0.0, 0.02, (len(INDEX), 25))
    value = pd.DataFrame(market.to_numpy()[:, None] + noise, index=INDEX, columns=NAMES)
    value[["C4", "C9"]] += boost
    ones = pd.DataFrame(1.0, index=INDEX, columns=NAMES)
    text = (
        _section("Average Value Weighted Returns -- Monthly", value * 100.0)
        + _section("Number of Firms in Portfolios", ones)
        + _section("Average Firm Size", ones)
    )
    return text, market


def test_winners_pay_for_their_trading() -> None:
    text, market = _region(1)
    frame = region_returns(text, market)
    cost = 2.0 * module.TRADING_COST * 0.345 * 0.8
    sections = module.read_sort(text)[0]
    assert (sections[5] - frame["winners"]).to_numpy() == pytest.approx(cost)
    assert frame["large"].to_numpy() == pytest.approx(sections.mean(axis=1).to_numpy())


def test_a_real_effect_is_supported_and_noise_is_not() -> None:
    noise = {str(i): region_returns(*_region(i)) for i in range(3)}
    strong = {str(i): region_returns(*_region(i, 0.006)) for i in range(3)}
    us = noise["0"]["market"]
    assert not run_once(noise, us).supported
    result = run_once(strong, us)
    assert result.supported
    assert (result.start, result.end) == ("1990-11", "2026-10")
    assert set(result.by_region) == {"0", "1", "2"}
    faded = {name: frame.copy() for name, frame in strong.items()}
    for frame in faded.values():
        frame.loc[module.RECENT :, "winners"] -= 0.007
    assert not run_once(faded, us).supported


def test_gaps_and_unequal_regions_are_refused() -> None:
    text, market = _region(1)
    with pytest.raises(ValueError, match="missing month"):
        region_returns(text, market.drop(INDEX[7]))
    frame = region_returns(text, market)
    with pytest.raises(ValueError, match="different months"):
        run_once({"a": frame, "b": frame.iloc[1:]}, market)


def _zip(path: Path, text: str) -> str:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("d.csv", text)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_the_test_runs_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    files = {}
    for number, name in enumerate(script.FILES):
        text, market = _region(number)
        factors = pd.DataFrame({"Mkt-RF": market * 100.0, "RF": 0.0})
        files[name] = _zip(tmp_path / name, text if "Prior" in name else _section("F", factors))
    monkeypatch.setattr(script, "FILES", files)
    args = [str(tmp_path), str(tmp_path / "out")]
    script.main(args)
    with pytest.raises(SystemExit, match="runs once"):
        script.main(args)
    monkeypatch.setattr(script, "FILES", dict.fromkeys(files, "0"))
    with pytest.raises(SystemExit, match="not the registered file"):
        script.load(tmp_path)
