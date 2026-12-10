from datetime import date

import numpy as np
import pandas as pd
import pytest

from app.research.cross_sectional.adr454_inputs import build_adr454_inputs, security_id
from app.research.cross_sectional.edgar_delisting import DelistingNotice
from app.research.cross_sectional.preregistered_formation import AnnualFiling
from app.research.cross_sectional.preregistered_runner import Adr454Inputs, evaluate_adr454
from app.research.cross_sectional.snapshot_members import SnapshotMembers

SESSIONS = pd.bdate_range("2011-06-01", "2013-07-31")
F2011, F2012 = pd.Timestamp("2011-06-30"), pd.Timestamp("2012-06-29")


def _frame(ids: list[str], value: float = 10.0) -> pd.DataFrame:
    return pd.DataFrame(value, index=SESSIONS, columns=ids)


def _membership(n: int = 100) -> dict[int, list[tuple[str, str | None]]]:
    rows: list[tuple[str, str | None]] = [(f"T{i:03d}", f"{i + 1:010d}") for i in range(n)]
    return {2011: rows, 2012: rows, 2013: rows}


def _ids(n: int = 100) -> list[str]:
    return [security_id(f"{i + 1:010d}", f"T{i:03d}") for i in range(n)]


def _build(**overrides: object) -> tuple[Adr454Inputs, dict[pd.Timestamp, SnapshotMembers]]:
    args: dict[str, object] = {
        "sessions": SESSIONS,
        "membership": _membership(),
        "filings": [],
        "sic_as_of": lambda _: {f"{i + 1:010d}": 2834 for i in range(100)},
        "closes": _frame(_ids()),
        "volumes": _frame(_ids(), 1000.0),
        "notices": {},
    }
    args.update(overrides)
    return build_adr454_inputs(**args)  # type: ignore[arg-type]


def test_members_are_keyed_by_cik_and_snapshot_ticker() -> None:
    inputs, audit = _build()
    members = inputs.members_by_formation[F2011]
    assert members[0].symbol == "0000000001:T000"
    assert members[0].dollar_volume == pytest.approx(10_000.0)
    assert audit[F2011].n_rows == 100
    assert set(inputs.members_by_formation) == {F2011, F2012, pd.Timestamp("2013-06-28")}


def test_reused_ticker_maps_to_two_securities() -> None:
    membership = _membership()
    membership[2012] = [("T000", "0000009999"), *membership[2012][1:]]
    ids = [*_ids(), security_id("0000009999", "T000")]
    inputs, _ = _build(
        membership=membership,
        closes=_frame(ids),
        volumes=_frame(ids, 1.0),
        sic_as_of=lambda _: {**{f"{i + 1:010d}": 2834 for i in range(100)}, "0000009999": 2834},
    )
    assert inputs.members_by_formation[F2011][0].symbol == "0000000001:T000"
    assert inputs.members_by_formation[F2012][0].symbol == "0000009999:T000"


def test_series_ending_early_gets_terminal_event_only_with_a_notice() -> None:
    closes = _frame(_ids())
    last = pd.Timestamp("2012-03-15")
    closes.loc[closes.index > last, _ids()[:2]] = np.nan
    notices = {"0000000001": [DelistingNotice("0000000001", "25-NSE", date(2012, 3, 16), "a")]}
    inputs, _ = _build(closes=closes, notices=notices)
    assert set(inputs.terminal_events) == {"0000000001:T000"}
    assert inputs.terminal_events["0000000001:T000"].last_close == last


def test_unpriced_at_formation_is_counted_not_held() -> None:
    closes = _frame(_ids())
    closes.loc[F2011, _ids()[0]] = np.nan
    inputs, audit = _build(closes=closes)
    assert audit[F2011].unpriced == ["0000000001:T000"]
    assert len(inputs.members_by_formation[F2011]) == 99


def test_unresolved_cik_row_is_counted() -> None:
    membership = _membership()
    membership[2011] = [("T000", None), *membership[2011][1:]]
    _, audit = _build(membership=membership)
    assert audit[F2011].unresolved_cik == ["T000"]


def test_breaching_an_input_limit_refuses() -> None:
    closes = _frame(_ids())
    closes.loc[F2011, _ids()[:3]] = np.nan
    with pytest.raises(ValueError, match="ADR-455 input limit"):
        _build(closes=closes)


def test_missing_membership_year_refuses() -> None:
    membership = _membership()
    del membership[2012]
    with pytest.raises(ValueError, match="no membership snapshot for 2012"):
        _build(membership=membership)


def test_closes_and_volumes_must_align() -> None:
    with pytest.raises(ValueError, match="align"):
        _build(volumes=_frame(_ids()[:-1], 1.0))


def test_assembled_inputs_flow_through_the_evaluator() -> None:
    filings = [
        AnnualFiling(
            cik=f"{i + 1:010d}",
            form="10-K",
            filed=date(y, 2, 20),
            fiscal_year_end=date(y - 1, 12, 31),
            gross_profit=float(i),
            revenues=None,
            cost_of_revenue=None,
            total_assets=100.0,
        )
        for i in range(100)
        for y in (2011, 2012, 2013)
    ]
    inputs, _ = _build(filings=filings)
    result = evaluate_adr454(inputs, calibration_reps=10, resamples=99)
    assert result.verdict == "NOT_RUN_SHORT"
    assert result.n_months is not None and result.n_months > 0


def test_sic_is_read_as_of_each_formation() -> None:
    def sic(formation: pd.Timestamp) -> dict[str, int]:
        code = 2834 if formation.year == 2011 else 6022
        return {f"{i + 1:010d}": (code if i == 0 else 2834) for i in range(100)}

    _, audit = _build(sic_as_of=sic)
    assert audit[F2011].members[0].sic == 2834
    assert audit[F2012].members[0].sic == 6022
