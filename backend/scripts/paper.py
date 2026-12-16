"""Advance the MANAGED paper portfolio (ADR-019/020).

Usage: PYTHONPATH=. uv run python scripts/paper.py

One managed step: PROMOTE every research-pool graduate we don't already hold, MONITOR each open
position on fresh daily bars (scored ONLY on data after its freeze), and EXIT any that deteriorate
(rolling-Sharpe decay, forward-drawdown breach, or no longer beating buy-and-hold). Winners in,
losers cut — automatically. Portfolio persists in-repo. Local-only (live network); never in CI.
"""

from datetime import UTC, datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

from app.config import get_settings
from app.dependencies import build_data_adapter
from app.research.dataset import ResearchDataset, current_git_revision, fetch_research_dataset
from app.research.lab.experiment import PartitionedExperimentStore
from app.research.lab.history import RECENT_HISTORY_START
from app.research.lab.paper import JsonFilePaperPortfolio
from app.research.lab.portfolio_manager import deflation_cohorts, manage_portfolio

DATA = Path(__file__).resolve().parents[2] / "data"
POOL = DATA / "research_pool"  # per-symbol partitions (ADR-032)
PORTFOLIO = DATA / "paper_portfolio.json"
NEW_YORK = ZoneInfo("America/New_York")
CLOSE_BUFFER = time(16, 15)


def _fmt(value: float | None) -> str:
    return f"{value:.2f}" if value is not None else "n/a"


def completed_session_cutoff(now: datetime) -> datetime:
    """Exclusive end of the bars a launch at `now` may score (ADR-463).

    Daily bars are stamped at New York midnight, so ending there drops today's unfinished bar.
    This does not prove that the provider has finalized the earlier bars.
    """
    if now.utcoffset() is None:
        raise ValueError("paper accrual requires an aware clock")
    local = now.astimezone(NEW_YORK)
    if local.time() >= CLOSE_BUFFER:
        return now
    return datetime.combine(local.date(), time(), tzinfo=NEW_YORK).astimezone(UTC)


def main() -> None:
    now = datetime.now(UTC)
    cutoff = completed_session_cutoff(now)
    pool = PartitionedExperimentStore(POOL)
    portfolio = JsonFilePaperPortfolio(PORTFOLIO)
    adapter = build_data_adapter(get_settings())
    git_commit_hash = current_git_revision()

    def frame_provider(symbol: str) -> ResearchDataset:
        return fetch_research_dataset(
            adapter,
            symbol,
            RECENT_HISTORY_START,
            cutoff,
            git_commit_hash=git_commit_hash,
        )

    experiments = pool.all()
    graduates = [e for e in experiments if e.graduate is not None]
    before = {p.symbol for p in portfolio.positions()}
    # ADR-033: the universe a graduate was selected from IS the deflation denominator.
    universe_n_symbols = len({e.symbol for e in experiments})
    updated = manage_portfolio(
        portfolio.positions(),
        graduates,
        frame_provider,
        now=now,
        universe_n_symbols=universe_n_symbols,
    )
    portfolio.save(updated)

    for position in updated:
        if position.symbol not in before:
            print(f"PROMOTED {position.symbol} / {position.strategy_name} (frozen {now.date()})")
        if position.status == "closed" and position.closed_at == now:
            print(
                f"EXITED   {position.symbol} / {position.strategy_name}: "
                f"{'; '.join(position.exit_reasons)}"
            )

    print(f"\n{'=' * 82}\nMANAGED PAPER PORTFOLIO — forward performance since freeze\n{'=' * 82}")
    print(
        f"{'symbol':<7}{'strategy':<30}{'status':>8}{'fwd bars':>9}"
        f"{'fwd ret':>9}{'fwd SR':>8}{'B&H SR':>8}  beats"
    )
    for position in updated:
        s = position.score
        if s is None:
            continue
        beats = "—" if s.forward_bars == 0 else ("YES" if s.beats_buy_and_hold else "no")
        print(
            f"{position.symbol:<7}{position.strategy_name:<30}{position.status:>8}"
            f"{s.forward_bars:>9}{s.forward_return * 100:>8.1f}%{s.forward_sharpe:>8.2f}"
            f"{s.buy_and_hold_sharpe:>8.2f}  {beats}"
        )
    n_open = sum(1 for p in updated if p.status == "open")
    n_closed = sum(1 for p in updated if p.status == "closed")
    print(f"\n{n_open} open, {n_closed} closed.")

    cohorts = deflation_cohorts([p for p in updated if p.status == "open"])
    surv = _fmt(cohorts.survivor_mean_forward_sharpe)
    non = _fmt(cohorts.non_survivor_mean_forward_sharpe)
    print(
        f"universe deflation (ADR-033, N={universe_n_symbols}): "
        f"{cohorts.n_survivors} clear the best-of-N bar (mean fwd Sharpe {surv}), "
        f"{cohorts.n_non_survivors} do not ({non}), {cohorts.n_unknown} unknown"
    )


if __name__ == "__main__":
    main()
