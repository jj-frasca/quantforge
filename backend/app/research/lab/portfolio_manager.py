from collections.abc import Callable
from datetime import datetime
from fractions import Fraction
from math import isfinite

from pydantic import BaseModel, ConfigDict

from app.research.dataset import ResearchDataset
from app.research.lab.experiment import Experiment
from app.research.lab.paper import (
    ExitPolicy,
    PaperPosition,
    evaluate_forward,
    evaluate_lifecycle,
    freeze_graduate,
)

DatasetProvider = Callable[[str], ResearchDataset]


def _replace_position(position: PaperPosition, **updates: object) -> PaperPosition:
    payload = position.model_dump(round_trip=True)
    payload.update(updates)
    return PaperPosition.model_validate(payload)


def newly_promoted(before: list[PaperPosition], after: list[PaperPosition]) -> list[PaperPosition]:
    """The positions in `after` whose (symbol, strategy_name) was not in `before` — i.e. the
    graduates freshly promoted into the managed book this step. Lets the discovery consolidation
    report which NEW strategies just cleared the gate (visibility into what is working)."""
    prior = {(p.symbol, p.strategy_name) for p in before}
    return [p for p in after if (p.symbol, p.strategy_name) not in prior]


class DeflationCohorts(BaseModel):
    """The paper book split by the ADR-018 universe-deflation verdict recorded at promotion
    (ADR-033). The honest headline for any book summary: how many of these positions are actually
    distinguishable from best-of-N selection luck, and are those the ones performing forward?

    Positions whose verdict is unknown (frozen before ADR-033, or from a single-symbol run) are
    counted separately and excluded from both means — fabricating a control group out of missing
    metadata would be worse than reporting less."""

    model_config = ConfigDict(frozen=True)

    n_survivors: int
    n_non_survivors: int
    n_unknown: int
    survivor_mean_forward_sharpe: float | None = None
    non_survivor_mean_forward_sharpe: float | None = None


def _mean_forward_sharpe(positions: list[PaperPosition]) -> float | None:
    scored = [
        p.score.forward_sharpe
        for p in positions
        if p.score is not None and p.score.forward_bars > 0
    ]
    if not scored:
        return None
    total = sum(scored)
    if isfinite(total):
        return total / len(scored)
    exact_total = sum((Fraction.from_float(value) for value in scored), Fraction())
    return float(exact_total / len(scored))


def deflation_cohorts(positions: list[PaperPosition]) -> DeflationCohorts:
    """Summarize `positions` by their recorded universe-deflation verdict (ADR-033)."""
    survivors = [p for p in positions if p.survives_universe_deflation is True]
    non_survivors = [p for p in positions if p.survives_universe_deflation is False]
    unknown = [p for p in positions if p.survives_universe_deflation is None]
    return DeflationCohorts(
        n_survivors=len(survivors),
        n_non_survivors=len(non_survivors),
        n_unknown=len(unknown),
        survivor_mean_forward_sharpe=_mean_forward_sharpe(survivors),
        non_survivor_mean_forward_sharpe=_mean_forward_sharpe(non_survivors),
    )


def manage_portfolio(
    positions: list[PaperPosition],
    graduate_experiments: list[Experiment],
    frame_provider: DatasetProvider,
    *,
    exit_policy: ExitPolicy | None = None,
    now: datetime,
    universe_n_symbols: int | None = None,
) -> list[PaperPosition]:
    """Advance the managed paper book one step (ADR-020): PROMOTE new graduates, MONITOR every open
    position, and EXIT the deteriorating ones. Closed positions are kept as an honest record and a
    cut name is not re-promoted. Pure over `frame_provider` (injectable → testable without network).
    """
    policy = exit_policy or ExitPolicy()

    # Promote: freeze any graduate we don't already hold (open OR previously closed — a cut loser
    # is not re-added).
    held = {(p.symbol, p.strategy_name) for p in positions}
    book = list(positions)
    admitted_now: set[tuple[str, str]] = set()
    for experiment in graduate_experiments:
        if experiment.graduate is None:
            continue
        key = (experiment.symbol, experiment.graduate.strategy_name)
        if key in held:
            continue
        book.append(
            freeze_graduate(experiment, frozen_at=now, universe_n_symbols=universe_n_symbols)
        )
        held.add(key)
        admitted_now.add(key)

    # Monitor + exit: only OPEN positions; closed ones are left untouched.
    updated: list[PaperPosition] = []
    for position in book:
        if position.status != "open":
            updated.append(position)
            continue
        try:
            dataset = frame_provider(position.symbol)
            if not isinstance(dataset, ResearchDataset):
                raise TypeError("forward provider must return ResearchDataset")
            if dataset.quality_report.symbol != position.symbol.strip().upper():
                raise ValueError("forward dataset symbol does not match paper position")
        except (ValueError, KeyError, OSError, ArithmeticError, TypeError):
            # A per-position data fetch failure (flaky yfinance: no data, or a malformed bar that
            # makes the OHLCV normalizer raise decimal.InvalidOperation) must not crash the whole
            # managed book — leave this position unchanged this cycle and keep monitoring the rest
            # (prod 2026-08-04; same class of failure the hunts already guard against). A graduate
            # that was never scored is not admitted; it stays in the pool and is tried again.
            if (position.symbol, position.strategy_name) not in admitted_now:
                updated.append(position)
            continue
        score = evaluate_forward(position, dataset)
        if position.score is not None and score.as_of < position.score.as_of:
            updated.append(position)
            continue
        decision = evaluate_lifecycle(position, dataset.frame, policy)
        if decision.action == "exit":
            updated.append(
                _replace_position(
                    position,
                    status="closed",
                    closed_at=now,
                    exit_reasons=decision.reasons,
                    score=score,
                )
            )
        else:
            updated.append(_replace_position(position, score=score))
    return updated
