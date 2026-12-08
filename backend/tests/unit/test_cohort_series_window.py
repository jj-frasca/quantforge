"""ADR-450 §1, §3-§5: the per-cohort window run, source accounting and ADR-445 completion."""

import gzip
import hashlib
import json
import math
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from app.data.models import PriceBar
from app.research.cross_sectional import cohort_series_evaluator as ev
from app.research.cross_sectional.cohort_series_stats import net_value


def _labels(n: int = 16) -> list[str]:
    out: list[str] = []
    day = date(2026, 12, 14)
    while len(out) < n:
        if day.weekday() < 5:
            out.append(day.isoformat())
        day += timedelta(days=1)
    return out


LABELS = _labels()
EVAL_DAY = "2027-01-06"
IN_WINDOW = datetime(2027, 1, 6, 15, 0, tzinfo=UTC)


def _cohort(eligible: list[str], selected: list[str]) -> dict[str, Any]:
    return {
        "series_index": 1,
        "geometry": {
            "labels": LABELS,
            "evaluation_day_utc": EVAL_DAY,
            "deadline_utc": "2026-12-14T14:30:00Z",
        },
        "selection": {"eligible": eligible, "selected": selected},
    }


def _bars(symbol: str, prices: list[float | None], labels: list[str] = LABELS) -> list[PriceBar]:
    out = []
    for label, price in zip(labels, prices, strict=False):
        if price is None:
            continue
        p = Decimal(str(price))
        out.append(
            PriceBar(
                symbol=symbol,
                timestamp_utc=datetime.fromisoformat(label).replace(hour=5, tzinfo=UTC),
                open=p,
                high=p,
                low=p,
                close=p,
                volume=1000,
                adj_factor=Decimal("1"),
                source="yfinance",
            )
        )
    return out


def _path(start: float, step: float, n: int = len(LABELS)) -> list[float | None]:
    return [round(start + step * i, 4) for i in range(n)]


def _provider(table: dict[str, Any]) -> Callable[[str, datetime, datetime], list[PriceBar]]:
    def fetch(symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        assert start == datetime(2026, 12, 14, tzinfo=UTC)
        assert end == datetime(2027, 1, 6, tzinfo=UTC)
        value = table[symbol]
        if isinstance(value, Exception):
            raise value
        return (
            value
            if isinstance(value, list) and (not value or isinstance(value[0], PriceBar))
            else _bars(symbol, value)
        )

    return fetch


def _custody_file(
    tmp_path: Path, week: str, names: dict[str, list[float | None] | None]
) -> dict[str, Any]:
    payload = {
        "schema": "adr449-custody-v1",
        "week": week,
        "names": [
            {
                "symbol": s,
                "rows": None
                if prices is None
                else [
                    {"date": d, "close": p, "adj_close": p, "div": 0.0, "split": 0.0}
                    for d, p in zip(LABELS, prices, strict=False)
                    if p is not None
                ],
            }
            for s, prices in names.items()
        ],
    }
    data = gzip.compress(json.dumps(payload, sort_keys=True).encode(), mtime=0)
    path = tmp_path / f"{week}.json.gz"
    path.write_bytes(data)
    return {"week": week, "path": str(path), "sha256": hashlib.sha256(data).hexdigest()}


def _prepared(cohort: dict[str, Any], usable: list[dict[str, Any]] | None = None) -> ev.Prepared:
    inventory = ev.Inventory()
    inventory.usable = usable or []
    inventory.counts["usable"] = len(inventory.usable)
    return ev.Prepared(
        cohort=cohort,
        seal={"seal_commit": "abc"},
        inventory=inventory,
        identity={"git_revision": "x"},
    )


def _clock(*moments: datetime) -> Callable[[], datetime]:
    seq = list(moments)

    def now() -> datetime:
        return seq.pop(0) if len(seq) > 1 else seq[0]

    return now


def _run(tmp_path: Path, prepared: ev.Prepared, table: dict[str, Any], **kw: Any) -> dict[str, Any]:
    sleeps: list[float] = kw.pop("sleeps", [])
    tmp_path.mkdir(parents=True, exist_ok=True)
    return ev.evaluate_synthetic(
        prepared,
        tmp_path / "root",
        provider=_provider(table),
        clock=kw.pop("clock", lambda: IN_WINDOW),
        sleep=sleeps.append,
    )


def test_check_window_refuses_before_and_expires_after() -> None:
    cohort = _cohort(["AAA"], ["AAA"])
    with pytest.raises(ValueError, match="before"):
        ev.check_window(cohort, datetime(2027, 1, 5, 23, 59, tzinfo=UTC))
    with pytest.raises(ValueError, match="EXPIRED"):
        ev.check_window(cohort, datetime(2027, 1, 7, tzinfo=UTC))
    with pytest.raises(ValueError, match="aware"):
        ev.check_window(cohort, datetime(2027, 1, 6, 12))
    assert ev.check_window(cohort, IN_WINDOW) == IN_WINDOW


def test_bar_rows_use_new_york_date_and_adjusted_close_without_reapplying_factor() -> None:
    bar = _bars("AAA", [12.5])[0].model_copy(update={"adj_factor": Decimal("0.5")})
    late = bar.model_copy(update={"timestamp_utc": datetime(2026, 12, 15, 4, 0, tzinfo=UTC)})
    assert ev.bar_rows([bar, late]) == [
        {"date": "2026-12-14", "adj_close": 12.5},
        {"date": "2026-12-14", "adj_close": 12.5},
    ]


def test_rescaled_floor_matches_finding_370_geometry() -> None:
    floor = ev.rescaled_floor(77, 382)
    assert floor["factor"] == pytest.approx(1.104, abs=1e-3)
    assert floor["critical_excess"] == pytest.approx(0.0219, abs=1e-4)
    assert floor["mde"] == pytest.approx(0.0331, abs=1e-4)
    assert floor["critical_excess_recent"] == pytest.approx(0.0293, abs=1e-4)
    assert ev.rescaled_floor(94, 468)["factor"] == pytest.approx(1.0)


def test_evaluate_happy_path_completes_with_exact_accounts(tmp_path: Path) -> None:
    cohort = _cohort(["AAA", "BBB", "CCC"], ["AAA"])
    table = {
        "AAA": _path(10, 0.5),
        "BBB": _path(20, -0.2),
        "CCC": _path(30, 0.1),
        "SPY": _path(100, 1),
    }
    sleeps: list[float] = []
    result = _run(tmp_path, _prepared(cohort), table, sleeps=sleeps)
    assert result["status"] == "COMPLETE"
    assert sleeps == [ev.PACE_SECONDS] * 3
    candidate = ev.completed_candidate(tmp_path / "root", cohort)
    expected_cohort = net_value({"AAA": table["AAA"]}, 0.001)
    expected_ew = net_value({s: table[s] for s in ("AAA", "BBB", "CCC")}, 0.001)
    assert candidate["cohort_net"] == pytest.approx(expected_cohort)
    assert candidate["ew_net"] == pytest.approx(expected_ew)
    assert candidate["excess"] == pytest.approx(expected_cohort - expected_ew)
    assert candidate["log_excess"] == pytest.approx(math.log(expected_cohort / expected_ew))
    assert candidate["source_counts"]["eligible"]["window"] == 3
    assert candidate["names"]["AAA"]["source"] == "window"
    assert "indistinguishable" in candidate["reporting_rule"]


def test_evaluate_window_failure_without_custody_is_cash_from_entry(tmp_path: Path) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    table = {"AAA": _path(10, 0.5), "BBB": OSError("gone"), "SPY": _path(100, 1)}
    _run(tmp_path, _prepared(cohort), table)
    candidate = ev.completed_candidate(tmp_path / "root", cohort)
    assert candidate["names"]["BBB"] == {
        "source": "cash-from-entry",
        "last_label": None,
        "identity_spread": None,
        "failure": "OSError",
        "stale_gap": None,
    }
    assert candidate["failure_classes"] == {"OSError": 1}
    assert (tmp_path / "root" / "failure-0001.json").exists()


def test_evaluate_quality_failure_is_a_window_failure(tmp_path: Path) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    dup = _bars("BBB", _path(20, 0.1))
    table = {"AAA": _path(10, 0.5), "BBB": [*dup, dup[-1]], "SPY": _path(100, 1)}
    _run(tmp_path, _prepared(cohort), table)
    candidate = ev.completed_candidate(tmp_path / "root", cohort)
    assert candidate["names"]["BBB"]["failure"] == "quality"
    assert (tmp_path / "root" / "quality-0001.json").exists()


def test_evaluate_uses_custody_for_a_name_that_stopped_trading(tmp_path: Path) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    stopped = _path(20, 0.1)[:5] + [None] * 11
    usable = [_custody_file(tmp_path, "2027-W01", {"AAA": _path(10, 0.5)[:12], "BBB": stopped})]
    table = {"AAA": _path(10, 0.5), "BBB": [], "SPY": _path(100, 1)}
    _run(tmp_path, _prepared(cohort, usable), table)
    candidate = ev.completed_candidate(tmp_path / "root", cohort)
    assert candidate["names"]["BBB"]["source"] == "custody"
    assert candidate["names"]["BBB"]["last_label"] == 4
    assert candidate["custody_used"] == [{"week": "2027-W01", "sha256": usable[0]["sha256"]}]


def test_evaluate_stale_custody_for_a_live_name_records_gap(tmp_path: Path) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    usable = [
        _custody_file(
            tmp_path, "2027-W01", {"AAA": _path(10, 0.5)[:12], "BBB": _path(20, 0.1)[:12]}
        )
    ]
    table = {"AAA": _path(10, 0.5), "BBB": OSError("rate limited"), "SPY": _path(100, 1)}
    _run(tmp_path, _prepared(cohort, usable), table)
    candidate = ev.completed_candidate(tmp_path / "root", cohort)
    assert candidate["names"]["BBB"]["source"] == "stale-custody"
    assert candidate["names"]["BBB"]["stale_gap"] == 4
    assert candidate["source_counts"]["eligible"]["stale-custody"] == 1


def test_evaluate_stale_gap_beyond_ten_sessions_is_unevaluable(tmp_path: Path) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    usable = [
        _custody_file(tmp_path, "2026-W51", {"AAA": _path(10, 0.5)[:5], "BBB": _path(20, 0.1)[:5]})
    ]
    table = {"AAA": _path(10, 0.5), "BBB": OSError("x"), "SPY": _path(100, 1)}
    result = _run(tmp_path, _prepared(cohort, usable), table)
    assert result["status"] == "UNEVALUABLE"
    assert "stale" in result["reason"]


def test_evaluate_too_many_cash_or_stale_selected_names_is_unevaluable(tmp_path: Path) -> None:
    names = ["AAA", "BBB", "CCC", "DDD"]
    cohort = _cohort(names, names)
    table: dict[str, Any] = {s: OSError("x") for s in names[:3]}
    table.update({"DDD": _path(10, 0.1), "SPY": _path(100, 1)})
    result = _run(tmp_path, _prepared(cohort), table)
    assert result["status"] == "UNEVALUABLE"
    assert "cash" in result["reason"]


@pytest.mark.parametrize("spy", [OSError("x"), [*_path(100, 1)[:-1], None]])
def test_evaluate_spy_failure_or_missing_label_is_unevaluable(tmp_path: Path, spy: Any) -> None:
    cohort = _cohort(["AAA"], ["AAA"])
    result = _run(tmp_path, _prepared(cohort), {"AAA": _path(10, 0.5), "SPY": spy})
    assert result["status"] == "UNEVALUABLE"
    assert result["failed_symbol"] == "SPY"


def test_evaluate_tampered_custody_after_start_is_counted_and_unused(tmp_path: Path) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    usable = [
        _custody_file(tmp_path, "2027-W01", {"AAA": _path(10, 0.5)[:12], "BBB": _path(20, 0.1)[:5]})
    ]
    Path(usable[0]["path"]).write_bytes(b"tampered")
    table = {"AAA": _path(10, 0.5), "BBB": OSError("x"), "SPY": _path(100, 1)}
    _run(tmp_path, _prepared(cohort, usable), table)
    candidate = ev.completed_candidate(tmp_path / "root", cohort)
    assert candidate["custody_counts"]["corrupt_after_start"] == 1
    assert candidate["names"]["BBB"]["source"] == "cash-from-entry"


def test_evaluate_window_ending_mid_run_is_incomplete(tmp_path: Path) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    late = datetime(2027, 1, 7, 0, 0, 1, tzinfo=UTC)
    clock = _clock(IN_WINDOW, IN_WINDOW, IN_WINDOW, IN_WINDOW, late)
    table = {"AAA": _path(10, 0.5), "BBB": _path(20, 0.1), "SPY": _path(100, 1)}
    result = _run(tmp_path, _prepared(cohort), table, clock=clock)
    assert result["status"] == "INCOMPLETE"
    assert ev.read_result(tmp_path / "root", cohort)["status"] == "INCOMPLETE"
    with pytest.raises(ValueError, match="no committed"):
        ev.completed_candidate(tmp_path / "root", cohort)


def test_completed_candidate_given_tampered_candidate_raises(tmp_path: Path) -> None:
    cohort = _cohort(["AAA"], ["AAA"])
    _run(tmp_path, _prepared(cohort), {"AAA": _path(10, 0.5), "SPY": _path(100, 1)})
    path = tmp_path / "root" / "candidate.json"
    path.chmod(0o644)
    path.write_bytes(path.read_bytes().replace(b"COMPLETE", b"COMPLETF") + b" ")
    with pytest.raises(ValueError, match="hash"):
        ev.completed_candidate(tmp_path / "root", cohort)


def test_evaluate_synthetic_refuses_registered_root(tmp_path: Path) -> None:
    cohort = _cohort(["AAA"], ["AAA"])
    with pytest.raises(ValueError, match="registered root"):
        ev.evaluate_synthetic(
            _prepared(cohort),
            ev.root_for(1),
            provider=_provider({}),
            clock=lambda: IN_WINDOW,
            sleep=lambda s: None,
        )


def test_evaluate_before_window_creates_no_root(tmp_path: Path) -> None:
    cohort = _cohort(["AAA"], ["AAA"])
    with pytest.raises(ValueError, match="before"):
        _run(tmp_path, _prepared(cohort), {}, clock=lambda: datetime(2027, 1, 5, tzinfo=UTC))
    assert not (tmp_path / "root").exists()


def test_candidate_is_strict_json_without_nan(tmp_path: Path) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    _run(
        tmp_path,
        _prepared(cohort),
        {"AAA": _path(10, 0.5), "BBB": OSError("x"), "SPY": _path(100, 1)},
    )
    raw = (tmp_path / "root" / "candidate.json").read_text()
    json.loads(raw, parse_constant=lambda c: (_ for _ in ()).throw(ValueError(c)))


def _counting(late_from: int, naive_last: bool = False) -> tuple[Callable[[], datetime], list[int]]:
    calls = [0]

    def now() -> datetime:
        calls[0] += 1
        if calls[0] >= late_from:
            return datetime(2027, 1, 7, 0, 0, 1, tzinfo=None if naive_last else UTC)
        return IN_WINDOW

    return now, calls


@pytest.mark.parametrize("fail_bbb", [False, True])
def test_evaluate_window_ending_at_every_clock_sample_is_incomplete(
    tmp_path: Path, fail_bbb: bool
) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    table: dict[str, Any] = {
        "AAA": _path(10, 0.5),
        "BBB": OSError("x") if fail_bbb else _path(20, 0.1),
        "SPY": _path(100, 1),
    }
    counter, calls = _counting(10**6)
    _run(tmp_path / "count", _prepared(cohort), table, clock=counter)
    total = calls[0]
    for late_from in range(2, total + 1):
        clock, _ = _counting(late_from)
        result = _run(tmp_path / f"r{late_from}", _prepared(cohort), table, clock=clock)
        expected = "COMPLETE" if late_from == total else "INCOMPLETE"
        assert result["status"] == expected, late_from
        assert ev.read_result(tmp_path / f"r{late_from}" / "root", cohort)["status"] == expected


def test_evaluate_given_naive_metadata_clock_raises(tmp_path: Path) -> None:
    cohort = _cohort(["AAA"], ["AAA"])
    table = {"AAA": _path(10, 0.5), "SPY": _path(100, 1)}
    counter, calls = _counting(10**6)
    _run(tmp_path / "count", _prepared(cohort), table, clock=counter)
    calls_total = calls[0]

    def clock() -> datetime:
        clock.n += 1  # type: ignore[attr-defined]
        return IN_WINDOW if clock.n < calls_total else datetime(2027, 1, 6, 15)  # type: ignore[attr-defined]

    clock.n = 0  # type: ignore[attr-defined]
    with pytest.raises(ValueError, match="aware"):
        _run(tmp_path, _prepared(cohort), table, clock=clock)


def test_evaluate_production_root_is_fixed(tmp_path: Path) -> None:
    cohort = _cohort(["AAA"], ["AAA"])
    with pytest.raises(ValueError, match="production root"):
        ev.evaluate(
            _prepared(cohort), tmp_path / "x", provider=_provider({}), clock=lambda: IN_WINDOW
        )


def test_commit_receipt_given_write_failure_invalidates_and_reraises(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def broken(path: Path, value: object) -> str:
        path.write_bytes(b"partial")
        raise OSError("disk")

    monkeypatch.setattr(ev, "write_json", broken)
    with pytest.raises(OSError, match="disk"):
        ev._commit_receipt(tmp_path, {"status": "COMPLETE"})
    assert not (tmp_path / "result.json").exists()

    def no_cleanup(root: Path) -> None:
        raise OSError("sync")

    monkeypatch.setattr(ev, "sync_directory", no_cleanup)
    with pytest.raises(OSError) as info:
        ev._commit_receipt(tmp_path, {"status": "COMPLETE"})
    assert any("invalidation failed" in note for note in info.value.__notes__)


def _completed(tmp_path: Path) -> tuple[Path, dict[str, Any]]:
    cohort = _cohort(["AAA"], ["AAA"])
    _run(tmp_path, _prepared(cohort), {"AAA": _path(10, 0.5), "SPY": _path(100, 1)})
    return tmp_path / "root", cohort


def _rewrite(path: Path, update: dict[str, Any]) -> None:
    value = json.loads(path.read_bytes())
    value.update(update)
    path.write_text(json.dumps(value))


@pytest.mark.parametrize(
    ("target", "update", "match"),
    [
        ("result.json", {"extra": 1}, "metadata only"),
        ("result.json", {"cohort_index": 2}, "identity"),
        ("result.json", {"decision_at": "2027-01-08T00:00:00+00:00"}, "hash|decision"),
        ("START.json", {"synthetic": False}, "identity"),
    ],
)
def test_completion_readers_reject_inconsistent_evidence(
    tmp_path: Path, target: str, update: dict[str, Any], match: str
) -> None:
    root, cohort = _completed(tmp_path)
    _rewrite(root / target, update)
    with pytest.raises(ValueError, match=match):
        ev.completed_candidate(root, cohort)


def test_completion_readers_reject_bad_decision_time_and_candidate_identity(tmp_path: Path) -> None:
    root, cohort = _completed(tmp_path)
    _rewrite(root / "result.json", {"decision_at": "2027-01-08T00:00:00+00:00"})
    with pytest.raises(ValueError, match="decision"):
        ev.completed_candidate(root, cohort)
    root2, _ = _completed(tmp_path / "b")
    candidate = json.loads((root2 / "candidate.json").read_bytes())
    candidate["cohort_index"] = 9
    raw = json.dumps(candidate, indent=2).encode()
    (root2 / "candidate.json").write_bytes(raw)
    _rewrite(root2 / "result.json", {"candidate_sha256": hashlib.sha256(raw).hexdigest()})
    with pytest.raises(ValueError, match="candidate/receipt"):
        ev.completed_candidate(root2, cohort)


def test_completion_readers_reject_missing_or_non_object_evidence(tmp_path: Path) -> None:
    root, cohort = _completed(tmp_path)
    (root / "START.json").write_text("[1]")
    with pytest.raises(ValueError, match="object"):
        ev.read_result(root, cohort)
    (root / "START.json").unlink()
    with pytest.raises(ValueError, match="missing or corrupt"):
        ev.read_result(root, cohort)


def test_start_receipt_and_candidate_bind_the_cohort_digest_and_usable_custody(
    tmp_path: Path,
) -> None:
    cohort = _cohort(["AAA", "BBB"], ["AAA"])
    usable = [
        _custody_file(
            tmp_path, "2027-W01", {"AAA": _path(10, 0.5)[:12], "BBB": _path(20, 0.1)[:12]}
        )
    ]
    _run(
        tmp_path,
        _prepared(cohort, usable),
        {"AAA": _path(10, 0.5), "BBB": _path(20, 0.1), "SPY": _path(100, 1)},
    )
    root = tmp_path / "root"
    start = json.loads((root / "START.json").read_bytes())
    assert start["cohort_sha256"] == ev.cohort_digest(cohort)
    assert start["custody_usable"] == [{"week": "2027-W01", "sha256": usable[0]["sha256"]}]
    assert ev.read_result(root, cohort)["cohort_sha256"] == ev.cohort_digest(cohort)
    other = _cohort(["AAA", "BBB"], ["BBB"])
    with pytest.raises(ValueError, match="identity"):
        ev.read_result(root, other)


@pytest.mark.parametrize(
    ("update", "match"),
    [
        ({"status": ["COMPLETE"]}, "identity"),
        ({"metadata_write_observed_at": "2027-01-06T15:00:00"}, "decision"),
    ],
)
def test_completion_readers_port_reference_checks(
    tmp_path: Path, update: dict[str, Any], match: str
) -> None:
    root, cohort = _completed(tmp_path)
    _rewrite(root / "result.json", update)
    with pytest.raises(ValueError, match=match):
        ev.completed_candidate(root, cohort)
