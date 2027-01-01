"""Advance the MANAGED paper portfolio (ADR-019/020).

Usage: PYTHONPATH=. uv run python scripts/paper.py

One managed step: PROMOTE every research-pool graduate we don't already hold, MONITOR each open
position on fresh daily bars (scored ONLY on data after its freeze), and EXIT any that deteriorate
(rolling-Sharpe decay, forward-drawdown breach, or no longer beating buy-and-hold). Winners in,
losers cut — automatically. Portfolio persists in-repo. Local-only (live network); never in CI.
"""

from datetime import UTC, datetime
from pathlib import Path

from app.config import get_settings
from app.dependencies import build_data_adapter
from app.research.dataset import ResearchDataset, current_git_revision, fetch_research_dataset
from app.research.lab.experiment import PartitionedExperimentStore
from app.research.lab.history import RECENT_HISTORY_START
from app.research.lab.paper import JsonFilePaperPortfolio
from app.research.lab.paper_close import (
    HistoryDetail,
    PaperCoverageError,
    identities,
    require_bars,
    require_book,
    session,
    starting_book,
)
from app.research.lab.portfolio_manager import deflation_cohorts, manage_portfolio

DATA = Path(__file__).resolve().parents[2] / "data"
POOL = DATA / "research_pool"  # per-symbol partitions (ADR-032)
PORTFOLIO = DATA / "paper_portfolio.json"


def _fmt(value: float | None) -> str:
    return f"{value:.2f}" if value is not None else "n/a"


def main() -> None:
    now = datetime.now(UTC)
    label = session(now)
    if label is None:
        print("Skipped paper accrual before 16:15 America/New_York or on a non-session.")
        return

    held = starting_book(PORTFOLIO, now)
    if any(
        (p.score is not None and p.score.as_of >= label) or (p.closed_at and p.closed_at >= label)
        for p in held
    ):
        require_book(held, label, now, requested_start=RECENT_HISTORY_START, first_bars=None)
        print("No new paper session. Existing publication remains unchanged.")
        return
    prior: dict[str, datetime] = {}
    for p in held:
        if p.status == "open":
            # Preserve the history of unscored rows too. Share the earliest anchor
            # across distinct strategies for a symbol.
            anchor = min(p.score.as_of, p.frozen_at) if p.score else p.frozen_at
            prior[p.symbol] = min(prior.get(p.symbol, label), anchor)
    pool = PartitionedExperimentStore(POOL)
    adapter = build_data_adapter(get_settings())
    if adapter.source != "alpaca":
        raise ValueError("Configured Alpaca data is required for the paper book")
    git_commit_hash = current_git_revision()
    first_bars: dict[str, datetime] = {}
    input_failures: dict[str, str | HistoryDetail] = {}

    def frame_provider(symbol: str) -> ResearchDataset:
        # The manager leaves failed rows untouched and continues monitoring.
        # Keep a bounded diagnostic for the final refusal, never a vendor exception body.
        try:
            data = fetch_research_dataset(
                adapter,
                symbol,
                RECENT_HISTORY_START,
                now,
                git_commit_hash=git_commit_hash,
            )
        except OSError:
            input_failures.setdefault(symbol, "adapter_io")
            raise
        except (ValueError, KeyError, ArithmeticError, TypeError):
            input_failures.setdefault(symbol, "validation")
            raise
        try:
            first = require_bars(data, label, prior.get(symbol))
        except PaperCoverageError as exc:
            input_failures.setdefault(symbol, PaperCoverageError.failure(exc))
            raise
        # Every fetch for a shared symbol must cover the longest required history.
        first_bars[symbol] = max(first_bars.get(symbol, first), first)
        return data

    experiments = pool.all()
    graduates = [e for e in experiments if e.graduate is not None]
    before = {p.symbol for p in held}
    # ADR-033: the universe a graduate was selected from IS the deflation denominator.
    universe_n_symbols = len({e.symbol for e in experiments})
    updated = manage_portfolio(
        held,
        graduates,
        frame_provider,
        now=now,
        universe_n_symbols=universe_n_symbols,
    )
    finished = datetime.now(UTC)
    if session(finished) != label:
        raise ValueError("Paper accrual crossed the session boundary")
    require_book(
        updated,
        label,
        finished,
        requested_start=RECENT_HISTORY_START,
        first_bars=first_bars,
        input_failures=input_failures,
    )
    if not identities(held, now) <= identities(updated, finished):
        raise ValueError("Accrual dropped existing paper rows")
    if starting_book(PORTFOLIO, finished) != held:
        raise ValueError("Paper book changed during accrual")
    JsonFilePaperPortfolio(PORTFOLIO).save(updated)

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
