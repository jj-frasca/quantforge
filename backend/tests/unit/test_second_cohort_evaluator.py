"""ADR-444: offline conformance of the ADR-442 single final-window evaluator."""

import importlib
import json
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.data.models import PriceBar
from app.research.cross_sectional import prospective_portfolio as pp
from app.research.cross_sectional import second_cohort_evaluator as ev
from app.research.cross_sectional.published_portfolio import funded_hold

REPO = Path(__file__).resolve().parents[3]
OPEN = datetime(2027, 3, 18, 1, tzinfo=UTC)
Bars = list[PriceBar]


def _provider(
    plan: ev.PreparedStudy,
    *,
    rising: bool = False,
    fail: str | None = None,
    mutation: Callable[[Bars], None] | None = None,
) -> tuple[ev.Provider, list[str]]:
    cohort = plan.cohort
    selected = set(cohort["selection"]["selected"])
    calls: list[str] = []

    def provider(symbol: str, start: datetime, end: datetime) -> Bars:
        assert (start, end) == (ev.REQUEST_START, ev.REQUEST_END)
        calls.append(symbol)
        if symbol == fail:
            raise OSError("synthetic unavailable")
        bars = []
        for i, label in enumerate(cohort["geometry"]["labels"]):
            # 16:00 New York close: 21:00Z before the 2027-03-14 DST change, 20:00Z after.
            hour = 20 if label >= "2027-03-14" else 21
            price = Decimal(100 + i if rising and symbol in selected else 100)
            bars.append(
                PriceBar(
                    symbol=symbol,
                    timestamp_utc=datetime.fromisoformat(label).replace(hour=hour, tzinfo=UTC),
                    open=price,
                    high=price,
                    low=price,
                    close=price,
                    volume=100,
                    adj_factor=Decimal(1),
                    source="yfinance",
                )
            )
        if mutation:
            mutation(bars)
        return bars

    return provider, calls


def _run(
    tmp_path: Path, clock: Callable[[], datetime] = lambda: OPEN, **kwargs: Any
) -> tuple[dict[str, Any], list[str]]:
    plan = ev.prepare(REPO)
    provider, calls = _provider(plan, **kwargs)
    result = ev.evaluate_synthetic(
        plan, tmp_path / "attempt", provider_factory=lambda: provider, clock=clock
    )
    return result, calls


@pytest.fixture(scope="module")
def plan() -> ev.PreparedStudy:
    return ev.prepare(REPO)


def test_prepare_binds_sealed_cohort_protocol_and_policy_manifest(plan: ev.PreparedStudy) -> None:
    cohort = plan.cohort
    assert cohort["cohort_id"] == "ADR-442"
    assert cohort["counts"] == {"eligible": 468, "selected": 94}
    assert len(cohort["geometry"]["labels"]) == 64
    identity = plan.identity
    assert identity["cohort_gzip_sha256"] == ev.COHORT_GZIP_SHA
    assert identity["policy_manifest_sha256"] == ev.POLICY_MANIFEST_SHA
    assert len(identity["policy_sha256"]) == 24


def test_prepared_study_refuses_tampered_cohort_bytes(plan: ev.PreparedStudy) -> None:
    tampered = ev.PreparedStudy(plan.cohort_json + b" ", plan.identity)
    with pytest.raises(ValueError, match="cohort hash"):
        _ = tampered.cohort


def test_prepare_refuses_a_changed_policy_file(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = ev.read_bytes

    def read(path: Path) -> bytes:
        raw = original(path)
        return raw + b"#" if path.name == "ohlcv.py" else raw

    monkeypatch.setattr(ev, "read_bytes", read)
    with pytest.raises(ValueError, match="source policy"):
        ev.prepare(REPO)


@pytest.mark.parametrize(
    "now",
    [
        datetime(2027, 3, 17, 23, 59, tzinfo=UTC),
        datetime(2027, 3, 19, tzinfo=UTC),
        datetime(2027, 3, 18, 1),
    ],
)
def test_window_refuses_outside_or_naive_before_root(
    tmp_path: Path, plan: ev.PreparedStudy, now: datetime
) -> None:
    provider, calls = _provider(plan)
    with pytest.raises(ValueError):
        ev.evaluate_synthetic(
            plan, tmp_path / "attempt", provider_factory=lambda: provider, clock=lambda: now
        )
    assert not (tmp_path / "attempt").exists()
    assert calls == []


def test_synthetic_api_refuses_registered_root(plan: ev.PreparedStudy) -> None:
    with pytest.raises(ValueError, match="registered root"):
        ev.evaluate_synthetic(
            plan, ev.ROOT / "child", provider_factory=lambda: _provider(plan)[0], clock=lambda: OPEN
        )


def test_occupied_root_refuses_before_provider(tmp_path: Path, plan: ev.PreparedStudy) -> None:
    (tmp_path / "attempt").mkdir()

    def never() -> ev.Provider:
        raise AssertionError("provider constructed")

    with pytest.raises(FileExistsError):
        ev.evaluate_synthetic(
            plan, tmp_path / "attempt", provider_factory=never, clock=lambda: OPEN
        )


def test_complete_flat_sources_fail_the_screen_after_costs(tmp_path: Path) -> None:
    result, calls = _run(tmp_path)
    assert result["status"] == "COMPLETE"
    assert calls[-1] == "SPY" and len(calls) == 469
    candidate = ev.completed_candidate(tmp_path / "attempt")
    assert candidate["sessions"] == 64
    assert candidate["screen_passed"] is False  # flat prices tie EW/SPY exactly, cash beats costs
    assert "accounts" not in result and "screen_passed" not in result
    start = json.loads((tmp_path / "attempt" / "START.json").read_text())
    assert start["protocol"] == "ADR-442/444"


def test_complete_rising_selection_passes_the_three_control_screen(tmp_path: Path) -> None:
    result, _ = _run(tmp_path, rising=True)
    assert result["status"] == "COMPLETE"
    candidate = ev.completed_candidate(tmp_path / "attempt")
    assert candidate["screen_passed"] is True
    assert set(candidate["net_excess"]) == {"eligible_equalweight", "SPY", "cash"}


def test_source_failure_is_unevaluable_without_subset_economics(
    tmp_path: Path, plan: ev.PreparedStudy
) -> None:
    late = plan.cohort["selection"]["eligible"][-1]
    result, calls = _run(tmp_path, fail=late)
    assert result["status"] == "UNEVALUABLE"
    assert result["failed_symbol"] == late
    assert "net_excess" not in result and "accounts" not in result
    assert "SPY" not in calls


def test_missing_session_is_unevaluable(tmp_path: Path) -> None:
    result, _ = _run(tmp_path, mutation=lambda bars: bars.pop(30))
    assert result["status"] == "UNEVALUABLE"


def test_window_closing_mid_run_is_incomplete(tmp_path: Path) -> None:
    ticks = iter([OPEN, OPEN, OPEN])

    def clock() -> datetime:
        return next(ticks, ev.WINDOW_END + timedelta(seconds=1))

    result, _ = _run(tmp_path, clock=clock)
    assert result["status"] == "INCOMPLETE"
    assert "net_excess" not in result


def test_cli_refuses_before_window_without_preparing(monkeypatch: pytest.MonkeyPatch) -> None:
    cli = importlib.import_module("scripts.second_cohort_study")
    monkeypatch.setattr(cli, "utc_now", lambda: OPEN - timedelta(days=1))
    monkeypatch.setattr(cli, "prepare", lambda *a: pytest.fail("prepared"))
    with pytest.raises(ValueError, match="window"):
        cli.main()


def test_attempt_marker_is_durable_before_each_provider_call(tmp_path: Path) -> None:
    plan = ev.prepare(REPO)
    root = tmp_path / "attempt"
    inner, _ = _provider(plan)
    seen: list[bool] = []

    def provider(symbol: str, start: datetime, end: datetime) -> Bars:
        seen.append((root / f"attempt-{len(seen):04d}.json").exists())
        return inner(symbol, start, end)

    ev.evaluate_synthetic(plan, root, provider_factory=lambda: provider, clock=lambda: OPEN)
    assert seen and all(seen)


def test_window_closing_during_attempt_marker_never_requests(tmp_path: Path) -> None:
    # Clock reads: START check, post-START check, pre-request check, then post-marker check.
    ticks = iter([OPEN, OPEN, OPEN])
    result, calls = _run(tmp_path, clock=lambda: next(ticks, ev.WINDOW_END))
    assert result["status"] == "INCOMPLETE"
    assert "attempt marker" in result["reason"]
    assert calls == []


def test_provider_failure_after_expiry_is_incomplete(tmp_path: Path) -> None:
    plan = ev.prepare(REPO)
    first = plan.cohort["selection"]["eligible"][0]
    ticks = iter([OPEN, OPEN, OPEN, OPEN])
    result, _ = _run(tmp_path, clock=lambda: next(ticks, ev.WINDOW_END), fail=first)
    assert result["status"] == "INCOMPLETE"
    assert result["failed_symbol"] == first


def test_quality_failure_keeps_source_and_report(tmp_path: Path) -> None:
    def corrupt(bars: Bars) -> None:
        bars[5] = bars[5].model_copy(update={"source": "polygon"})

    result, _ = _run(tmp_path, mutation=corrupt)
    assert result["status"] == "UNEVALUABLE"
    assert (tmp_path / "attempt" / "source-0000.json").exists()
    assert (tmp_path / "attempt" / "quality-0000.json").exists()


def test_bar_on_the_window_date_is_unevaluable(tmp_path: Path) -> None:
    def extra(bars: Bars) -> None:
        bars.append(
            bars[-1].model_copy(update={"timestamp_utc": datetime(2027, 3, 18, tzinfo=UTC)})
        )

    assert _run(tmp_path, mutation=extra)[0]["status"] == "UNEVALUABLE"


def test_new_york_midnight_stamps_and_early_close_still_complete(tmp_path: Path) -> None:
    def ny_midnight(bars: Bars) -> None:
        for i, bar in enumerate(bars):
            day = bar.timestamp_utc.date()
            hour = 4 if day.isoformat() >= "2027-03-14" else 5
            stamp = datetime(day.year, day.month, day.day, hour, tzinfo=UTC)
            if day.isoformat() == "2026-12-24":
                stamp = stamp.replace(hour=18)
            bars[i] = bar.model_copy(update={"timestamp_utc": stamp})

    assert _run(tmp_path, mutation=ny_midnight)[0]["status"] == "COMPLETE"


def test_storage_errors_propagate(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    original = pp.write_json

    def failing(path: Path, value: object) -> str:
        if path.name.startswith("source-"):
            raise OSError("disk full")
        return original(path, value)

    monkeypatch.setattr(ev, "write_json", failing)
    with pytest.raises(OSError, match="disk full"):
        _run(tmp_path)


def test_cost_breakdown_reconciles_with_turnover(tmp_path: Path) -> None:
    status, _ = _run(tmp_path)
    assert status["status"] == "COMPLETE"
    result = ev.completed_candidate(tmp_path / "attempt")
    for name, costs in result["cost_breakdown"].items():
        turnover = result["accounts"][name]["turnover"]
        assert costs["entry_fee"] + costs["exit_fee"] == pytest.approx(ev.COST_RATE * turnover)
    flat = result["accounts"]["SPY"]
    assert flat["net_return"] == pytest.approx((1 - ev.COST_RATE) / (1 + ev.COST_RATE) - 1)


def test_synthetic_api_refuses_symlink_alias_of_root(
    tmp_path: Path, plan: ev.PreparedStudy, monkeypatch: pytest.MonkeyPatch
) -> None:
    registered = tmp_path / "registered"
    registered.mkdir()
    alias = tmp_path / "alias"
    alias.symlink_to(registered)
    monkeypatch.setattr(ev, "ROOT", registered)
    with pytest.raises(ValueError, match="registered root"):
        ev.evaluate_synthetic(
            plan, alias / "x", provider_factory=lambda: _provider(plan)[0], clock=lambda: OPEN
        )


def test_prepare_refuses_a_manifest_not_covering_policy_paths(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(ev, "POLICY_PATHS", (*pp.POLICY_PATHS, "app/extra.py"))
    with pytest.raises(ValueError, match="manifest"):
        ev.prepare(REPO)


@settings(max_examples=30, deadline=None)
@given(top=st.integers(80, 140), rest=st.integers(80, 140))
def test_exact_screen_sign_matches_native_accounts_away_from_ties(top: int, rest: int) -> None:
    import pandas as pd

    endpoints = {"A": (Decimal(100), Decimal(top)), "B": (Decimal(100), Decimal(rest))}
    endpoints["SPY"] = endpoints["B"]
    screen = pp.exact_funded_screen(endpoints, ["A"], ["A", "B"])
    native_a = funded_hold(pd.DataFrame({"A": [100.0, float(top)]}), cost_rate=ev.COST_RATE)
    native_ew = funded_hold(
        pd.DataFrame({"A": [100.0, float(top)], "B": [100.0, float(rest)]}), cost_rate=ev.COST_RATE
    )
    if top != rest:
        assert (screen["net_excess"]["eligible_equalweight"] > 0) == (
            native_a.net_return > native_ew.net_return
        )


def test_requests_are_paced_with_a_fixed_pause_before_the_expiry_check(tmp_path: Path) -> None:
    plan = ev.prepare(REPO)
    provider, calls = _provider(plan)
    pauses: list[float] = []
    result = ev.evaluate(
        plan,
        tmp_path / "attempt",
        provider_factory=lambda: provider,
        clock=lambda: OPEN,
        synthetic=True,
        sleep=pauses.append,
    )
    assert result["status"] == "COMPLETE"
    assert pauses == [ev.PACE_SECONDS] * (len(calls) - 1)
