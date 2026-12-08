"""ADR-442: the second prospective cohort's seal is pure selection — no prices, no adapters."""

import ast
import gzip
import json
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pytest

from app.research.cross_sectional import second_cohort_seal as seal

_RUN = {
    "databaseId": 47967541171,
    "workflowName": "Fundamental sweep (sharded)",
    "createdAt": "2026-12-08T02:02:25Z",
    "headSha": seal.MIN_HEAD,
}
_BEFORE_DEADLINE = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


def _row(symbol: str, cik: int, combined: float | None, **extra: Any) -> dict[str, Any]:
    return {
        "symbol": symbol,
        "cik": cik,
        "combined_score": combined,
        "value_score": combined,
        "valuation_policy": "ADR-441" if combined is not None else None,
        "flags": [],
        **extra,
    }


def _pool() -> list[dict[str, Any]]:
    return [
        _row("AAA", 3, 0.5),
        _row("BBB", 1, 0.9),
        _row("CCC", 2, 0.9),
        _row("DDD", 4, None),
        _row("EEE", 5, 0.1),
        _row("FFF", 6, 0.2),
        _row("GGG", 7, 0.3),
        _row("OFF", 8, 0.99),  # not on the roster
    ]


_ROSTER = ["AAA", "BBB", "CCC", "DDD", "EEE", "FFF", "GGG"]


def test_session_labels_are_the_64_adr_442_dates() -> None:
    labels = seal.session_labels()
    assert len(labels) == 64
    assert labels[0] == "2026-12-14"
    assert labels[-1] == "2027-03-17"
    for excluded in ("2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15"):
        assert excluded not in labels
    assert "2026-12-24" in labels
    assert all(date.fromisoformat(x).weekday() < 5 for x in labels)


def test_select_ranks_descending_with_cik_then_symbol_tiebreak_and_ceil_quintile() -> None:
    selection = seal.select(_pool(), _ROSTER)
    assert selection["eligible"] == ["AAA", "BBB", "CCC", "EEE", "FFF", "GGG"]
    # ceil(6/5) = 2; BBB and CCC tie at 0.9 -> CIK 1 before CIK 2.
    assert selection["selected"] == ["BBB", "CCC"]


def test_select_excludes_null_combined_and_off_roster_rows() -> None:
    selection = seal.select(_pool(), _ROSTER)
    assert "DDD" not in selection["eligible"]
    assert "OFF" not in selection["selected"]


def test_select_never_filters_on_diagnostic_flags() -> None:
    pool = _pool()
    pool[1]["flags"] = ["stale_latest_fiscal_year", "non-positive EPS — P/E not meaningful"]
    assert seal.select(pool, _ROSTER)["selected"][0] == "BBB"


@pytest.mark.parametrize(
    "pool",
    [
        [*_pool(), _row("AAA", 99, 0.4)],
        [*_pool(), _row("ZZZ", 3, 0.4)],
    ],
)
def test_select_refuses_duplicate_roster_identities(pool: list[dict[str, Any]]) -> None:
    with pytest.raises(ValueError, match="identity"):
        seal.select(pool, [*_ROSTER, "ZZZ"])


def test_select_refuses_duplicate_roster_symbols() -> None:
    with pytest.raises(ValueError, match="identity"):
        seal.select(_pool(), [*_ROSTER, "AAA"])


def test_select_refuses_whole_pool_on_any_pre_adr_441_scored_row() -> None:
    pool = _pool()
    pool[4]["valuation_policy"] = None
    with pytest.raises(ValueError, match="policy"):
        seal.select(pool, _ROSTER)


def test_select_ignores_policy_of_off_roster_or_unscored_rows() -> None:
    pool = _pool()
    pool[-1]["valuation_policy"] = None
    pool[3]["valuation_policy"] = "ADR-022"
    assert seal.select(pool, _ROSTER)["selected"] == ["BBB", "CCC"]


def test_check_run_accepts_the_first_qualifying_sweep() -> None:
    seal.check_run(_RUN, head_descends_from_min=True)


@pytest.mark.parametrize(
    ("change", "descends"),
    [
        ({"workflowName": "CI"}, True),
        ({"createdAt": "2026-12-07T20:59:59Z"}, True),
        ({}, False),
    ],
)
def test_check_run_refuses_wrong_or_early_runs(change: dict[str, str], descends: bool) -> None:
    with pytest.raises(ValueError, match="run"):
        seal.check_run({**_RUN, **change}, head_descends_from_min=descends)


def test_check_clock_refuses_naive_and_past_deadline() -> None:
    seal.check_clock(_BEFORE_DEADLINE)
    with pytest.raises(ValueError, match="aware"):
        seal.check_clock(datetime(2026, 12, 10, 12, 0))
    with pytest.raises(ValueError, match="EXPIRED"):
        seal.check_clock(seal.SEAL_DEADLINE)


def test_overlap_counts_shared_selected_symbols_only() -> None:
    assert seal.overlap(["BBB", "CCC"], ["CCC", "XYZ"]) == 1


def _artifact(pool: list[dict[str, Any]] | None = None) -> bytes:
    return seal.build_artifact(
        records=pool or _pool(),
        roster=_ROSTER,
        input_revision="f" * 40,
        input_hashes={"data/fundamentals_pool.json": "a" * 64},
        run=_RUN,
        adr418_selected=["CCC"],
        adr418_cohort_sha256="c" * 64,
        protocol_sha256="b" * 64,
        sealed_at=_BEFORE_DEADLINE,
    )


def test_build_artifact_is_byte_identical_on_rerun_and_carries_the_protocol() -> None:
    first = _artifact()
    assert first == _artifact()
    cohort = json.loads(gzip.decompress(first))
    assert cohort["selection"]["selected"] == ["BBB", "CCC"]
    assert cohort["selection_accounting"]["adr418_selected_overlap"] == 1
    assert cohort["geometry"]["labels"] == seal.session_labels()
    assert cohort["geometry"]["entry_utc"] == "2026-12-14T21:00:00Z"
    assert cohort["geometry"]["exit_utc"] == "2027-03-17T20:00:00Z"
    assert cohort["evaluation"]["window"] == ["2027-03-18T00:00:00Z", "2027-03-19T00:00:00Z"]
    assert cohort["valuation_policy"] == "ADR-441"
    assert [r["symbol"] for r in cohort["eligible_original_records"]] == cohort["selection"][
        "eligible"
    ]


def test_build_artifact_refuses_after_deadline() -> None:
    with pytest.raises(ValueError, match="EXPIRED"):
        seal.build_artifact(
            records=_pool(),
            roster=_ROSTER,
            input_revision="f" * 40,
            input_hashes={},
            run=_RUN,
            adr418_selected=[],
            adr418_cohort_sha256="c" * 64,
            protocol_sha256="b" * 64,
            sealed_at=seal.SEAL_DEADLINE,
        )


def test_write_exclusive_refuses_an_existing_seal(tmp_path: Path) -> None:
    target = tmp_path / "cohort.json.gz"
    seal.write_exclusive(target, b"x")
    with pytest.raises(FileExistsError):
        seal.write_exclusive(target, b"y")
    assert target.read_bytes() == b"x"


def test_module_imports_no_price_source() -> None:
    tree = ast.parse(Path(seal.__file__).read_text())
    imported = {
        node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
    } | {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
    }
    assert not any("sources" in name or "yfinance" in name for name in imported)


def _cand(rev: str, pool: list[dict[str, Any]], run: dict[str, Any] | None = None) -> Any:
    return (rev, pool, _ROSTER, run or _RUN, True)


def test_first_passing_skips_policy_refused_commits_and_keeps_creation_order() -> None:
    stale = _pool()
    stale[0]["valuation_policy"] = None
    candidates = [_cand("c1", stale), _cand("c2", _pool()), _cand("c3", _pool())]
    assert seal.first_passing(candidates) == ("c2", _RUN)


def test_first_passing_skips_commits_from_non_qualifying_runs() -> None:
    early = {**_RUN, "databaseId": 1, "createdAt": "2026-12-07T20:00:00Z"}
    assert seal.first_passing([_cand("c1", _pool(), early), _cand("c2", _pool())])[0] == "c2"


def test_first_passing_does_not_skip_an_identity_refusal() -> None:
    with pytest.raises(ValueError, match="identity"):
        seal.first_passing([_cand("c1", [*_pool(), _row("AAA", 99, 0.4)]), _cand("c2", _pool())])


def test_first_passing_with_no_passing_commit_raises() -> None:
    stale = _pool()
    stale[0]["valuation_policy"] = None
    with pytest.raises(ValueError, match="no qualifying"):
        seal.first_passing([_cand("c1", stale)])


def test_policy_refusal_is_its_own_error_type() -> None:
    stale = _pool()
    stale[0]["valuation_policy"] = None
    with pytest.raises(seal.PolicyRefusedError):
        seal.select(stale, _ROSTER)


def test_producing_run_matches_the_run_whose_span_contains_the_commit() -> None:
    runs = [
        {
            **_RUN,
            "databaseId": 1,
            "createdAt": "2026-12-08T02:02:25Z",
            "updatedAt": "2026-12-08T03:00:00Z",
        },
        {
            **_RUN,
            "databaseId": 2,
            "createdAt": "2026-12-13T06:00:00Z",
            "updatedAt": "2026-12-13T07:00:00Z",
        },
    ]
    assert seal.producing_run("2026-12-13T06:59:00Z", runs)["databaseId"] == 2
    with pytest.raises(ValueError, match="run"):
        seal.producing_run("2026-12-10T00:00:00Z", runs)


def test_build_artifact_records_trial_rules_and_adr418_cohort_hash() -> None:
    cohort = json.loads(gzip.decompress(_artifact()))
    assert cohort["selection_accounting"]["adr418_cohort_sha256"] == "c" * 64
    assert "ADR-441" in cohort["selection_accounting"]["policy_check"]
    assert set(cohort["evaluation"]["outcomes"]) == {
        "PASS",
        "FAIL",
        "UNEVALUABLE",
        "EXPIRED",
        "INCOMPLETE",
    }
    assert "units" in cohort["account"]
    assert cohort["account"]["gross_companion_cost_rate"] == "0"


_UNPRICED = "no current price — value not scored (ADR-443)"


def _unpriced(symbol: str, cik: int, flags: list[str]) -> dict[str, Any]:
    return {**_row(symbol, cik, None), "value_score": None, "flags": flags}


def _roster_with(extra: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    return [*_pool(), *extra], [*_ROSTER, *(r["symbol"] for r in extra)]


def test_select_refuses_pool_with_more_than_five_unpriced_roster_rows() -> None:
    extra = [_unpriced(f"U{i}", 100 + i, [] if i % 2 else [_UNPRICED]) for i in range(6)]
    pool, roster = _roster_with(extra)
    with pytest.raises(seal.PoolRefusedError, match="unpriced"):
        seal.select(pool, roster)


def test_select_accepts_five_unpriced_and_ignores_otherwise_flagged_rows() -> None:
    # DDD (no value, no flags) is the fifth unpriced roster row.
    extra = [_unpriced(f"U{i}", 100 + i, [_UNPRICED]) for i in range(4)]
    extra += [_unpriced(f"S{i}", 200 + i, ["stale_latest_fiscal_year"]) for i in range(3)]
    pool, roster = _roster_with(extra)
    assert seal.select(pool, roster)["selected"] == ["BBB", "CCC"]


def test_first_passing_skips_an_incomplete_pool() -> None:
    extra = [_unpriced(f"U{i}", 100 + i, []) for i in range(6)]
    pool, roster = _roster_with(extra)
    assert seal.first_passing([("c1", pool, roster, _RUN, True), _cand("c2", _pool())])[0] == "c2"
