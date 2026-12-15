from datetime import date

import numpy as np
import pandas as pd
import pytest

from app.research.cross_sectional.adr454_calendar import SessionCalendar
from app.research.cross_sectional.adr454_classes import ClassLink
from app.research.cross_sectional.adr454_inputs import build_adr454_inputs
from app.research.cross_sectional.edgar_delisting import DelistingNotice, NoticeReview
from app.research.cross_sectional.fsds_filings import SicRecord
from app.research.cross_sectional.preregistered_account import annual_buy_and_hold_returns
from app.research.cross_sectional.preregistered_formation import AnnualFiling, form_gp_portfolio
from app.research.cross_sectional.preregistered_runner import Adr454Inputs, evaluate_adr454
from app.research.cross_sectional.snapshot_members import SnapshotMembers

SESSIONS = pd.bdate_range("2011-06-01", "2013-07-31")
CALENDAR = SessionCalendar(sessions=SESSIONS, start=SESSIONS[0], end=SESSIONS[-1])
F2011, F2012 = pd.Timestamp("2011-06-30"), pd.Timestamp("2012-06-29")


def security_id(cik: str, ticker: str) -> str:
    return f"{cik}:{ticker}"


def _frame(ids: list[str], value: float = 10.0) -> pd.DataFrame:
    return pd.DataFrame(value, index=SESSIONS, columns=ids)


def _membership(n: int = 100) -> dict[int, list[tuple[str, str | None]]]:
    rows: list[tuple[str, str | None]] = [(f"T{i:03d}", f"{i + 1:010d}") for i in range(n)]
    return {2011: rows, 2012: rows, 2013: rows}


def _ids(n: int = 100) -> list[str]:
    return [security_id(f"{i + 1:010d}", f"T{i:03d}") for i in range(n)]


def _sic(ciks: list[str], code: int = 2834, filed: date = date(2011, 3, 1)) -> list[SicRecord]:
    return [SicRecord(f"{cik}-{filed}", cik, filed, code) for cik in ciks]


ALL_CIKS = [f"{i + 1:010d}" for i in range(100)]


def _build(**overrides: object) -> tuple[Adr454Inputs, dict[pd.Timestamp, SnapshotMembers]]:
    args: dict[str, object] = {
        "calendar": CALENDAR,
        "membership": _membership(),
        "class_links": [],
        "filings": [],
        "sic_records": _sic(ALL_CIKS),
        "closes": _frame(_ids()),
        "raw_closes": _frame(_ids()),
        "volumes": _frame(_ids(), 1000.0),
        "notices": {},
        "notice_reviews": {},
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
        raw_closes=_frame(ids),
        volumes=_frame(ids, 1.0),
        sic_records=_sic([*ALL_CIKS, "0000009999"]),
    )
    assert inputs.members_by_formation[F2011][0].symbol == "0000000001:T000"
    assert inputs.members_by_formation[F2012][0].symbol == "0000009999:T000"


def _renamed(new_cik: str, new_ticker: str) -> dict[int, list[tuple[str, str | None]]]:
    membership = _membership()
    for year in (2012, 2013):
        membership[year] = [(new_ticker, new_cik), *membership[year][1:]]
    return membership


def test_a_renamed_class_is_held_without_a_trade() -> None:
    inputs, _ = _build(membership=_renamed("0000000001", "NEW"))
    held = {f: inputs.members_by_formation[f][0].symbol for f in (F2011, F2012)}
    assert held == {F2011: "0000000001:T000", F2012: "0000000001:T000"}
    returns = annual_buy_and_hold_returns(
        inputs.prices[[held[F2011]]], [(f, [s]) for f, s in held.items()], cost_rate=0.001
    )
    assert returns.loc[F2011] == pytest.approx(-0.001)
    assert (returns.loc[returns.index > F2011] == 0.0).all()


def test_a_successor_registrant_is_one_class_scored_under_its_own_cik() -> None:
    new = "0000009999"
    link = ClassLink(2012, ("0000000001", "T000"), (new, "T000"), "https://sec.gov/x")
    inputs, _ = _build(
        membership=_renamed(new, "T000"), class_links=[link], sic_records=_sic([*ALL_CIKS, new])
    )
    before, after = (inputs.members_by_formation[f][0] for f in (F2011, F2012))
    assert (before.symbol, after.symbol) == ("0000000001:T000", "0000000001:T000")
    assert (before.cik, after.cik) == ("0000000001", new)


def test_a_terminal_notice_filed_by_the_successor_ends_the_class() -> None:
    new, key, last = "0000009999", "0000000001:T000", pd.Timestamp("2013-03-15")
    closes = _frame(_ids())
    closes.loc[closes.index > last, key] = np.nan
    membership = _renamed(new, "T000")
    membership[2013] = _membership()[2013][1:]
    inputs, _ = _build(
        membership=membership,
        class_links=[ClassLink(2012, ("0000000001", "T000"), (new, "T000"), "https://sec.gov/x")],
        sic_records=_sic([*ALL_CIKS, new]),
        closes=closes,
        notices={new: [DelistingNotice(new, "25-NSE", date(2013, 3, 18), "z")]},
        notice_reviews={("z", key): NoticeReview("z", key, "terminal", last.date(), ("form25",))},
    )
    assert inputs.terminal_events[key].last_close == last


def test_a_price_column_for_no_known_class_refuses() -> None:
    ids = [*_ids(), "0000000001:NEW"]
    with pytest.raises(ValueError, match="no known class"):
        _build(closes=_frame(ids), raw_closes=_frame(ids), volumes=_frame(ids))


def test_series_ending_early_gets_terminal_event_only_with_a_notice() -> None:
    closes = _frame(_ids())
    last = pd.Timestamp("2012-03-15")
    closes.loc[closes.index > last, _ids()[:2]] = np.nan
    notices = {"0000000001": [DelistingNotice("0000000001", "25-NSE", date(2012, 3, 16), "a")]}
    review = NoticeReview("a", "0000000001:T000", "terminal", date(2012, 3, 15), ("form25",))
    inputs, _ = _build(
        closes=closes, notices=notices, notice_reviews={("a", "0000000001:T000"): review}
    )
    assert set(inputs.terminal_events) == {"0000000001:T000"}
    assert inputs.terminal_events["0000000001:T000"].last_close == last


def test_build_inputs_given_unreviewed_notice_for_truncated_series_raises() -> None:
    closes = _frame(_ids())
    closes.loc[closes.index > pd.Timestamp("2012-03-15"), _ids()[0]] = np.nan
    notices = {"0000000001": [DelistingNotice("0000000001", "25-NSE", date(2012, 3, 16), "a")]}
    with pytest.raises(ValueError, match="unreviewed"):
        _build(closes=closes, notices=notices)


def test_build_inputs_given_venue_transfer_with_truncated_series_is_not_run_input() -> None:
    closes = _frame(_ids())
    closes.loc[closes.index > pd.Timestamp("2012-03-15"), _ids()[0]] = np.nan
    notices = {"0000000001": [DelistingNotice("0000000001", "25", date(2012, 3, 5), "a")]}
    transfer = NoticeReview(
        "a", "0000000001:T000", "transfer", date(2012, 3, 16), ("form25",), successor="NASDAQ:T000"
    )
    inputs, _ = _build(
        closes=closes, notices=notices, notice_reviews={("a", "0000000001:T000"): transfer}
    )
    assert inputs.terminal_events == {}
    held = ["0000000001:T000", "0000000002:T001"]
    with pytest.raises(ValueError, match="unexplained missing close"):
        annual_buy_and_hold_returns(
            inputs.prices[held],
            [(F2011, held)],
            cost_rate=0.001,
            terminal_events=inputs.terminal_events,
        )


def test_build_inputs_given_venue_transfer_with_continuous_series_has_no_terminal() -> None:
    notices = {"0000000001": [DelistingNotice("0000000001", "25", date(2012, 3, 5), "a")]}
    inputs, _ = _build(notices=notices)
    assert inputs.terminal_events == {}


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


def test_sic_is_read_as_of_each_formation_with_the_five_session_lag() -> None:
    records = [*_sic(ALL_CIKS), *_sic(["0000000001"], 6022, date(2012, 3, 1))]
    _, audit = _build(sic_records=records)
    assert audit[F2011].members[0].sic == 2834
    assert audit[F2012].members[0].sic == 6022


def test_sic_filed_on_formation_day_is_not_admissible() -> None:
    # QF-ADR454-SIC-CUTOFF-01: a same-day change never decides the formation.
    records = [*_sic(ALL_CIKS), *_sic(["0000000001"], 6022, F2012.date())]
    _, audit = _build(sic_records=records)
    assert audit[F2012].members[0].sic == 2834


def test_unknown_sic_is_reported_by_reason() -> None:
    records = [
        *_sic(ALL_CIKS[2:]),
        *_sic(["0000000001"], 2834, date(2011, 6, 29)),
        SicRecord("c1", "0000000002", date(2011, 3, 1), 2834),
        SicRecord("c2", "0000000002", date(2011, 3, 1), 6022),
    ]
    _, audit = _build(sic_records=records)
    assert audit[F2011].unknown_sic_reasons == {
        "0000000001:T000": "lag_only",
        "0000000002:T001": "conflict",
    }


def test_unknown_sic_above_two_percent_refuses() -> None:
    with pytest.raises(ValueError, match="unknown SIC"):
        _build(sic_records=_sic(ALL_CIKS[3:]))


def _two_class_build(
    adjusted: tuple[float, float], raw: tuple[float, float], volume: tuple[float, float]
) -> tuple[Adr454Inputs, dict[pd.Timestamp, SnapshotMembers]]:
    membership = _membership()
    b_class = ("T000B", "0000000001")
    membership = {year: [*rows, b_class] for year, rows in membership.items()}
    a_id, b_id = _ids()[0], security_id("0000000001", "T000B")
    ids = [*_ids(), b_id]
    closes, raw_closes, volumes = _frame(ids), _frame(ids), _frame(ids, 1000.0)
    for frame, (a, b) in ((closes, adjusted), (raw_closes, raw), (volumes, volume)):
        frame.loc[F2011, a_id] = a
        frame.loc[F2011, b_id] = b
    return _build(membership=membership, closes=closes, raw_closes=raw_closes, volumes=volumes)


def _chosen_class(inputs: Adr454Inputs) -> str:
    filing = AnnualFiling(
        cik="0000000001",
        form="10-K",
        filed=date(2011, 2, 20),
        fiscal_year_end=date(2010, 12, 31),
        gross_profit=1.0,
        revenues=None,
        cost_of_revenue=None,
        total_assets=10.0,
    )
    formation = form_gp_portfolio(F2011, SESSIONS, inputs.members_by_formation[F2011], [filing])
    return formation.benchmark[0]


@pytest.mark.parametrize(
    ("label", "adjusted"),
    [("raw basis", (100.0, 70.0)), ("later split", (50.0, 70.0)), ("dividends", (60.0, 70.0))],
)
def test_build_inputs_given_adjusted_basis_ranks_classes_by_raw_turnover(
    label: str, adjusted: tuple[float, float]
) -> None:
    inputs, _ = _two_class_build(adjusted=adjusted, raw=(100.0, 70.0), volume=(100.0, 100.0))
    dollar = {m.symbol: m.dollar_volume for m in inputs.members_by_formation[F2011][:1]}
    assert dollar == {"0000000001:T000": pytest.approx(10_000.0)}, label
    assert _chosen_class(inputs) == "0000000001:T000", label


@pytest.mark.parametrize(
    ("raw", "volume", "adjusted"),
    [
        ((-100.0, 70.0), (-100.0, 100.0), (100.0, 70.0)),
        ((np.nan, 70.0), (100.0, 100.0), (100.0, 70.0)),
        ((0.0, 70.0), (100.0, 100.0), (100.0, 70.0)),
        ((100.0, 70.0), (np.inf, 100.0), (100.0, 70.0)),
        ((100.0, 70.0), (100.0, 100.0), (np.nan, 70.0)),
        ((100.0, 70.0), (100.0, 100.0), (-1.0, 70.0)),
    ],
)
def test_build_inputs_given_invalid_operand_marks_class_unpriced(
    raw: tuple[float, float], volume: tuple[float, float], adjusted: tuple[float, float]
) -> None:
    inputs, audit = _two_class_build(adjusted=adjusted, raw=raw, volume=volume)
    assert audit[F2011].unpriced == ["0000000001:T000"]
    assert audit[F2011].n_rows == 101
    assert _chosen_class(inputs) == "0000000001:T000B"


def test_build_inputs_given_misaligned_raw_closes_raises() -> None:
    with pytest.raises(ValueError, match="align"):
        _build(raw_closes=_frame(_ids()[:-1]))
    shifted = _frame(_ids())
    shifted.index = shifted.index + pd.Timedelta(days=1)
    with pytest.raises(ValueError, match="align"):
        _build(raw_closes=shifted)


def test_build_inputs_given_missing_raw_formation_row_marks_all_unpriced() -> None:
    raw = _frame(_ids())
    raw.loc[F2011] = np.nan
    with pytest.raises(ValueError, match=r"unpriced 100\.00%"):
        _build(raw_closes=raw)


def test_assembly_refuses_a_price_panel_missing_a_calendar_session() -> None:
    index = SESSIONS[pd.Timestamp("2012-04-30") != SESSIONS]
    frame = pd.DataFrame(10.0, index=index, columns=_ids())
    with pytest.raises(ValueError, match="2012-04-30"):
        _build(closes=frame, raw_closes=frame, volumes=frame * 100.0)


def test_assembly_refuses_a_malformed_calendar() -> None:
    bad = SessionCalendar(sessions=SESSIONS[::-1], start=SESSIONS[0], end=SESSIONS[-1])
    with pytest.raises(ValueError, match="strictly increasing"):
        _build(calendar=bad)
