"""The forward test of company estimates keeps to its frozen list, its three looks and its limits."""

import json
from collections.abc import Sequence
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats
from scripts import forecast_record as script

from app.research.equity import forecast_record as lab
from app.research.equity.shortlist import read_entries, shortlisted

NAMES = [f"C{n:03d}" for n in range(149)] + ["CENT"]
OPENING = pd.Series(100.0, NAMES)


def _forecasts() -> pd.DataFrame:
    base = np.linspace(-0.2, 0.2, len(NAMES))
    return pd.DataFrame(
        {
            "price": 100.0,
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


def _look(
    returns: pd.DataFrame,
    index: pd.Series,
    ended: dict[str, pd.Period] | None = None,
    earlier: Sequence[lab.Outcome] = (),
    opening: pd.Series = OPENING,
) -> lab.Outcome:
    return lab.look(_forecasts(), returns, index, ended or {}, opening, earlier)


def test_skill_is_found_and_no_skill_is_not() -> None:
    real = _look(*_returns(12, 0.3))
    assert real.ranking.passed and real.shortlist_vs_index.passed
    assert real.shortlist_yearly > real.all_companies_yearly
    cheapness, corrected = (real.other_rankings[name] for name in ("cheapness", "corrected"))
    assert cheapness.average < 0.0 < corrected.average
    assert cheapness.companies == 149 and cheapness.estimate_average == real.ranking.monthly_mean
    assert corrected.companies < 120 and corrected.average == corrected.estimate_average
    assert real.below_bear is None
    nothing = _look(*_returns(12, 0.0))
    assert not nothing.ranking.passed and not nothing.shortlist_vs_index.passed


def test_the_shortlist_counts_only_after_the_ranking_has_passed() -> None:
    returns, index = _returns(12, 0.0)
    returns.loc[:, _forecasts()["shortlisted"]] += 0.05
    returns.loc[:, _forecasts()["base"] < 0.0] += 0.05
    result = _look(returns, index)
    assert not result.ranking.passed
    assert result.shortlist_vs_index.p <= result.limit and not result.shortlist_vs_index.passed


def test_the_looks_are_the_planned_ones_in_order() -> None:
    first = _look(*_returns(12, 0.3))
    second = _look(*_returns(24, 0.3), earlier=[first])
    last = _look(*_returns(36, 0.3), earlier=[first, second])
    assert [o.limit for o in (first, second, last)] == [0.0015, 0.0181, 0.0436]
    assert last.below_bear is not None and last.above_bull is not None
    for months, earlier in ((13, []), (24, []), (12, [first])):
        with pytest.raises(ValueError, match="planned looks"):
            _look(*_returns(months, 0.3), earlier=earlier)
    late, index = _returns(12, 0.3)
    late.index = late.index + 1
    with pytest.raises(ValueError, match="consecutive months"):
        _look(late, index)


def test_an_ended_company_must_be_recorded_and_its_money_follows_the_index() -> None:
    returns, index = _returns(12, 0.0)
    returns.loc["2027-04":, "C148"] = np.nan
    with pytest.raises(ValueError, match="ended unrecorded"):
        _look(returns, index)
    with pytest.raises(ValueError, match="ended unrecorded"):
        _look(returns, index, {"C148": pd.Period("2027-05", "M")})
    result = _look(returns, index, {"C148": pd.Period("2027-03", "M")})
    assert (result.companies_at_start, result.companies_ended) == (149, 1)
    one = lab.held(returns[["C148"]], index)
    assert one.iloc[5] == pytest.approx(0.01)
    assert one.iloc[0] == pytest.approx(0.999 * (1.0 + returns["C148"].iloc[0]) - 1.0)


def test_wrong_tables_are_refused() -> None:
    returns, index = _returns(12, 0.0)
    with pytest.raises(ValueError, match="exactly the frozen companies"):
        _look(returns.drop(columns="C000"), index)
    with pytest.raises(ValueError, match="index must cover"):
        _look(returns, index.iloc[1:])
    returns.iloc[2, 2] = -1.5
    with pytest.raises(ValueError, match="below -100"):
        _look(returns, index)
    with pytest.raises(ValueError, match="only 99 companies"):
        lab.monthly_ranks(_forecasts()["base"].iloc[:99], _returns(12, 0.0)[0])


def test_impossible_records_are_refused() -> None:
    returns, index = _returns(12, 0.0)
    march = pd.Period("2027-03", "M")
    with pytest.raises(ValueError, match="XXX is not a frozen company"):
        _look(returns, index, {"XXX": march})
    with pytest.raises(ValueError, match="outside the measured months"):
        _look(returns.assign(C148=np.nan), index, {"C148": pd.Period("2026-12", "M")})
    with pytest.raises(ValueError, match="outside the measured months"):
        _look(returns, index, {"C148": pd.Period("2028-01", "M")})
    with pytest.raises(ValueError, match="finite"):
        _look(returns.assign(C148=np.inf), index)
    for bad in (np.inf, -1.0):
        with pytest.raises(ValueError, match="index must cover"):
            _look(returns, index.where(index.index != march, bad))
    for opening in (OPENING.drop("C000"), OPENING * 0.0, OPENING * np.nan):
        with pytest.raises(ValueError, match="opening price"):
            _look(returns, index, opening=opening)


def _opening_table() -> pd.DataFrame:
    return pd.DataFrame({"symbol": NAMES, "date": "2026-12-31", "price": 100.0})


def test_only_the_real_opening_prices_are_recorded() -> None:
    table = _opening_table()
    assert (lab.opening_prices(table, _forecasts()) == 100.0).all()
    first = table["symbol"] == "C000"
    for wrong, message in (
        (table.rename(columns={"price": "close"}), "need the columns"),
        (table.iloc[1:], "each frozen company once"),
        (pd.concat([table, table.iloc[:1]]), "each frozen company once"),
        (table.assign(date="2026-12-30"), "close of 2026-12-31"),
        (table.assign(price=table["price"].where(~first, 20.0)), "a mistake: C000"),
        (table.assign(price=table["price"].astype(object).where(~first, "")), "a mistake: C000"),
        (table.assign(price=table["price"].where(~first, np.inf)), "a mistake: C000"),
    ):
        with pytest.raises(ValueError, match=message):
            lab.opening_prices(wrong, _forecasts())


def test_a_firm_pass_also_holds_when_months_repeat_more() -> None:
    noise = np.random.default_rng(5).normal(0.0, 1.0, 36)
    noise -= noise.mean()
    strong, weak = (lab.verdict(pd.Series(m + noise), 0.05) for m in (1.0, 0.31))
    assert strong.passed and strong.firm
    assert weak.passed and not weak.firm


def test_each_company_is_counted_once() -> None:
    folders = script.forecasts().drop(index=list(lab.SECOND_SHARES))["folder"]
    numbers = [
        json.loads((script.DOCS / "equity" / folder / "facts.json").read_text())["cik"]
        for folder in folders
    ]
    assert len(set(numbers)) == len(numbers) == 346


def test_two_kinds_of_share_count_as_one_company() -> None:
    returns, index = _returns(12, 0.3)
    changed = returns.assign(CENT=-0.5)
    assert _look(returns, index) == _look(changed, index)


def test_months_that_move_together_make_a_pass_harder() -> None:
    noise = np.random.default_rng(5).normal(0.0, 1.0, 36)
    apart = lab.verdict(pd.Series(0.3 + noise), 0.05)
    assert apart.together == lab.LEAST_TOGETHER
    runs = pd.Series(0.3 + np.repeat(noise[:6], 6))
    slow = lab.verdict(runs, 0.05)
    assert slow.together > 0.5
    plain = float(stats.ttest_1samp(runs, 0.0, alternative="greater").pvalue)
    assert slow.p > plain


def test_false_passes_stay_near_five_percent() -> None:
    rng = np.random.default_rng(507)
    for together, most in ((0.0, 0.035), (0.2, 0.06), (0.3, 0.08)):
        shocks = rng.standard_normal((1500, 36))
        for month in range(1, 36):
            shocks[:, month] = (
                together * shocks[:, month - 1] + (1 - together**2) ** 0.5 * shocks[:, month]
            )
        passes = [
            any(lab.verdict(pd.Series(p[:m]), limit).passed for m, limit in lab.LIMITS.items())
            for p in shocks
        ]
        assert np.mean(passes) <= most


def test_a_shortlist_that_compounds_to_less_than_the_index_does_not_pass() -> None:
    returns, index = _returns(12, 0.3)
    result = _look(returns, index)
    assert result.shortlist_vs_index.passed
    monthly = pd.Series([0.6, -0.5] * 6, index.index)
    assert monthly.mean() > 0.0 > lab.yearly(monthly)
    assert not lab.beats(monthly, index * 0.0, 1.0, allowed=True).passed


def test_the_cases_are_measured_from_the_price_they_were_made_at() -> None:
    returns = _returns(36, 0.0)[0] * 0.0
    returns.iloc[:, 0] = np.linspace(-0.001, 0.001, 36)
    bear, bull = lab.outside_cases(_forecasts(), returns, OPENING, {})
    assert 0.0 < bear < 1.0 and 0.0 < bull < 1.0
    assert lab.outside_cases(_forecasts(), returns, OPENING * 0.01, {}) == (1.0, 0.0)
    ended = {name: pd.Period("2027-03", "M") for name in NAMES[1:]}
    assert lab.outside_cases(_forecasts(), returns, OPENING * 0.01, ended) == (1.0, 0.0)


def test_the_frozen_file_matches_the_published_estimates() -> None:
    frozen = script.forecasts()
    entries = {entry.symbol: entry for entry in read_entries(script.DOCS / "equity")}
    assert len(frozen) == 347 and frozen["shortlisted"].sum() == 39
    assert frozen.index.is_unique and not frozen.loc[list(lab.SECOND_SHARES), "shortlisted"].any()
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
    prices = tmp_path / "opening.csv"
    monkeypatch.setattr(script, "forecasts", _forecasts)
    prices.write_text("not an opening price dataset\n")
    with pytest.raises(ValueError, match="need the columns"):
        script.main(["opening", str(prices)])
    assert not (tmp_path / "opening.sha256").exists()
    _opening_table().to_csv(prices, index=False)
    with pytest.raises(SystemExit, match="record the opening prices"):
        script.main(["look", "x", "y", str(prices)])
    script.main(["opening", str(prices)])
    with pytest.raises(SystemExit, match="recorded once"):
        script.main(["opening", str(prices)])
    ended = tmp_path / "ended.csv"
    ended.write_text("symbol,month\nC148,2027-03\n")
    kept = pd.DataFrame()
    for months in (12, 24):
        returns, index = _returns(months, 0.3)
        returns.loc["2027-04":, "C148"] = np.nan
        table = tmp_path / "returns.csv"
        if months == 24:
            changed = returns.assign(INDEX=index, C000=0.02)
            changed.to_csv(table, index_label="month")
            with pytest.raises(SystemExit, match="first 12 months of returns have changed"):
                script.main(["look", str(table), str(ended), str(prices)])
            returns.iloc[:12] = kept
            returns.iloc[3, 5] += 1e-9
            returns.assign(INDEX=index).to_csv(table, index_label="month")
            with pytest.raises(SystemExit, match="first 12 months of returns have changed"):
                script.main(["look", str(table), str(ended), str(prices)])
            returns.iloc[:12] = kept
        kept = returns.iloc[:12].copy()
        returns.assign(INDEX=index).to_csv(table, index_label="month")
        script.main(["look", str(table), str(ended), str(prices)])
        saved = json.loads((tmp_path / f"look-{months}.json").read_text())
        assert saved["months"] == months
        assert saved["files"]["returns.csv"] == sha256(table.read_bytes()).hexdigest()
        with pytest.raises(SystemExit, match="happens once"):
            script.main(["look", str(table), str(ended), str(prices)])
    ended.write_text("symbol,month\nC148,2027-03\nC148,2027-04\n")
    returns.to_csv(table, index_label="month")
    (tmp_path / "look-24.json").rename(tmp_path / "kept.json")
    with pytest.raises(SystemExit, match="listed twice"):
        script.main(["look", str(table), str(ended), str(prices)])
    prices.write_text("symbol,price\n")
    with pytest.raises(SystemExit, match="opening prices have changed"):
        script.main(["look", str(table), str(ended), str(prices)])


@pytest.mark.parametrize(
    ("before", "after"),
    [("C148", ""), ("", "C148"), ("C148", "C147"), ("C148", "C148")],
)
def test_look_preserves_exits_at_the_previous_boundary(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, before: str, after: str
) -> None:
    monkeypatch.setattr(script, "EVIDENCE", tmp_path)
    monkeypatch.setattr(script, "forecasts", _forecasts)
    forecasts = tmp_path / "forecasts.csv"
    _forecasts().to_csv(forecasts)
    monkeypatch.setattr(script, "FORECASTS", forecasts)
    prices = tmp_path / "opening.csv"
    _opening_table().to_csv(prices, index=False)
    script.main(["opening", str(prices)])
    table = tmp_path / "returns.csv"
    ended = tmp_path / "ended.csv"
    args = ["look", str(table), str(ended), str(prices)]
    returns, index = _returns(36, 0.3)

    def write_inputs(months: int, exits: list[tuple[str, str]]) -> None:
        panel = returns.iloc[:months].copy()
        for symbol, month in exits:
            panel.loc[panel.index > pd.Period(month, "M"), symbol] = np.nan
        panel.assign(INDEX=index).to_csv(table, index_label="month")
        pd.DataFrame(exits, columns=["symbol", "month"]).to_csv(ended, index=False)

    original = [(before, "2027-12")] if before else []
    write_inputs(12, original)
    script.main(args)
    month = "2028-01" if before == after else "2027-12"
    write_inputs(24, [(after, month)] if after else [])
    with pytest.raises(SystemExit, match="first 12 months of exits have changed"):
        script.main(args)
    assert not (tmp_path / "look-24.json").exists()

    next_month = [("C143", "2028-01"), *original]
    extended = [("C145", "2028-12"), *next_month]
    write_inputs(24, extended)
    receipt = tmp_path / "look-12.json"
    saved = receipt.read_text()
    record = json.loads(saved)
    del record["exits"]
    receipt.write_text(json.dumps(record))
    with pytest.raises(SystemExit, match="unverified"):
        script.main(args)
    assert not (tmp_path / "look-24.json").exists()
    receipt.write_text(saved)
    script.main(args)
    write_inputs(36, next_month)
    with pytest.raises(SystemExit, match="first 24 months of exits have changed"):
        script.main(args)
    assert not (tmp_path / "look-36.json").exists()
    write_inputs(36, [*reversed(extended), ("C144", "2029-02")])
    script.main(args)
    assert (tmp_path / "look-36.json").exists()


def test_the_settings_are_the_ones_in_the_decision() -> None:
    assert lab.LIMITS == {12: 0.0015, 24: 0.0181, 36: 0.0436}
    assert (lab.TRADING_COST, lab.MIN_NAMES, lab.MOST_CHANGE) == (0.001, 100, 3.0)
    assert (lab.LEAST_TOGETHER, lab.FIRM_TOGETHER, lab.MOST_TOGETHER) == (0.2, 0.4, 0.9)


def test_a_yearly_return_compounds_the_months() -> None:
    assert lab.yearly(pd.Series([0.21] + [0.0] * 23)) == pytest.approx(0.1)
    assert lab.yearly(pd.Series([-0.5, 0.5] + [0.0] * 10)) == pytest.approx(-0.25)


def test_the_verdict_matches_a_worked_example() -> None:
    # Gaps from the mean of 1 are 2, 1, -1, -2: products add to 3, squares to 10.
    monthly = pd.Series([3.0, 2.0, 0.0, -1.0])

    def chance(repeat: float) -> float:
        error = (10 / 3 * (1 + repeat) / (1 - repeat) / 4) ** 0.5
        return float(stats.t.sf(1 / error, 3))

    found = lab.verdict(monthly, 1.0)
    assert (found.monthly_mean, found.together) == pytest.approx((1.0, 0.3))
    assert found.p == pytest.approx(chance(0.3))
    assert lab.verdict(monthly, found.p).passed
    assert not lab.verdict(monthly, found.p * 0.999).passed
    assert lab.verdict(monthly, chance(0.4) * 1.001).firm
    between = lab.verdict(monthly, chance(0.4) * 0.999)
    assert between.passed and not between.firm


def test_the_shortlist_is_judged_on_its_gap_to_the_index() -> None:
    index = pd.Series([0.01, 0.03] * 6)
    portfolio = index + pd.Series([0.02, 0.0, 0.01] * 4)
    assert lab.beats(portfolio, index, 1.0, allowed=True).monthly_mean == pytest.approx(0.01)


def test_a_total_loss_is_a_valid_last_return() -> None:
    returns = _returns(12, 0.0)[0]
    returns.loc["2027-03", "C000"] = -1.0
    returns.loc["2027-04":, "C000"] = np.nan
    lab.check_returns(returns, {"C000": pd.Period("2027-03", "M")})
    returns.loc["2027-03", "C000"] = -1.01
    with pytest.raises(ValueError, match="below -100 %"):
        lab.check_returns(returns, {"C000": pd.Period("2027-03", "M")})


def test_a_month_needs_a_hundred_companies() -> None:
    returns, estimate = _returns(12, 0.3)[0], _forecasts()["base"]
    assert len(lab.monthly_ranks(estimate[:100], returns)) == 12
    with pytest.raises(ValueError, match="only 99 companies"):
        lab.monthly_ranks(estimate[:99], returns)


def test_the_opening_price_may_move_by_a_factor_of_three() -> None:
    table = _opening_table()
    table["price"] = [300.0, 33.4] * 75
    assert lab.opening_prices(table, _forecasts())["C001"] == 33.4
    for wrong in (301.0, 33.2):
        table.loc[0, "price"] = wrong
        with pytest.raises(ValueError, match=r"split or a mistake: C000$"):
            lab.opening_prices(table, _forecasts())


def test_a_company_is_outside_its_cases_by_its_yearly_gain_from_the_first_price() -> None:
    # An opening price 10 % higher and then a gain of 21 % is 10 % a year over three years.
    names = ["inside", "below", "above", "ended"]
    forecasts = pd.DataFrame(
        {"price": 100.0, "bear": [0.09, 0.11, 0.0, 0.5], "bull": [0.11, 0.2, 0.09, 0.0]}, names
    )
    index = pd.period_range(lab.FIRST_MONTH, periods=36, freq="M")
    returns = pd.DataFrame(0.0, index, names)
    returns.iloc[5] = 0.21
    outside = lab.outside_cases(
        forecasts, returns, pd.Series(110.0, names), {"ended": pd.Period("2027-06", "M")}
    )
    assert outside == pytest.approx((1 / 3, 1 / 3))


def test_a_cheap_share_can_open_below_one_dollar() -> None:
    returns, index = _returns(12, 0.0)
    assert _look(returns, index, opening=OPENING * 0.005).months == 12


def test_cheapness_is_owner_earnings_over_the_price_of_the_whole_business() -> None:
    root = script.DOCS / "equity"
    table = lab.freeze(root)
    entries = read_entries(root)
    assert set(table.index[table["shortlisted"]]) == {e.symbol for e in shortlisted(entries)}
    for symbol, row in table.iterrows():
        page = json.loads((root / row["folder"] / "inputs.json").read_text())
        business = page["price"] * page["shares"] - (page["cash"] - page["debt"])
        if business <= 0.0:
            assert np.isnan(row["cheapness"]), symbol
        else:
            earned = page["current_margin"] * page["revenue"]
            assert row["cheapness"] * business == pytest.approx(earned), symbol


def test_the_second_look_needs_the_first(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(script, "EVIDENCE", tmp_path)
    monkeypatch.setattr(script, "forecasts", _forecasts)
    prices, table, ended = (tmp_path / name for name in ("opening.csv", "returns.csv", "ended.csv"))
    _opening_table().to_csv(prices, index=False)
    script.main(["opening", str(prices)])
    returns, index = _returns(24, 0.3)
    returns.assign(INDEX=index).to_csv(table, index_label="month")
    ended.write_text("symbol,month\n")
    with pytest.raises(ValueError, match="in order"):
        script.main(["look", str(table), str(ended), str(prices)])
    assert not (tmp_path / "look-24.json").exists()
