"""ADR-437: `_annual_facts` admits only annual-duration rows and the latest end in a filing."""

from typing import Any

from hypothesis import given
from hypothesis import strategies as st

from app.data.fundamentals import _annual_facts, parse_company_facts_history


def _row(
    fy: int,
    start: str | None,
    end: str,
    val: float,
    accn: str = "a2",
    filed: str = "2026-02-01",
    form: str = "10-K",
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "fy": fy,
        "fp": "FY",
        "form": form,
        "end": end,
        "val": val,
        "accn": accn,
        "filed": filed,
    }
    if start is not None:
        row["start"] = start
    return row


def _gaap(rows: list[dict[str, Any]], tag: str = "Revenues") -> dict[str, Any]:
    return {tag: {"units": {"USD": rows}}}


ANNUAL_25 = _row(2025, "2025-01-01", "2025-12-31", 100.0)
Q4_25 = _row(2025, "2025-10-01", "2025-12-31", 30.0)
COMP_24 = _row(2025, "2024-01-01", "2024-12-31", 90.0)


def test_fourth_quarter_row_after_the_annual_row_is_not_selected() -> None:
    (row,) = _annual_facts(_gaap([ANNUAL_25, Q4_25]), ("Revenues",))
    assert row["val"] == 100.0


def test_comparative_annual_row_last_in_input_is_not_selected() -> None:
    (row,) = _annual_facts(_gaap([ANNUAL_25, COMP_24]), ("Revenues",))
    assert row["end"] == "2025-12-31"


def test_fy_with_only_sub_annual_rows_is_dropped() -> None:
    rows = _annual_facts(
        _gaap([_row(2024, "2024-01-01", "2024-12-31", 90.0, accn="a1"), Q4_25]),
        ("Revenues",),
    )
    assert [r["fy"] for r in rows] == [2024]


def test_tag_with_only_sub_annual_rows_falls_through_to_the_next_tag() -> None:
    gaap = {
        **_gaap([Q4_25], "RevenueFromContractWithCustomerExcludingAssessedTax"),
        **_gaap([ANNUAL_25], "Revenues"),
    }
    (row,) = _annual_facts(
        gaap, ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues")
    )
    assert row["val"] == 100.0


def test_fifty_three_week_year_is_annual() -> None:
    row53 = _row(2025, "2024-12-29", "2026-01-03", 101.0)
    (row,) = _annual_facts(_gaap([row53, Q4_25]), ("Revenues",))
    assert row["val"] == 101.0


def test_later_filed_amendment_still_wins() -> None:
    amended = _row(2025, "2025-01-01", "2025-12-31", 105.0, accn="a3", filed="2026-05-01")
    (row,) = _annual_facts(_gaap([amended, ANNUAL_25, Q4_25]), ("Revenues",))
    assert row["val"] == 105.0


def test_instant_rows_without_start_keep_the_latest_end_in_a_filing() -> None:
    current = _row(2025, None, "2025-12-31", 5.0)
    prior = _row(2025, None, "2024-12-31", 4.0)
    (row,) = _annual_facts(_gaap([current, prior], "Assets"), ("Assets",))
    assert row["val"] == 5.0


def test_history_uses_annual_values_not_fourth_quarter() -> None:
    def tag(*rows: dict[str, Any], unit: str = "USD") -> dict[str, Any]:
        return {"units": {unit: list(rows)}}

    facts = {
        "cik": 1,
        "entityName": "Q4 Corp",
        "facts": {
            "us-gaap": {
                "Revenues": tag(ANNUAL_25, Q4_25),
                "NetIncomeLoss": tag(
                    _row(2025, "2025-01-01", "2025-12-31", 10.0),
                    _row(2025, "2025-10-01", "2025-12-31", 3.0),
                ),
                "EarningsPerShareDiluted": tag(
                    _row(2025, "2025-01-01", "2025-12-31", 2.0),
                    _row(2025, "2025-10-01", "2025-12-31", 0.6),
                    unit="USD/shares",
                ),
            }
        },
    }
    (year,) = parse_company_facts_history(facts, "Q4C").years
    assert (year.revenue, year.net_income, year.eps) == (100.0, 10.0, 2.0)


@given(
    st.lists(
        st.tuples(st.integers(0, 400), st.integers(0, 3), st.floats(1, 1e9)),
        min_size=1,
        max_size=8,
    )
)
def test_every_selected_duration_row_is_annual(spec: list[tuple[int, int, float]]) -> None:
    from datetime import date, timedelta

    end = date(2025, 12, 31)
    rows = [
        _row(
            2025,
            (end - timedelta(days=days)).isoformat(),
            (end - timedelta(days=365 * back)).isoformat(),
            val,
        )
        for days, back, val in spec
    ]
    for row in _annual_facts(_gaap(rows), ("Revenues",)):
        start, stop = date.fromisoformat(row["start"]), date.fromisoformat(row["end"])
        assert 350 <= (stop - start).days <= 380


def test_malformed_dates_reject_the_row_instead_of_raising() -> None:
    bad_text = _row(2025, "not-a-date", "2025-12-31", 1.0)
    bad_type = dict(_row(2025, "2025-01-01", "2025-12-31", 2.0), end=20251231)
    rows = _annual_facts(_gaap([ANNUAL_25, bad_text, bad_type]), ("Revenues",))
    assert [r["val"] for r in rows] == [100.0]


def test_comparative_is_not_promoted_when_the_filing_lacks_a_current_annual_row() -> None:
    rows = _annual_facts(
        _gaap([_row(2024, "2024-01-01", "2024-12-31", 90.0, accn="a1"), COMP_24, Q4_25]),
        ("Revenues",),
    )
    assert [(r["fy"], r["end"]) for r in rows] == [(2024, "2024-12-31")]


def test_ten_kt_transition_period_does_not_promote_its_comparative() -> None:
    transition = _row(2025, "2025-07-01", "2025-12-31", 50.0, form="10-KT")
    prior = _row(2025, "2024-07-01", "2025-06-30", 95.0, form="10-KT")
    assert _annual_facts(_gaap([prior, transition]), ("Revenues",)) == []


@given(
    st.lists(
        st.tuples(
            st.integers(0, 400) | st.none(),
            st.integers(0, 3),
            st.sampled_from(["2026-02-01", "2026-03-01"]),
            st.floats(1, 1e9),
        ),
        min_size=1,
        max_size=8,
    )
)
def test_selected_row_is_annual_or_instant_and_ends_last_in_its_filing(
    spec: list[tuple[int | None, int, str, float]],
) -> None:
    from datetime import date, timedelta

    end = date(2025, 12, 31)
    rows = [
        _row(
            2025,
            None if days is None else (end - timedelta(days=days)).isoformat(),
            (end - timedelta(days=365 * back)).isoformat(),
            val,
            accn=filed,
            filed=filed,
        )
        for days, back, filed, val in spec
    ]
    for row in _annual_facts(_gaap(rows), ("Revenues",)):
        if "start" in row:
            span = date.fromisoformat(row["end"]) - date.fromisoformat(row["start"])
            assert 350 <= span.days <= 380
        same = [r["end"] for r in rows if r["accn"] == row["accn"]]
        assert row["end"] == max(same)


def test_period_less_legacy_rows_are_still_admitted() -> None:
    legacy = {"fy": 2025, "fp": "FY", "form": "10-K", "val": 7.0, "accn": "x"}
    assert _annual_facts(_gaap([legacy]), ("Revenues",)) == [legacy]
