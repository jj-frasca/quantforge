"""ADR-480's inputs from membership, class links, SIC, ADR-479 steps and ADR-474 families."""

from datetime import date
from itertools import pairwise

import pandas as pd
import pytest

from app.data.total_returns import Step
from app.research.cross_sectional.adr454_calendar import SessionCalendar
from app.research.cross_sectional.adr480_assembly import build_adr480_inputs
from app.research.cross_sectional.adr480_runner import Adr480Inputs
from app.research.cross_sectional.fsds_filings import SicRecord
from app.research.cross_sectional.snapshot_members import SnapshotMembers

SESSIONS = pd.bdate_range("2011-06-01", "2013-07-31")
CALENDAR = SessionCalendar(sessions=SESSIONS, start=SESSIONS[0], end=SESSIONS[-1])
F2011, F2012 = pd.Timestamp("2011-06-30"), pd.Timestamp("2012-06-29")
MONTHS = [f"{y}-{m:02d}" for y in (2011, 2012, 2013) for m in range(1, 13)]
MONTHS = [m for m in MONTHS if "2011-06" <= m <= "2013-07"]
CIKS = [f"{i + 1:010d}" for i in range(100)]
KEYS = [f"{cik}:T{i:03d}" for i, cik in enumerate(CIKS)]


def _membership() -> dict[int, list[tuple[str, str | None]]]:
    rows: list[tuple[str, str | None]] = [(f"T{i:03d}", cik) for i, cik in enumerate(CIKS)]
    return {2011: rows, 2012: list(rows), 2013: list(rows)}


def _steps(key: str, months: list[str] = MONTHS) -> list[Step]:
    return [Step(key, a, b, 1, 0.01, 1.0, 0.0, 0.0, False, ()) for a, b in pairwise(months)]


def _families(keys: list[str] = KEYS, count: int = 3) -> dict[tuple[str, str], int]:
    return {(k, m): count for k in keys for m in ("2011-06", "2012-06", "2013-06")}


def _build(**overrides: object) -> tuple[Adr480Inputs, dict[pd.Timestamp, SnapshotMembers]]:
    args: dict[str, object] = {
        "calendar": CALENDAR,
        "membership": _membership(),
        "class_links": [],
        "filings": [],
        "sic_records": [SicRecord(f"{c}-a", c, date(2011, 3, 1), 2834) for c in CIKS],
        "steps": {k: _steps(k) for k in KEYS},
        "june_families": _families(),
    }
    args.update(overrides)
    return build_adr480_inputs(**args)  # type: ignore[arg-type]


def test_build_adr480_inputs_ranks_classes_by_june_families() -> None:
    families = _families()
    families[(KEYS[0], "2012-06")] = 5
    inputs, audit = _build(june_families=families)
    assert set(inputs.members_by_formation) == {F2011, F2012, pd.Timestamp("2013-06-28")}
    first = inputs.members_by_formation[F2012][0]
    assert (first.symbol, first.dollar_volume) == (KEYS[0], 5.0)
    assert inputs.members_by_formation[F2011][0].dollar_volume == 3.0
    assert audit[F2011].n_rows == 100
    assert F2012 in inputs.panel.prices.index
    assert inputs.panel.prices.loc[F2012, KEYS[0]] == pytest.approx(1.01**12)


def test_build_adr480_inputs_given_no_admitted_june_mark_counts_the_member_unpriced() -> None:
    families = _families()
    del families[(KEYS[7], "2012-06")]
    inputs, audit = _build(june_families=families)
    assert audit[F2012].unpriced == [KEYS[7]]
    assert KEYS[7] not in {m.symbol for m in inputs.members_by_formation[F2012]}


def test_build_adr480_inputs_given_a_marked_sibling_does_not_count_the_other_unpriced() -> None:
    membership = _membership()
    membership[2012] = [*membership[2012], ("T000B", CIKS[0])]
    sibling = f"{CIKS[0]}:T000B"
    inputs, audit = _build(membership=membership)
    assert audit[F2012].n_rows == 101
    assert audit[F2012].unpriced == []
    assert sibling not in {m.symbol for m in inputs.members_by_formation[F2012]}


def test_build_adr480_inputs_given_three_percent_unpriced_refuses() -> None:
    families = _families()
    for key in KEYS[:3]:
        del families[(key, "2012-06")]
    with pytest.raises(ValueError, match="ADR-455 input limit"):
        _build(june_families=families)


def test_build_adr480_inputs_given_steps_for_an_unknown_class_raises() -> None:
    steps = {k: _steps(k) for k in KEYS}
    steps["0000999999:ZZZ"] = _steps("0000999999:ZZZ")
    with pytest.raises(ValueError, match="no known class"):
        _build(steps=steps)


def test_build_adr480_inputs_passes_pending_acquisitions_to_the_panel() -> None:
    steps = {k: _steps(k) for k in KEYS}
    steps[KEYS[4]] = _steps(KEYS[4], [m for m in MONTHS if m <= "2012-03"])
    inputs, _ = _build(steps=steps, pending_acquisitions=frozenset({KEYS[4]}))
    assert inputs.panel.fallbacks == [KEYS[4]]
    assert KEYS[4] in inputs.panel.events


def test_build_adr480_inputs_feeds_evaluate_adr480_end_to_end(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from app.research.cross_sectional import adr480_runner as runner
    from app.research.cross_sectional.adr480_runner import decide_size, evaluate_adr480
    from app.research.cross_sectional.preregistered_formation import AnnualFiling

    monkeypatch.setattr(runner, "fixed_b_size_calibration", lambda *_, **__: {(0.0, "t5"): 0.05})
    sessions = pd.bdate_range("2011-06-01", "2021-07-15")
    calendar = SessionCalendar(sessions=sessions, start=sessions[0], end=sessions[-1])
    months = list(pd.period_range("2011-06", "2021-06", freq="M").strftime("%Y-%m"))
    years = range(2011, 2022)
    membership: dict[int, list[tuple[str, str | None]]] = {
        y: [(f"T{i:03d}", cik) for i, cik in enumerate(CIKS)] for y in years
    }
    steps = {k: _steps(k, months) for k in KEYS}
    # KEYS[99] is acquired after its 2015-06 mark with no value: formed in 2015, sold in July.
    steps[KEYS[99]] = [*_steps(KEYS[99], [m for m in months if m <= "2015-06"])]
    families = {(k, f"{y}-06"): 3 for k in KEYS for y in years}
    for y in range(2016, 2022):
        del families[(KEYS[99], f"{y}-06")]
    membership_after = [row for row in membership[2016] if row[1] != CIKS[99]]
    for y in range(2016, 2022):
        membership[y] = membership_after
    filings = [
        AnnualFiling(
            cik=cik,
            form="10-K",
            filed=date(y, 2, 20),
            fiscal_year_end=date(y - 1, 12, 31),
            gross_profit=float(i),
            revenues=None,
            cost_of_revenue=None,
            total_assets=100.0,
        )
        for i, cik in enumerate(CIKS)
        for y in years
    ]
    inputs, _ = build_adr480_inputs(
        calendar=calendar,
        membership=membership,
        class_links=[],
        filings=filings,
        sic_records=[SicRecord(f"{c}-a", c, date(2011, 3, 1), 2834) for c in CIKS],
        steps=steps,
        june_families=families,
        pending_acquisitions=frozenset({KEYS[99]}),
    )
    result = evaluate_adr480(inputs, decide_size(calendar, reference_draws=5_000))
    assert result.n_months == 120
    assert result.verdict in {"NULL", "TEST_ONLY", "LEAD"}
    assert result.holdings_per_formation[4] == 20
    assert KEYS[99] in inputs.panel.fallbacks


def test_build_adr480_inputs_never_buys_at_a_carried_june_price() -> None:
    """Dot: a carried June is not an admitted mark (§2.4); the 2 % cap cannot override that."""
    steps = {k: _steps(k) for k in KEYS}
    months = [m for m in MONTHS if not ("2012-05" <= m <= "2012-07")]
    steps[KEYS[3]] = [
        Step(
            KEYS[3],
            a,
            b,
            (int(b[:4]) - int(a[:4])) * 12 + int(b[5:]) - int(a[5:]),
            0.01,
            1.0,
            0.0,
            0.0,
            False,
            (),
        )
        for a, b in pairwise(months)
    ]
    families = _families()
    del families[(KEYS[3], "2012-06")]
    inputs, audit = _build(steps=steps, june_families=families)
    assert inputs.panel.prices.loc[F2012, KEYS[3]] > 0
    assert KEYS[3] in audit[F2012].unpriced
    assert KEYS[3] not in {m.symbol for m in inputs.members_by_formation[F2012]}
