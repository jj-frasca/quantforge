"""Consolidate the daily discovery matrix (ADR-026).

Usage: PYTHONPATH=. uv run python scripts/consolidate_pool.py SHARD_DIR POOL_DIR

Merges every shard pool JSON in SHARD_DIR into the per-symbol pool POOL_DIR (dedup by
experiment_id — idempotent, ADR-032). The paper-forward workflow is the sole production writer of
the managed paper book and promotes committed graduates on its next run (ADR-152). Committed by the
workflow in a single commit, so N parallel shards never race to write the pool. Local-only / cloud;
never in CI.
"""

import json
import sys
from datetime import UTC
from pathlib import Path

from app.research.lab.experiment import (
    Experiment,
    Graduate,
    JsonFileExperimentStore,
    PartitionedExperimentStore,
    Trial,
)


def _key(
    e: Experiment, t: Trial | Graduate
) -> tuple[str, str, tuple[tuple[str, float | int], ...]]:
    # The model already validates numeric parameters. Numeric equality covers
    # 2 and 2.0, and sorting removes JSON field order from the identity.
    return (
        e.symbol.strip().upper(),
        t.strategy_name,
        tuple(sorted(t.parameters.items())),
    )


def refresh_delta(prior: list[Experiment], current: list[Experiment]) -> dict[str, int | str]:
    """Compare retained snapshots. An absent finalist need not be a new hypothesis."""
    prior_ids = {e.experiment_id for e in prior}
    added = [e for e in current if e.experiment_id not in prior_ids]
    old = {_key(e, t) for e in prior for t in e.trials}
    rows = [_key(e, t) for e in added for t in e.trials]
    settings = set(rows)
    unseen = settings - old
    previous = {_key(e, e.graduate) for e in prior if e.graduate is not None}
    graduates = [_key(e, e.graduate) for e in added if e.graduate is not None]
    first = set(graduates) - previous
    # An increased input count can also be a backfill. Request timestamps
    # alone do not demonstrate either new prices or out-of-sample evidence.
    sizes: dict[str, int] = {}
    for e in prior:
        if e.n_bars is not None:
            sizes[e.symbol] = max(sizes.get(e.symbol, 0), e.n_bars)
    longer = {
        e.symbol
        for e in added
        if e.symbol in sizes and e.n_bars is not None and e.n_bars > sizes[e.symbol]
    }
    dates = {
        e.created_at.astimezone(UTC).date().isoformat()
        if e.created_at.utcoffset() is not None
        else "unknown"
        for e in added
    }
    return {
        "run_dates_utc": ",".join(sorted(dates)) or "none",
        "added_experiments_retained": len(added),
        "evaluated_configs_recorded": sum(t.n_evaluated_configs for e in added for t in e.trials),
        "finalist_rows": len(rows),
        "distinct_settings": len(settings),
        "within_batch_repeat_rows": len(rows) - len(settings),
        "settings_revisited": len(settings & old),
        "settings_absent_from_prior": len(unseen),
        "symbol_families_absent_from_prior": len({k[:2] for k in settings} - {k[:2] for k in old}),
        "symbols_with_more_input_bars": len(longer),
        "graduate_rows": len(graduates),
        "distinct_graduate_settings": len(set(graduates)),
        "graduate_settings_revisited": len(set(graduates) & previous),
        "first_graduate_settings": len(first),
        "first_graduates_from_unseen_settings": len(first & unseen),
        "first_graduate_symbol_families": len({k[:2] for k in first} - {k[:2] for k in previous}),
    }


def main() -> None:
    shard_dir = Path(sys.argv[1])
    pool_dir = Path(sys.argv[2])

    pool = PartitionedExperimentStore(pool_dir)
    prior = pool.all()
    seen = {e.experiment_id: e for e in prior}
    if len(seen) != len(prior):
        raise ValueError("Duplicate retained discovery experiment identity")
    incoming: list[Experiment] = []
    replays = 0
    shard_files = sorted(shard_dir.glob("*.json"))
    for shard_file in shard_files:
        for e in JsonFileExperimentStore(shard_file).all():
            existing = seen.get(e.experiment_id)
            if existing is not None:
                if existing != e:
                    raise ValueError("Conflicting discovery experiment identity")
                replays += 1
                continue
            seen[e.experiment_id] = e
            incoming.append(e)
    # One partition write per touched symbol; retention is applied by the store (ADR-032), so the
    # pool stays bounded no matter which writer got here.
    pool.extend(incoming)
    merged = pool.all()
    print(
        "Legacy refresh vs previous retained pool "
        + json.dumps(
            {**refresh_delta(prior, merged), "ignored_replay_ids": replays},
            sort_keys=True,
        )
    )
    graduates = [e for e in merged if e.graduate is not None]
    print(
        f"consolidated {len(shard_files)} shard(s) -> {len(merged)} experiments "
        f"({len(incoming)} incoming), {len(graduates)} retained graduate rows; "
        "paper-forward will reconcile promotions"
    )


if __name__ == "__main__":
    main()
