"""The forward test of company estimates keeps to its frozen list, its three looks and its limits."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import forecast_record as script

from app.research.equity import forecast_record as lab
from app.research.equity.shortlist import read_entries

NAMES = [f"C{n:03d}" for n in range(150)]


def _forecasts() -> pd.DataFrame:
    base = np.linspace(-0.2, 0.2, len(NAMES))
    return pd.DataFrame(
        {
            "bear": base - 0.1,
            "base": base,
            "bull": base + 0.1,
            "corrected": np.where(base > -0.1, base, np.nan),
            "cheapness": base[::-1],
            "shortlisted": base >= 0.1,
        },
        index=pd.Index(NAMES, name="symbol"),
    )


def _returns(months: int, skill: float) -> tuple[pd.DataFrame, pd.Series]:
    """Companies earn 1 % a month plus `skill` times their frozen estimate, with noise."""
    index = pd.period_range(lab.FIRST_MONTH, periods=months, freq="M")
    noise = np.random.default_rng(3).normal(0.0, 0.05, (months, len(NAMES)))
    values = 0.01 + skill * _forecasts()["base"].to_numpy() + noise
    return pd.DataFrame(values, index, NAMES), pd.Series(0.01, index)


def test_skill_is_found_and_no_skill_is_not() -> None:
    real = lab.look(_forecasts(), *_returns(12, 0.3), {})
    assert real.ranking.passed and real.shortlist_vs_index.passed
    assert real.shortlist_yearly > real.all_companies_yearly
    assert real.other_rankings["cheapness"] < 0.0 < real.other_rankings["corrected"]
    assert real.below_bear is None
    nothing = lab.look(_forecasts(), *_returns(12, 0.0), {})
    assert not nothing.ranking.passed and not nothing.shortlist_vs_index.passed


def test_the_shortlist_counts_only_after_the_ranking_has_passed() -> None:
    returns, index = _returns(12, 0.0)
    returns.loc[:, _forecasts()["shortlisted"]] += 0.05
    returns.loc[:, _forecasts()["base"] < 0.0] += 0.05
    result = lab.look(_forecasts(), returns, index, {})
    assert not result.ranking.passed
    assert result.shortlist_vs_index.p <= result.limit and not result.shortlist_vs_index.passed


def test_the_looks_are_the_planned_ones_in_order() -> None:
    frame = _forecasts()
    first = lab.look(frame, *_returns(12, 0.3), {})
    second = lab.look(frame, *_returns(24, 0.3), {}, [first])
    last = lab.look(frame, *_returns(36, 0.3), {}, [first, second])
    assert [o.limit for o in (first, second, last)] == [0.0015, 0.0181, 0.0436]
    assert last.below_bear is not None and last.above_bull is not None
    for months, earlier in ((13, []), (24, []), (12, [first])):
        with pytest.raises(ValueError, match="planned looks"):
            lab.look(frame, *_returns(months, 0.3), {}, earlier)
    late, index = _returns(12, 0.3)
    late.index = late.index + 1
    with pytest.raises(ValueError, match="consecutive months"):
        lab.look(frame, late, index, {})


def test_an_ended_company_must_be_recorded_and_its_money_follows_the_index() -> None:
    returns, index = _returns(12, 0.0)
    returns.loc["2027-04":, "C149"] = np.nan
    with pytest.raises(ValueError, match="ended unrecorded"):
        lab.look(_forecasts(), returns, index, {})
    with pytest.raises(ValueError, match="ended unrecorded"):
        lab.look(_forecasts(), returns, index, {"C149": pd.Period("2027-05", "M")})
    result = lab.look(_forecasts(), returns, index, {"C149": pd.Period("2027-03", "M")})
    assert (result.companies_at_start, result.companies_ended) == (150, 1)
    one = lab.held(returns[["C149"]], index)
    assert one.iloc[5] == pytest.approx(0.01)
    assert one.iloc[0] == pytest.approx(0.999 * (1.0 + returns["C149"].iloc[0]) - 1.0)


def test_wrong_tables_are_refused() -> None:
    returns, index = _returns(12, 0.0)
    with pytest.raises(ValueError, match="exactly the frozen companies"):
        lab.look(_forecasts(), returns.drop(columns="C000"), index, {})
    with pytest.raises(ValueError, match="index must cover"):
        lab.look(_forecasts(), returns, index.iloc[1:], {})
    returns.iloc[2, 2] = -1.5
    with pytest.raises(ValueError, match="below -100"):
        lab.look(_forecasts(), returns, index, {})
    with pytest.raises(ValueError, match="only 99 companies"):
        lab.monthly_ranks(_forecasts()["base"].iloc[:99], _returns(12, 0.0)[0])


def test_the_frozen_file_matches_the_published_estimates() -> None:
    frozen = script.forecasts()
    entries = {entry.symbol: entry for entry in read_entries(script.DOCS / "equity")}
    assert len(frozen) == 347 and frozen["shortlisted"].sum() == 39
    for symbol, row in frozen.iterrows():
        entry = entries[str(symbol)]
        if entry.folder == row["folder"]:
            assert row["price"] == pytest.approx(entry.price, abs=1e-6)


def test_the_command_freezes_and_looks_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(SystemExit, match="frozen once"):
        script.main(["freeze"])
    monkeypatch.setattr(script, "EVIDENCE", tmp_path)
    monkeypatch.setattr(script, "FORECASTS", tmp_path / "forecasts.csv")
    script.main(["freeze"])
    with pytest.raises(SystemExit, match="have changed"):
        (tmp_path / "forecasts.csv").write_text("symbol\n")
        script.forecasts()
    monkeypatch.setattr(script, "forecasts", _forecasts)
    ended = tmp_path / "ended.csv"
    ended.write_text("symbol,month\nC149,2027-03\n")
    for months in (12, 24):
        returns, index = _returns(months, 0.3)
        returns.loc["2027-04":, "C149"] = np.nan
        table = tmp_path / "returns.csv"
        returns.assign(INDEX=index).to_csv(table, index_label="month")
        script.main(["look", str(table), str(ended)])
        assert f'"months": {months}' in (tmp_path / f"look-{months}.json").read_text()
        with pytest.raises(SystemExit, match="happens once"):
            script.main(["look", str(table), str(ended)])
