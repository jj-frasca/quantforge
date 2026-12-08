"""Consolidate the fundamental discovery sweep (ADR-029 Layer 3).

Usage: PYTHONPATH=. uv run python scripts/consolidate_fundamentals.py SHARD_DIR MAIN_POOL [RETIRED]

With RETIRED, rows whose CIK is absent from SEC's current ticker map move to that append-only
file (ADR-435). Merges every shard's fundamentals JSON in SHARD_DIR into MAIN_POOL (data/fundamentals_pool.json),
deduping by CIK and keeping the newest filing — so re-running a shard is idempotent and the pool
stays bounded at one row per company. Then prints the leaderboard: the genuinely good, reasonably
priced companies (ranked by combined quality*value, with a quality-only fallback). Committed by the
workflow in a single commit so N parallel shards never race to write the pool. Live/cloud, not CI.
"""

import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from app.data.sources.edgar import SecEdgarFundamentalsSource
from app.research.fundamentals.latest_flow_guard import withhold_out_of_band_latest_flow
from app.research.fundamentals.pool_guards import (
    withhold_financial_sic_scope,
    withhold_non_operating_net_income,
)
from app.research.fundamentals.record import (
    FundamentalRecord,
    load_fundamentals_pool,
    load_fundamentals_shard,
    merge_fundamental_records,
    rank_fundamentals,
    retire_absent_issuers,
)
from app.research.fundamentals.staleness import withhold_stale_value

_MAX_ABSENT_FRACTION = 0.10


def _retire(merged: list[FundamentalRecord], retired_path: Path) -> list[FundamentalRecord]:
    try:
        current = SecEdgarFundamentalsSource(user_agent="QuantForge-research-bot").current_ciks()
    except Exception as exc:  # any fetch/parse failure must not cost the sweep's merge
        print(f"retirement skipped: SEC ticker map unavailable ({type(exc).__name__})")
        return merged
    kept, retired = retire_absent_issuers(merged, current, max_absent_fraction=_MAX_ABSENT_FRACTION)
    absent = sum(r.cik not in current for r in merged)
    print(f"retirement: {absent}/{len(merged)} absent from SEC map")
    if not retired:
        print("nothing retired")
        return merged
    history = json.loads(retired_path.read_text()) if retired_path.exists() else []
    today = datetime.now(UTC).date().isoformat()
    history.extend({"retired_on": today, "record": r.model_dump(mode="json")} for r in retired)
    retired_path.write_text(json.dumps(history, indent=2) + "\n")
    print(f"retired {len(retired)} row(s) absent from SEC's ticker map -> {retired_path.name}")
    return kept


def main() -> None:
    shard_dir = Path(sys.argv[1])
    main_pool = Path(sys.argv[2])
    retired_path = Path(sys.argv[3]) if len(sys.argv) > 3 else None

    merged = load_fundamentals_pool(main_pool)
    shard_files = sorted(shard_dir.glob("fundamentals_shard_*.json"))
    skipped = 0
    for shard_file in shard_files:
        # A shard writer killed mid-write (a 350-minute-timeout cloud job) can leave truncated/
        # invalid JSON. One corrupt shard must not cost every OTHER shard's work for the week
        # (FINDING-057/ADR-129) — the same resilience fundamental_sweep.py already applies
        # per-company ("a bad name never crashes the shard").
        records = load_fundamentals_shard(shard_file)
        if records is None:
            print(f"skipping corrupt/invalid shard: {shard_file}")
            skipped += 1
            continue
        merged = merge_fundamental_records(merged, records)

    if retired_path is not None:
        merged = _retire(merged, retired_path)

    merged, withheld = withhold_stale_value(merged, datetime.now(UTC).date())
    print(f"stale latest fiscal year (ADR-436): value withheld on {withheld} row(s) not re-swept")
    merged, carried = withhold_out_of_band_latest_flow(merged)
    print(f"non-annual latest flow fact (ADR-439): value withheld on {carried} row(s)")
    merged, non_operating = withhold_non_operating_net_income(merged)
    print(f"non-operating net income (ADR-446): value withheld on {non_operating} row(s)")
    merged, financial = withhold_financial_sic_scope(merged)
    print(f"financial SIC division 6 (ADR-447): value withheld on {financial} row(s)")

    main_pool.parent.mkdir(parents=True, exist_ok=True)
    payload = [r.model_dump(mode="json") for r in merged]
    main_pool.write_text(json.dumps(payload, indent=2) + "\n")

    combined = rank_fundamentals(merged, by="combined", top=20)
    board = combined if combined else rank_fundamentals(merged, by="quality", top=20)
    basis = "combined quality*value" if combined else "quality (no priced names yet)"
    print(
        f"consolidated {len(shard_files) - skipped}/{len(shard_files)} shard(s) "
        f"({skipped} skipped) -> {len(merged)} companies in the pool.\n"
        f"Top {len(board)} by {basis}:"
    )
    for r in board:
        score = r.combined_score if combined else r.quality_score
        val = f"{r.value_score:.2f}" if r.value_score is not None else "  — "
        print(f"  {r.symbol:<7} score={score:.3f}  F={r.f_score}  value={val}  (FY{r.fiscal_year})")


if __name__ == "__main__":
    main()
