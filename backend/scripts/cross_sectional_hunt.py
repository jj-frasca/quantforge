"""Cross-sectional universe hunt driver (ADR-024).

Usage: PYTHONPATH=. uv run python scripts/cross_sectional_hunt.py [SYMBOLS_OR_UNIVERSE.txt]
       (default universe: data/universes/sp500.txt)
       HISTORY_START=YYYY-MM-DD env var overrides the fetch start date (default:
       RECENT_HISTORY_START). ADR-414: a universe file alone only changes WHICH symbols are
       hunted, not how far back their price history is fetched -- the two are independent and a
       long-history universe needs this override to actually get a longer panel.

Ranks the whole universe each period and goes long the top / short the bottom (cross-sectional
momentum + short-term reversal), realizes ONE dollar-neutral portfolio return series per config,
and runs it through the SAME graduation gate a single-name strategy must clear (DSR/PBO/stability/
MinTRL/holdout/beat-benchmark). Findings accumulate in data/cross_sectional_pool.json so search
effort compounds via the MinTRL flywheel. Local-only / cloud cron (live network); never in CI.

DATA SOURCE (load-bearing): forces YFinanceAdapter — cross-sectional momentum needs a long common
history (lookbacks up to ~252 bars + a MinTRL-worthy holdout), and Alpaca's free IEX feed only
reaches back a few years (ADR-015). Same rationale as scripts/hunt.py.
"""

import os
import sys
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path

from app.data.sources.retry import CLOUD
from app.data.sources.yfinance_pending_close import PendingCloseYFinanceAdapter
from app.research.cross_sectional.hunt import run_cross_sectional_hunt
from app.research.cross_sectional.store import JsonFileCrossSectionalStore
from app.research.dataset import ResearchDataset, current_git_revision, fetch_research_dataset
from app.research.fundamentals.record import load_fundamentals_pool, score_maps
from app.research.lab.history import RECENT_HISTORY_START

DATA = Path(__file__).resolve().parents[2] / "data"
POOL = DATA / "cross_sectional_pool.json"
FUNDAMENTALS_POOL = DATA / "fundamentals_pool.json"
DEFAULT_UNIVERSE = DATA / "universes" / "sp500.txt"


def _resolve_symbols(args: list[str]) -> list[str]:
    """A single .txt path -> one symbol per line; else the args as tickers; else the sp500 file."""
    if len(args) == 1 and args[0].endswith(".txt"):
        path = Path(args[0])
    elif args:
        return [s.strip().upper() for s in args if s.strip()]
    else:
        path = DEFAULT_UNIVERSE
    return [s.strip().upper() for s in path.read_text().splitlines() if s.strip()]


def _resolve_history_start(env: Mapping[str, str]) -> datetime:
    """HISTORY_START env var, parsed -> RECENT_HISTORY_START default (ADR-414). An unset or
    empty-string value falls back to the default; any other unparseable value raises rather than
    silently using the default, so a typo in a workflow_dispatch input fails loudly, not quietly."""
    raw = env.get("HISTORY_START", "")
    if not raw:
        return RECENT_HISTORY_START
    return datetime.fromisoformat(raw).replace(tzinfo=UTC)


def main() -> None:
    symbols = _resolve_symbols(sys.argv[1:])
    history_start = _resolve_history_start(os.environ)
    # forced: cross-sectional momentum needs a long common history.
    adapter = PendingCloseYFinanceAdapter(retry=CLOUD)
    store = JsonFileCrossSectionalStore(POOL)
    now = datetime.now(UTC)
    git_revision = current_git_revision()

    def dataset_provider(symbol: str) -> ResearchDataset:
        return fetch_research_dataset(
            adapter,
            symbol,
            history_start,
            now,
            git_commit_hash=git_revision,
        )

    # The weekly pool supplies the legs. Missing symbols stay outside factor ranks.
    # Preserve globally supplied legs even with zero requested coverage, while
    # checking ownership only in the resolved requested universe (ADR-371).
    records = load_fundamentals_pool(FUNDAMENTALS_POOL)
    quality_supplied = any(record.quality_score is not None for record in records)
    value_supplied = any(record.value_score is not None for record in records)
    requested = set(symbols)
    quality_scores, value_scores = score_maps(
        [record for record in records if record.symbol.upper() in requested]
    )
    print(
        f"Cross-sectional hunt over {len(symbols)} symbols (yfinance max history); "
        f"requested fundamentals: {len(quality_scores)} quality / {len(value_scores)} value scores\n"
    )
    try:
        result = run_cross_sectional_hunt(
            symbols,
            dataset_provider,
            store=store,
            quality_scores=quality_scores if quality_supplied else None,
            value_scores=value_scores if value_supplied else None,
            rationale="scheduled cross-sectional hunt",
        )
    except ValueError as exc:
        # Not enough usable data to rank cross-sectionally (too few symbols with history, or a thin
        # common window). That's a data condition, not a code failure — exit 0 so the scheduled job
        # doesn't red + email on a transient vendor day. No pool is written; the commit step no-ops.
        print(f"cross-sectional hunt skipped: {exc}")
        return
    exp = result.experiment

    print(
        f"panel: {len(exp.universe_symbols)} symbols x {result.panel_bars} bars "
        f"({len(result.errors)} skipped); lifetime trials {exp.lifetime_trials}\n"
    )
    print(
        f"Newest row dropped: {len(adapter.unfinished_symbols)} session still open, "
        f"{len(adapter.pending_symbols)} close not yet published\n"
    )
    # IC columns (ADR-035): mean rank IC and its t-stat say whether the RANKING carried
    # information at all — a good Sharpe with a ~0 IC is a concentration story, not a factor.
    print(
        f"{'strategy':<14}{'DSR':>7}{'PBO':>7}{'stability':>11}{'obs Sharpe':>12}"
        f"{'mean IC':>9}{'IC t':>7}"
    )
    for trial in sorted(exp.trials, key=lambda t: t.deflated_sharpe, reverse=True):
        ic = f"{trial.ic.mean:>9.3f}{trial.ic.t_stat:>7.1f}" if trial.ic else f"{'—':>9}{'—':>7}"
        print(
            f"{trial.strategy_name:<14}{trial.deflated_sharpe:>7.2f}{trial.pbo:>7.2f}"
            f"{trial.parameter_stability_score:>11.2f}{trial.observed_sharpe:>12.2f}{ic}"
        )

    if exp.graduate is not None:
        g = exp.graduate
        print(
            f"\nGRADUATED ✅ {g.strategy_name} {g.parameters} "
            f"holdout Sharpe {g.holdout_sharpe:.2f} (vs equal-weight benchmark)"
        )
    else:
        reasons = exp.best_gate_result.reasons if exp.best_gate_result else []
        print(f"\nno graduate. gate reasons: {'; '.join(reasons) if reasons else '—'}")

    if result.errors:
        shown = list(result.errors.items())[:10]
        print("skipped:", ", ".join(f"{s} ({e})" for s, e in shown))


if __name__ == "__main__":
    main()
