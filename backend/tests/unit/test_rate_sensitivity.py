"""Synthetic ADR-518 fixtures only, including a complete offline CLI run."""

import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest
from scripts import rate_sensitivity as cli

from app.research.lab import rate_sensitivity as study


def panel() -> tuple[pd.DataFrame, pd.DataFrame]:
    dates = pd.period_range("1969-10", "2026-10", freq="M")
    rng = np.random.default_rng(77)
    rf = np.arange(len(dates)) * 0.000001 + 0.00001 * (np.arange(len(dates)) % 2)
    excess = rng.normal(0, 0.02, len(dates))
    factors = pd.DataFrame({"Mkt-RF": excess, "RF": rf}, index=dates)
    changes = np.diff(rf, prepend=0)
    names = [f"I{i}" for i in range(49)]
    values = np.outer(changes, np.arange(49)) + np.outer(excess, np.linspace(1.5, 0.5, 49))
    return pd.DataFrame(values, index=dates, columns=names), factors


def test_signal_uses_old_data_and_controls_market() -> None:
    assets, factors = panel()
    first = pd.Period("1975-01", "M")
    assets.loc[first - 3, "I48"] = np.nan
    selected, equal = study.weights(assets, factors, first)
    assert list(selected[selected > 0].index) == [f"I{i}" for i in range(38, 48)]
    assert equal["I48"] == 0 and equal["I47"] == 1 / 48
    assets.loc[first - 2 :] = np.nan
    factors.loc[first - 2 :] = np.nan
    pd.testing.assert_series_equal(study.weights(assets, factors, first)[0], selected)
    # A negative direction with a positive local regression slope.
    factors.loc[first - 3, "RF"] -= 0.0001
    assets.loc[first - 3, :"I47"] -= np.arange(48) * 0.0001
    picked, _ = study.weights(assets, factors, first)
    assert list(picked[picked > 0].index) == [f"I{i}" for i in range(10)]


def test_neutral_minimum_and_rank() -> None:
    assets, factors = panel()
    first = pd.Period("1975-01", "M")
    factors.loc[first - 3, "RF"] = factors.loc[first - 9, "RF"]
    picked, equal = study.weights(assets, factors, first)
    pd.testing.assert_series_equal(picked, equal)
    factors["RF"] = np.arange(len(factors)) * 0.0001
    with pytest.raises(ValueError, match="rank"):
        study.weights(assets, factors, first)
    assets.iloc[1, 9:] = np.nan
    with pytest.raises(ValueError, match="ten"):
        study.weights(assets, factors, first)


def test_account_compounds_entry_drift_and_liquidation() -> None:
    assets, factors = panel()
    first = pd.Period("1975-01", "M")
    months = pd.period_range(first, periods=3, freq="M")
    assets.loc[months] = 0
    assets.loc[first, "I48"] = 1
    assets.loc[first + 1, "I48"] = -0.5
    paths, summary = study.window(assets, factors, months)
    assert len(paths) == 3
    assert (1 + paths["rule"]).prod() == pytest.approx(0.999 / 1.001)
    assert summary["rule"]["turnover"] == pytest.approx(2 / 1.001)
    assert summary["rule"]["max_drawdown"] == pytest.approx(0.999 / 1.1 - 1)
    assert (1 + paths["market"]).prod() == pytest.approx(
        (1 + factors.loc[months].sum(axis=1)).prod() * 0.999 / 1.001
    )
    assets.loc[first + 1, "I48"] = np.nan
    with pytest.raises(ValueError, match="held asset"):
        study.window(assets, factors, months)


def test_whole_attempt_writes_only_summary_and_refuses_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assets, factors = panel()
    monkeypatch.setattr(study, "BLOCKS", 1)
    for frame, name, attr, title in [
        (assets, cli.INDUSTRIES, "INDUSTRY_SHA256", "Average Value Weighted Returns -- Monthly"),
        (factors, cli.FACTORS, "FACTOR_SHA256", "notes"),
    ]:
        data = frame * 100
        data.index = frame.index.strftime("%Y%m")
        path = tmp_path / name
        with ZipFile(path, "w") as z:
            z.writestr(
                "test.csv", title + "\n" + data.to_csv() + "\nIgnore\n,other\n197501,invalid\n"
            )
        monkeypatch.setattr(cli, attr, hashlib.sha256(path.read_bytes()).hexdigest())
    receipt = tmp_path / "result.json"
    cli.once(tmp_path, receipt)
    result = json.loads(receipt.read_text())
    assert [result[k]["months"] for k in ("early", "late", "pooled")] == [300, 322, 622]
    assert "I48" not in receipt.read_text()
    assert "1975-01" not in receipt.read_text()
    assert not result["supported"]
    with pytest.raises(FileExistsError):
        cli.once(tmp_path, receipt)


def test_input_failure_consumes_attempt(tmp_path: Path) -> None:
    (tmp_path / cli.INDUSTRIES).write_bytes(b"wrong")
    receipt = tmp_path / "result.json"
    with pytest.raises(ValueError, match="digest"):
        cli.once(tmp_path, receipt)
    assert json.loads(receipt.read_text()) == {"status": "consumed"}
    with pytest.raises(FileExistsError):
        cli.once(tmp_path, receipt)


def test_bad_geometry_cannot_shrink_denominator() -> None:
    assets, factors = panel()
    with pytest.raises(ValueError, match="calendar"):
        study.evaluate(assets.iloc[1:], factors.iloc[1:])
    with pytest.raises(ValueError, match="49"):
        study.evaluate(assets.iloc[:, :-1], factors)
    factors.iloc[-1, 0] = np.nan
    with pytest.raises(ValueError, match="missing"):
        study.evaluate(assets, factors)


def test_tail_counts_equal_draws_and_requires_both_controls(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    paths = pd.DataFrame(
        {"rule": [0.01, 0.02, 0.03, 0.04], "equal": [0.04, 0.03, 0.02, 0.01], "market": [0.0] * 4}
    )
    paths["equal"] = paths["equal"] + 0.001
    monkeypatch.setattr(study, "BLOCKS", 1)
    monkeypatch.setattr(study, "hac_t_rows", lambda x, lag: np.zeros(len(x)))
    result = study.compare(paths, 0.01)
    assert result["comparisons"]["market"]["p"] == 1 / 2001
    assert result["comparisons"]["equal"]["p"] == 1
    assert not result["passed"]
    paths["equal"] = 0.0
    assert study.compare(paths, 0.01)["passed"]
    assert not study.compare(paths, 0.05 / 179)["passed"]


def test_monthly_skips_blank_lines_and_stops_at_next_section(tmp_path: Path) -> None:
    path = tmp_path / "test.zip"
    with ZipFile(path, "w") as z:
        z.writestr(
            "test.csv", "  ,Mkt-RF,SMB,HML,RF\n  \n197001,-99.99,0,0,0.1\n\nNext\n197002,broken"
        )
    raw = cli.monthly(path, hashlib.sha256(path.read_bytes()).hexdigest(), industries=False)
    assert raw.shape == (1, 2)
    assert np.isnan(raw.iloc[0, 0]) and raw.iloc[0, 1] == 0.001


def test_order_of_exact_ties_and_compound_veto(monkeypatch: pytest.MonkeyPatch) -> None:
    assets, factors = panel()
    picked, _ = study.weights(assets * 0, factors, pd.Period("1975-01", "M"))
    assert list(picked[picked > 0].index) == list(assets.columns[:10])
    paths = pd.DataFrame({"rule": [-0.8, 1.0] * 10, "market": 0.0, "equal": 0.0})
    monkeypatch.setattr(study, "BLOCKS", 1)
    monkeypatch.setattr(study, "hac_t_rows", lambda x, lag: np.zeros(len(x)))
    result = study.compare(paths, 0.01)
    assert result["comparisons"]["market"]["p"] < 0.01
    assert not result["passed"]
