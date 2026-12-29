"""The second list of company estimates is looked at once, after the first list is done (ADR-573)."""

import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scripts import forecast_record as first_script
from scripts import second_list as script

from app.research.equity import second_list as lab
from app.research.equity.forecast_record import FIRST_MONTH, LIMITS, Outcome, Verdict
from app.research.equity.shortlist import read_entries

NAMES = [f"C{n:02d}" for n in range(82)]


def _first(months: int, passed: bool) -> Outcome:
    result = Verdict(
        monthly_mean=0.05,
        together=0.2,
        p=LIMITS[months] if passed else 0.5,
        passed=passed,
        firm=False,
    )
    return Outcome(
        months=months,
        limit=LIMITS[months],
        companies_at_start=346,
        companies_ended=0,
        ranking=result,
        shortlist_vs_index=result,
        shortlist_yearly=0.1,
        index_yearly=0.1,
        all_companies_yearly=0.1,
        other_rankings={},
        below_bear=None,
        above_bull=None,
    )


def _all(*passed: int) -> dict[int, Outcome]:
    return {months: _first(months, months in passed) for months in LIMITS}


def _forecasts() -> pd.DataFrame:
    return pd.DataFrame({"base": np.linspace(-0.2, 0.2, 82)}, pd.Index(NAMES, name="symbol"))


def _returns(skill: float, months: int = lab.MONTHS) -> pd.DataFrame:
    noise = np.random.default_rng(4).normal(0.01, 0.05, (months, 82))
    index = pd.period_range(FIRST_MONTH, periods=months, freq="M")
    return pd.DataFrame(noise + skill * _forecasts()["base"].to_numpy(), index, NAMES)


@pytest.mark.parametrize("months", list(LIMITS))
def test_skill_is_repeated_after_a_pass_at_any_look(months: int) -> None:
    found = lab.repeat(_forecasts(), _returns(0.3), {}, _all(months))
    assert found.ranking.passed and found.first_list_passed
    assert (found.companies_at_start, found.companies_ended) == (82, 0)
    assert not lab.repeat(_forecasts(), _returns(0.0), {}, _all(months)).ranking.passed


def test_nothing_passes_when_the_first_list_never_did() -> None:
    found = lab.repeat(_forecasts(), _returns(0.3), {}, _all())
    assert found.ranking.p < lab.LIMIT and not found.ranking.passed


def test_a_company_that_ended_leaves_the_ranking_and_must_be_recorded() -> None:
    returns = _returns(0.3)
    returns.iloc[6:, 0] = np.nan
    found = lab.repeat(_forecasts(), returns, {"C00": returns.index[5]}, _all(12))
    assert found.companies_ended == 1
    parts = (returns.iloc[:6], returns.iloc[6:, 1:])
    by_hand = [p.corrwith(_forecasts()["base"], axis=1, method="spearman") for p in parts]
    assert found.ranking.monthly_mean == pytest.approx(pd.concat(by_hand).mean())
    with pytest.raises(ValueError, match="unrecorded"):
        lab.repeat(_forecasts(), returns, {}, _all(12))


def test_early_looks_and_other_companies_are_refused() -> None:
    returns = _returns(0.0)
    with pytest.raises(ValueError, match="three looks"):
        lab.repeat(_forecasts(), returns, {}, {12: _first(12, True)})
    for wrong in (_returns(0.0, 12), returns.shift(1, freq="M")):
        with pytest.raises(ValueError, match="consecutive"):
            lab.repeat(_forecasts(), wrong, {}, _all(12))
    with pytest.raises(ValueError, match="exactly the frozen"):
        lab.repeat(_forecasts(), returns.iloc[:, 1:], {}, _all(12))
    returns.iloc[3:, :50] = np.nan
    ended = dict.fromkeys(NAMES[:50], returns.index[2])
    with pytest.raises(ValueError, match="fewer than 40"):
        lab.repeat(_forecasts(), returns, ended, _all(12))


def test_the_two_lists_hold_every_page_of_their_day_once() -> None:
    second, first = script.forecasts(), first_script.forecasts()
    assert len(second) == 82 and not set(second.index) & set(first.index)
    pages = {entry.symbol: entry for entry in read_entries(script.DOCS / "equity")}
    assert set(second.index) <= set(pages)
    assert second["base"].notna().all() and second["base"].is_unique
    assert second["folder"].str[-10:].max() <= "2026-12-28"


def test_no_company_of_a_sealed_study_is_included() -> None:
    names = set(script.forecasts().index)
    for file in ("ADR-418/cohort.json.gz", "ADR-442/cohort.json.gz", "ADR-448/cohort-1.json.gz"):
        roster = json.loads(gzip.decompress((script.FIRST.parent / file).read_bytes()))
        rows = roster["full_roster"]
        assert rows
        assert not names & {row if isinstance(row, str) else row["symbol"] for row in rows}


def test_the_script_freezes_once_and_looks_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    with pytest.raises(SystemExit, match="frozen once"):
        script.main(["freeze"])
    monkeypatch.setattr(script, "FIRST", tmp_path)
    monkeypatch.setattr(script, "EVIDENCE", tmp_path)
    monkeypatch.setattr(script, "forecasts", _forecasts)
    for months, outcome in _all(24).items():
        (tmp_path / f"look-{months}.json").write_text(outcome.model_dump_json())
    returns, ended = tmp_path / "returns.csv", tmp_path / "ended.csv"
    _returns(0.3).to_csv(returns, index_label="month")
    ended.write_text("symbol,month\nC00,2027-12\nC00,2027-12\n")
    args = ["look", str(returns), str(ended)]
    with pytest.raises(SystemExit, match="listed twice"):
        script.main(args)
    ended.write_text("symbol,month\n")
    script.main(args)
    saved = json.loads((tmp_path / "look.json").read_text())
    assert saved["ranking"]["passed"] and set(saved["files"]) == {
        "forecasts.csv",
        "returns.csv",
        "ended.csv",
    }
    with pytest.raises(SystemExit, match="happens once"):
        script.main(args)


def test_changed_estimates_are_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    changed = tmp_path / "forecasts.csv"
    changed.write_text(script.FORECASTS.read_text() + "\n")
    monkeypatch.setattr(script, "FORECASTS", changed)
    with pytest.raises(SystemExit, match="have changed"):
        script.forecasts()


@pytest.mark.parametrize("fault", ["copy", "limit", "pass", "fail", "nan", "missing"])
def test_first_list_receipts_must_identify_the_registered_looks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fault: str
) -> None:
    first = _all(12)
    if fault == "copy":
        first = dict.fromkeys(LIMITS, first[12])
    elif fault == "limit":
        first[12] = first[12].model_copy(update={"limit": LIMITS[36]})
    elif fault == "pass":
        wrong = first[12].ranking.model_copy(update={"p": LIMITS[36]})
        first[12] = first[12].model_copy(update={"ranking": wrong})
    elif fault == "missing":
        del first[36]
    else:
        wrong = first[36].ranking.model_copy(update={"p": 0.001 if fault == "fail" else np.nan})
        first[36] = first[36].model_copy(update={"ranking": wrong})
    with pytest.raises(ValueError, match="first list"):
        lab.repeat(_forecasts(), _returns(0.3), {}, first)

    monkeypatch.setattr(script, "FIRST", tmp_path)
    monkeypatch.setattr(script, "EVIDENCE", tmp_path)
    for months, outcome in first.items():
        (tmp_path / f"look-{months}.json").write_text(json.dumps(outcome.model_dump()))
    # Neither source exists. The prerequisite must fail before either is opened.
    with pytest.raises(ValueError, match="first list"):
        script.main(["look", str(tmp_path / "returns.csv"), str(tmp_path / "ended.csv")])
    assert not (tmp_path / "look.json").exists()
