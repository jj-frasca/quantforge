"""Owner-earnings margins by year, and how long a gap from the average lasts (ADR-496)."""

import json
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts import company_dossier, margin_persistence

from app.research.equity.margin_history import (
    five_year_average,
    halfway,
    owner_margins,
    persistence,
    without_later,
)

EQUITY = Path(__file__).resolve().parents[3] / "docs" / "equity"
REVENUE = "RevenueFromContractWithCustomerExcludingAssessedTax"
CASH = "NetCashProvidedByUsedInOperatingActivities"
CAPEX = "PaymentsToAcquirePropertyPlantAndEquipment"


def _facts(**tags: dict[int, float]) -> dict[str, Any]:
    def rows(values: dict[int, float]) -> list[dict[str, Any]]:
        return [
            {
                "start": f"{year}-01-01",
                "end": f"{year}-12-31",
                "val": value,
                "accn": "a",
                "filed": f"{year + 1}-02-01",
                "form": "10-K",
            }
            for year, value in values.items()
        ]

    return {
        "cik": 7,
        "facts": {"us-gaap": {t: {"units": {"USD": rows(v)}} for t, v in tags.items()}},
    }


def _steady(**extra: dict[int, float]) -> dict[str, Any]:
    years = range(2020, 2026)
    return _facts(
        **{
            REVENUE: dict.fromkeys(years, 100.0),
            CASH: dict.fromkeys(years, 20.0),
            CAPEX: dict.fromkeys(years, 5.0),
            "ShareBasedCompensation": dict.fromkeys(years, 0.0),
            **extra,
        }
    )


def _years(margins: list[float], first: int = 2020) -> dict[str, float]:
    return {f"{first + i}-12-31": m for i, m in enumerate(margins)}


def test_margin_is_cash_less_capital_spending_software_and_stock_pay() -> None:
    facts = _steady(
        ShareBasedCompensation={2024: 0.0, 2025: 2.0}, PaymentsToDevelopSoftware={2025: 1.0}
    )
    margins = owner_margins(facts)
    assert margins["2024-12-31"] == pytest.approx(0.15)
    assert margins["2025-12-31"] == pytest.approx(0.12)


def test_after_tax_interest_is_added_back_because_dossiers_subtract_debt() -> None:
    assert owner_margins(_steady(InterestPaidNet={2025: 10.0}))["2025-12-31"] == pytest.approx(
        0.15 + 0.075
    )


def test_a_year_without_cash_flow_or_capital_spending_is_left_out() -> None:
    facts = _steady()
    facts["facts"]["us-gaap"][CAPEX]["units"]["USD"].pop()
    assert "2025-12-31" not in owner_margins(facts)


def test_only_dollar_figures_are_used() -> None:
    facts = _steady(InterestPaid={2025: 10.0})
    paid = facts["facts"]["us-gaap"]["InterestPaid"]["units"]
    paid["CAD"] = [{**paid["USD"][0], "val": 99.0}]
    assert owner_margins(facts)["2025-12-31"] == pytest.approx(0.15 + 0.075)
    revenue = facts["facts"]["us-gaap"][REVENUE]["units"]
    revenue["EUR"] = revenue.pop("USD")
    assert owner_margins(facts) == {}


def test_other_common_tags_fill_a_missing_item_but_never_replace_one() -> None:
    facts = _steady(
        RestrictedStockExpense={2024: 9.0, 2025: 3.0},
        NetCashProvidedByUsedInOperatingActivitiesContinuingOperations={2024: 90.0, 2025: 30.0},
    )
    for tag in (CASH, "ShareBasedCompensation"):
        facts["facts"]["us-gaap"][tag]["units"]["USD"].pop()
    margins = owner_margins(facts)
    assert margins["2024-12-31"] == pytest.approx(0.15)
    assert margins["2025-12-31"] == pytest.approx((30 - 5 - 3) / 100)


def test_capital_spending_net_of_disposals_fills_a_missing_year() -> None:
    facts = _steady(PaymentsForProceedsFromProductiveAssets={2024: 9.0, 2025: 7.0})
    facts["facts"]["us-gaap"][CAPEX]["units"]["USD"].pop()
    margins = owner_margins(facts)
    assert margins["2024-12-31"] == pytest.approx(0.15)
    assert margins["2025-12-31"] == pytest.approx(0.13)


def test_an_old_history_is_not_passed_off_as_the_latest_five_years() -> None:
    with pytest.raises(ValueError, match="stops at 2024-12-31"):
        five_year_average(_years([0.1] * 5), "2025-12-31")


def test_average_uses_the_last_five_years() -> None:
    assert five_year_average(_years([0.9, 0.1, 0.2, 0.3, 0.4, 0.5]), "2025-12-31") == pytest.approx(
        0.3
    )


@pytest.mark.parametrize(
    "margins",
    [_years([0.1] * 4), {k: v for k, v in _years([0.1] * 6).items() if not k.startswith("2023")}],
)
def test_average_is_refused_without_five_years_in_a_row(margins: dict[str, float]) -> None:
    with pytest.raises(ValueError, match="five years in a row"):
        five_year_average(margins, max(margins))


@given(st.floats(-1, 1), st.floats(-1, 1))
def test_halfway_lies_between_the_two_margins(now: float, average: float) -> None:
    assert min(now, average) - 1e-12 <= halfway(now, average) <= max(now, average) + 1e-12


RISE = dict(zip(range(2015, 2023), [0.1, 0.1, 0.1, 0.1, 0.2, 0.9, 0.9, 0.16], strict=True))


def test_persistence_compares_the_latest_year_and_the_average_three_years_later() -> None:
    [row] = persistence({7: RISE})
    assert (row.cik, row.year) == (7, 2019)
    assert row.latest == pytest.approx(0.2)
    assert row.average == pytest.approx(0.12)
    assert row.later == pytest.approx(0.16)


def test_persistence_skips_a_gap_in_the_years_and_margins_outside_the_range() -> None:
    assert persistence({7: {y: m for y, m in RISE.items() if y != 2016}}) == []
    assert persistence({7: {**RISE, 2019: 0.01}}) == []


def test_command_saves_the_history_beside_the_dossier(tmp_path: Path) -> None:
    source = tmp_path / "companyfacts.json"
    source.write_text(json.dumps(_steady()))
    company_dossier.main(["margins", str(source), str(tmp_path)])
    saved = json.loads((tmp_path / "margins.json").read_text())
    assert saved["five_year_average"] == pytest.approx(0.15)
    assert list(saved["annual"]) == [f"{y}-12-31" for y in range(2020, 2026)]


def test_a_one_off_receipt_is_taken_out_and_recorded(tmp_path: Path) -> None:
    assert owner_margins(_steady(), {"2025-12-31": 10.0})["2025-12-31"] == pytest.approx(0.05)
    source = tmp_path / "companyfacts.json"
    source.write_text(json.dumps(_steady()))
    company_dossier.main(["margins", str(source), str(tmp_path), "2025-12-31=10"])
    saved = json.loads((tmp_path / "margins.json").read_text())
    assert saved["one_off_receipts"] == {"2025-12-31": 10.0}
    assert saved["five_year_average"] == pytest.approx(0.13)


def test_a_one_off_for_a_year_without_figures_is_refused() -> None:
    with pytest.raises(ValueError, match="2019-12-31"):
        owner_margins(_steady(), {"2019-12-31": 10.0})


def test_command_says_why_there_is_no_average(tmp_path: Path) -> None:
    source = tmp_path / "companyfacts.json"
    facts = _steady()
    for tag in facts["facts"]["us-gaap"].values():
        del tag["units"]["USD"][:3]
    source.write_text(json.dumps(facts))
    company_dossier.main(["margins", str(source), str(tmp_path)])
    saved = json.loads((tmp_path / "margins.json").read_text())
    assert saved["five_year_average"] is None
    assert "five years in a row" in saved["refused"]


def test_command_refuses_an_average_that_misses_the_latest_year(tmp_path: Path) -> None:
    source = tmp_path / "companyfacts.json"
    facts = _steady()
    facts["facts"]["us-gaap"][CAPEX]["units"]["USD"].pop()
    source.write_text(json.dumps(facts))
    company_dossier.main(["margins", str(source), str(tmp_path)])
    saved = json.loads((tmp_path / "margins.json").read_text())
    assert saved["five_year_average"] is None
    assert "stops at 2024-12-31" in saved["refused"]


def test_each_committed_history_belongs_to_its_dossier_and_has_the_right_average() -> None:
    folders = sorted(path.parent for path in EQUITY.glob("*/inputs.json"))
    assert folders
    for folder in folders:
        saved = json.loads((folder / "margins.json").read_text())
        facts = json.loads((folder / "facts.json").read_text())
        assert int(saved["cik"]) == int(facts["cik"]), folder.name
        if saved["five_year_average"] is None:
            assert saved["refused"], folder.name
        else:
            last = max(saved["annual"])
            average = five_year_average(saved["annual"], last)
            assert saved["five_year_average"] == pytest.approx(average), folder.name


def test_study_builds_from_saved_filings_and_reports_the_misses(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    for tag in margin_persistence.TAGS:
        for year in margin_persistence.YEARS:
            value = {REVENUE: 1e9, CASH: RISE.get(year, 0.0) * 1e9, CAPEX: 0.0}.get(tag)
            if tag == "ShareBasedCompensation":
                value = 0.0
            data = [{"cik": 7, "val": value}] if year in RISE and value is not None else []
            (tmp_path / f"{tag}_{year}.json").write_text(json.dumps({"data": data}))
    saved = tmp_path / "margins.json.gz"
    margin_persistence.main(["build", str(tmp_path), str(saved)])
    margin_persistence.main(["report", str(saved)])
    out = capsys.readouterr().out
    assert "1 cases; typical miss: latest year 4.0, average 4.0, halfway 0.0" in out
    assert "gap at the start 8.0, three years later 4.0" in out


def _save_frames(folder: Path, tags: tuple[str, ...], **values: dict[int, float]) -> None:
    for tag in tags:
        for year in margin_persistence.YEARS:
            data = [{"cik": 7, "val": values[tag][year]}] if year in values.get(tag, {}) else []
            (folder / f"{tag}_{year}.json").write_text(json.dumps({"data": data}))


def test_study_with_dossier_tags_takes_off_software_and_accepts_other_cash_tags(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    years = range(2015, 2024)
    _save_frames(
        tmp_path,
        (*margin_persistence.TAGS, *margin_persistence.DOSSIER_TAGS),
        **{
            REVENUE: dict.fromkeys(years, 1e9),
            f"{CASH}ContinuingOperations": dict.fromkeys(years, 0.2e9),
            CAPEX: dict.fromkeys(years, 0.05e9),
            "RestrictedStockExpense": dict.fromkeys(years, 0.01e9),
            "PaymentsForSoftware": dict.fromkeys(years, 0.04e9),
        },
    )
    assert margin_persistence.build(tmp_path) == {}
    margins = margin_persistence.build(tmp_path, dossier_tags=True)
    assert margins == {7: dict.fromkeys(years, pytest.approx(0.10))}
    saved = tmp_path / "out.json.gz"
    margin_persistence.main(["build-dossier-tags", str(tmp_path), str(saved)])
    margin_persistence.main(["report", str(saved)])
    out = capsys.readouterr().out
    assert "all: 2 cases" in out
    assert "2 more cases have no margin three years later" in out


def test_cases_without_a_later_margin_are_counted_only_if_they_would_have_qualified() -> None:
    steady = dict.fromkeys(range(2015, 2020), 0.10)
    assert without_later({1: steady}) == 1
    assert without_later({1: {**steady, 2022: 0.10}}) == 0
    assert without_later({1: {**steady, 2019: 0.01}}) == 0
    assert without_later({1: {**steady, 2024: 0.10}}, last=2021) == 0


def test_dossier_tags_are_fetched_into_a_folder_that_has_the_base_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked: list[tuple[str, int]] = []
    monkeypatch.setattr(
        margin_persistence, "fetch_frame", lambda _folder, tag, year: asked.append((tag, year))
    )
    margin_persistence.main(["fetch-dossier-tags", str(tmp_path)])
    wanted = {(t, y) for t in margin_persistence.DOSSIER_TAGS for y in margin_persistence.YEARS}
    assert set(asked) == wanted
    assert len(asked) == len(wanted)
