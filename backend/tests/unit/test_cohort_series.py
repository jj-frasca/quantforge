"""ADR-448: the quarterly prospective cohort series seal (no prices)."""

import gzip
import json
import subprocess
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.cross_sectional import cohort_series as cs
from app.research.cross_sectional import second_cohort_seal


def _row(symbol: str, cik: int, combined: float | None, sic: str = "7372") -> dict[str, Any]:
    return {
        "symbol": symbol,
        "cik": cik,
        "combined_score": combined,
        "value_score": combined,
        "valuation_policy": "ADR-441" if combined is not None else None,
        "sic_code": sic,
        "flags": [] if combined is not None else ["x"],
    }


def _pool(n: int = 12) -> tuple[list[dict[str, Any]], list[str]]:
    rows = [_row(f"S{i:02d}", 100 + i, (i % 7) / 10 + 0.01) for i in range(n)]
    return rows, [r["symbol"] for r in rows]


def test_calendar_has_eight_chained_cohorts_of_64_closes() -> None:
    assert len(cs.ENTRIES) == 8
    for i in range(1, 9):
        labels = cs.labels(i)
        assert len(labels) == 64
        assert labels[0] == cs.ENTRIES[i - 1].isoformat()
        if i < 8:
            assert labels[-1] == cs.ENTRIES[i].isoformat()
    assert cs.labels(1)[-1] == "2027-03-17"
    assert cs.labels(8)[-1] == "2028-12-14"
    assert "2026-12-25" not in cs.labels(1) and "2027-03-26" not in cs.labels(2)


def test_calendar_matches_adr442_for_cohort_one() -> None:
    assert cs.labels(1) == second_cohort_seal.session_labels()


def test_deadline_is_0930_new_york_across_dst() -> None:
    assert cs.seal_window(1)[1] == datetime(2026, 12, 14, 14, 30, tzinfo=UTC)
    assert cs.seal_window(3)[1] == datetime(2027, 6, 16, 13, 30, tzinfo=UTC)


def test_window_opens_at_close_five_sessions_before_entry() -> None:
    assert cs.seal_window(1)[0] == datetime(2026, 12, 7, 21, 0, tzinfo=UTC)
    assert cs.seal_window(3)[0] == datetime(2027, 6, 9, 20, 0, tzinfo=UTC)


def test_check_clock_refuses_naive_and_late() -> None:
    with pytest.raises(ValueError, match="aware"):
        cs.check_clock(1, datetime(2026, 12, 10, 12, 0))
    with pytest.raises(ValueError, match="EXPIRED"):
        cs.check_clock(1, datetime(2026, 12, 14, 14, 30, tzinfo=UTC))
    cs.check_clock(1, datetime(2026, 12, 14, 14, 29, tzinfo=UTC))


def test_qualifying_run_window_and_ancestry() -> None:
    run = {"workflowName": cs.SWEEP_WORKFLOW, "createdAt": "2026-12-08T07:30:38Z"}
    assert cs.qualifies(run, 1, descends=True)
    assert not cs.qualifies(run, 1, descends=False)
    assert not cs.qualifies({**run, "createdAt": "2026-12-07T20:59:59Z"}, 1, descends=True)
    assert not cs.qualifies({**run, "createdAt": "2026-12-14T14:30:00Z"}, 1, descends=True)
    assert not cs.qualifies({**run, "workflowName": "CI"}, 1, descends=True)


def test_select_matches_adr442_on_adr441_pools() -> None:
    rows, roster = _pool(23)
    assert cs.select(rows, roster, "ADR-441") == second_cohort_seal.select(rows, roster)


@given(st.lists(st.integers(min_value=0, max_value=5), min_size=1, max_size=40))
def test_select_property_matches_adr442(scores: list[int]) -> None:
    rows = [_row(f"S{i:02d}", 100 + i, s / 10 if s else None) for i, s in enumerate(scores)]
    roster = [r["symbol"] for r in rows]
    assert cs.select(rows, roster, "ADR-441") == second_cohort_seal.select(rows, roster)


def test_select_refuses_scored_sic6_and_foreign_policy() -> None:
    rows, roster = _pool()
    with pytest.raises(cs.PoolRefusedError, match="SIC"):
        cs.select([*rows[:-1], _row("S11", 111, 0.5, sic=" 6022")], roster, "ADR-441")
    with pytest.raises(cs.PoolRefusedError, match="policy"):
        cs.select(rows, roster, "ADR-999")


def test_select_refuses_too_many_unpriced() -> None:
    rows, roster = _pool()
    unpriced = [{**r, "value_score": None, "combined_score": None, "flags": []} for r in rows[:6]]
    with pytest.raises(cs.PoolRefusedError, match="unpriced"):
        cs.select([*unpriced, *rows[6:]], roster, "ADR-441")


def test_first_passing_skips_refused_and_non_qualifying() -> None:
    rows, roster = _pool()
    good_run = {"workflowName": cs.SWEEP_WORKFLOW, "createdAt": "2026-12-08T07:30:38Z"}
    bad_rows = [*rows[:-1], _row("S11", 111, 0.5, sic="6022")]
    candidates = [
        ("c0", rows, roster, good_run, False),
        ("c1", bad_rows, roster, good_run, True),
        ("c2", rows, roster, good_run, True),
        ("c3", rows, roster, good_run, True),
    ]
    assert cs.first_passing(1, candidates, "ADR-441")[0] == "c2"
    with pytest.raises(ValueError, match="no qualifying"):
        cs.first_passing(1, candidates[:2], "ADR-441")


def test_scoring_paths_filter() -> None:
    listing = [
        "backend/app/data/fundamentals.py",
        "backend/app/data/flow_facts.py",
        "backend/app/data/sources/yfinance.py",
        "backend/app/research/fundamentals/quality.py",
        "backend/app/research/fundamentals/sub/x.py",
        "backend/app/research/valuation/score.py",
        "backend/scripts/fundamental_sweep.py",
        "backend/scripts/consolidate_fundamentals.py",
        "backend/scripts/other.py",
    ]
    assert cs.scoring_paths(listing) == sorted(
        [
            "backend/app/data/fundamentals.py",
            "backend/app/data/flow_facts.py",
            "backend/app/research/fundamentals/quality.py",
            "backend/app/research/valuation/score.py",
            "backend/scripts/fundamental_sweep.py",
            "backend/scripts/consolidate_fundamentals.py",
        ]
    )


def test_chain_requires_every_earlier_cohort() -> None:
    cs.check_chain(1, sealed=set(), missed=set())
    cs.check_chain(3, sealed={1}, missed={2})
    with pytest.raises(ValueError, match="chain"):
        cs.check_chain(3, sealed={1}, missed=set())
    with pytest.raises(ValueError, match="already"):
        cs.check_chain(2, sealed={1, 2}, missed=set())
    with pytest.raises(ValueError, match="already"):
        cs.check_chain(2, sealed={1}, missed={2})


def test_turnover_against_previous_selection_only() -> None:
    assert cs.turnover(["A", "B", "C", "D"], None) is None
    assert cs.turnover(["A", "B", "C", "D"], ["A", "B", "X", "Y"]) == 0.5
    assert cs.turnover(["A"], ["A"]) == 0.0


def _artifact(**overrides: Any) -> bytes:
    rows, roster = _pool()
    kwargs: dict[str, Any] = {
        "index": 1,
        "records": rows,
        "roster": roster,
        "policy": "ADR-441",
        "input_revision": "rev",
        "input_hashes": {"pool": "h"},
        "run": {"databaseId": 1, "headSha": "abc"},
        "scoring_hashes": {"backend/app/data/fundamentals.py": "f"},
        "previous_selected": None,
        "previous_index": None,
        "protocol_sha256": "p",
        "sealed_at": datetime(2026, 12, 9, tzinfo=UTC),
    }
    kwargs.update(overrides)
    return cs.build_artifact(**kwargs)


def test_artifact_is_byte_stable_and_complete() -> None:
    raw = _artifact()
    assert raw == _artifact()
    cohort = json.loads(gzip.decompress(raw))
    assert cohort["cohort_id"] == "ADR-448-1"
    assert cohort["geometry"]["labels"] == cs.labels(1)
    assert cohort["geometry"]["deadline_utc"] == "2026-12-14T14:30:00Z"
    assert cohort["vintage"]["run_head_sha"] == "abc"
    assert cohort["vintage"]["scoring_path_sha256"] == {"backend/app/data/fundamentals.py": "f"}
    assert cohort["counts"] == {"eligible": 12, "selected": 3}
    assert cohort["selection_accounting"]["turnover_vs_previous"] is None
    assert cohort["account"]["delisting"].startswith("forward-fill")
    assert cohort["geometry"]["evaluation_day_utc"] == "2027-03-18"
    assert cohort["selection_accounting"]["previous_cohort_index"] is None


def test_artifact_refuses_late_clock() -> None:
    with pytest.raises(ValueError, match="EXPIRED"):
        _artifact(sealed_at=datetime(2026, 12, 15, tzinfo=UTC))


def test_write_exclusive_refuses_overwrite(tmp_path: Path) -> None:
    out = tmp_path / "cohort-1.json.gz"
    cs.write_exclusive(out, b"x")
    with pytest.raises(FileExistsError):
        cs.write_exclusive(out, b"y")


def test_module_imports_no_price_code() -> None:
    probe = (
        "import sys; import app.research.cross_sectional.cohort_series; "
        "bad = [m for m in sys.modules if m.split('.')[0] in ('yfinance', 'pandas') "
        "or m.startswith('app.data.sources')]; print(bad); sys.exit(1 if bad else 0)"
    )
    done = subprocess.run(
        [sys.executable, "-c", probe], cwd=Path(__file__).parents[2], capture_output=True
    )
    assert done.returncode == 0, done.stdout


def test_entries_are_trading_days() -> None:
    for entry in cs.ENTRIES:
        assert entry.weekday() < 5 and entry not in cs.HOLIDAYS
    assert date(2028, 1, 3) not in cs.HOLIDAYS


def test_scoring_paths_require_every_fixed_path() -> None:
    with pytest.raises(ValueError, match="missing"):
        cs.scoring_paths(["backend/app/data/fundamentals.py"])


def test_previous_sealed_skips_missed_cohorts() -> None:
    assert cs.previous_sealed(1, set()) is None
    assert cs.previous_sealed(4, {1, 2}) == 2
    assert cs.previous_sealed(3, {1, 4}) == 1


def test_window_runs_keep_a_run_created_before_the_window_that_ends_inside_it() -> None:
    early = {"createdAt": "2026-12-07T20:52:19Z", "updatedAt": "2026-12-07T21:08:30Z"}
    stale = {"createdAt": "2026-12-07T10:00:00Z", "updatedAt": "2026-12-07T11:00:00Z"}
    assert cs.window_runs([early, stale], 1) == [early]
    assert not cs.qualifies({**early, "workflowName": cs.SWEEP_WORKFLOW}, 1, descends=True)


def test_scored_sic6_row_outside_the_roster_refuses_the_pool() -> None:
    rows, roster = _pool()
    with pytest.raises(cs.PoolRefusedError, match="SIC"):
        cs.select([*rows, _row("BANK", 999, 0.9, sic="6022")], roster, "ADR-441")


def test_evaluation_days_match_the_adr_table() -> None:
    assert [cs.evaluation_day(i) for i in range(1, 9)] == [
        "2027-03-18",
        "2027-06-17",
        "2027-09-17",
        "2027-12-16",
        "2028-03-17",
        "2028-06-16",
        "2028-09-18",
        "2028-12-15",
    ]
