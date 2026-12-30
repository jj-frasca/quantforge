import numpy as np
import pandas as pd

from app.research.backtesting.engine import BacktestEngine
from app.research.strategies.base import BaseStrategy
from app.validation.deflated_sharpe import deflated_sharpe
from app.validation.parameter_stability import parameter_stability
from app.validation.pbo import probability_of_backtest_overfitting
from app.validation.purged_cv import (
    NoUsablePurgedFoldsError,
    lookback_embargo,
    purged_cv_evaluate,
    purged_kfold_splits,
)
from app.validation.regime_analysis import analyze_regimes
from app.validation.report import Interpretation, RegimeBreakdownEntry, ValidationReport
from app.validation.walk_forward import walk_forward_evaluate, walk_forward_splits

_SHORT_SAMPLE = 100


def _interpret(pbo: float, dsr: float, stability: float) -> list[Interpretation]:
    """Plain-English thresholds for the headline metrics.

    Notes:
        Thresholds are intentionally simple and visible — a non-quant reader of the
        UI should see *what* each number means without having to know the methodology.
        Sources for the cutoffs: Bailey & López de Prado (2014) on PBO interpretation,
        Bailey & López de Prado (2014) DSR > 0 as the multiple-testing-survival bar,
        and a parameter-stability rule-of-thumb (>0.7 = robust, <0.4 = fragile).
    """
    items: list[Interpretation] = []

    if pbo < 0.3:
        items.append(
            Interpretation(
                metric="pbo",
                message=(
                    f"PBO {pbo:.0%} — low frequency of in-sample winners ranking at or below "
                    "the out-of-sample midpoint among tested configurations. This diagnostic "
                    "does not establish a profitable edge or future performance."
                ),
                verdict="good",
            )
        )
    elif pbo < 0.5:
        items.append(
            Interpretation(
                metric="pbo",
                message=(
                    f"PBO {pbo:.0%} — moderate frequency of in-sample winners ranking at or below "
                    "the out-of-sample midpoint among tested configurations. This diagnostic "
                    "does not establish a profitable edge or future performance."
                ),
                verdict="warning",
            )
        )
    else:
        items.append(
            Interpretation(
                metric="pbo",
                message=(
                    f"PBO {pbo:.0%} — high frequency of in-sample winners ranking at or below "
                    "the out-of-sample midpoint among tested configurations. This diagnostic "
                    "does not establish a profitable edge or future performance."
                ),
                verdict="bad",
            )
        )

    if dsr > 0:
        items.append(
            Interpretation(
                metric="deflated_sharpe",
                message=(
                    f"Selection-adjusted Sharpe margin {dsr:.2f} — survives the multiple-testing "
                    "penalty for the number of configurations tried."
                ),
                verdict="good",
            )
        )
    else:
        items.append(
            Interpretation(
                metric="deflated_sharpe",
                message=(
                    f"Selection-adjusted Sharpe margin {dsr:.2f} — observed Sharpe doesn't "
                    "survive the multiple-testing penalty; plausibly attributable to luck."
                ),
                verdict="bad",
            )
        )

    if stability > 0.7:
        items.append(
            Interpretation(
                metric="parameter_stability_score",
                message=(
                    f"Parameter stability {stability:.0%} — results are robust to small "
                    "parameter perturbations."
                ),
                verdict="good",
            )
        )
    elif stability > 0.4:
        items.append(
            Interpretation(
                metric="parameter_stability_score",
                message=(
                    f"Parameter stability {stability:.0%} — moderate sensitivity to parameter "
                    "choice; some fragility."
                ),
                verdict="warning",
            )
        )
    else:
        items.append(
            Interpretation(
                metric="parameter_stability_score",
                message=(
                    f"Parameter stability {stability:.0%} — small parameter changes flip the "
                    "result; high model fragility."
                ),
                verdict="bad",
            )
        )

    return items


class ValidationEngine:
    """Runs the full validation suite over a strategy's config grid (ADR-008).

    Notes:
        Backtests every configuration, builds the (T, N) returns matrix, and reuses it three
        ways: PBO over all combinatorial IS/OOS splits, a multiple-testing haircut on the best
        config's Sharpe, and (ADR-038) a walk-forward evaluation that re-selects on each expanding
        train block and scores on the block that follows. Purged CV measures intentionally
        noncausal fold reselection with its own paired control (ADR-039/078).
        Produces the ValidationReport — the MVP deliverable. A strategy is
        only "promising" if it survives (low PBO, positive deflated Sharpe).
    """

    def __init__(
        self,
        backtest_engine: BacktestEngine | None = None,
        pbo_splits: int = 10,
        walk_forward_count: int = 5,
        purged_folds: int = 5,
        embargo: int = 2,
    ) -> None:
        self._engine = backtest_engine or BacktestEngine()
        self._pbo_splits = pbo_splits
        self._walk_forward_count = walk_forward_count
        self._purged_folds = purged_folds
        self._embargo = embargo

    def validate(
        self, strategy_name: str, configs: list[BaseStrategy], data: pd.DataFrame
    ) -> ValidationReport:
        report, _, _ = self.validate_with_candidates(strategy_name, configs, data)
        return report

    def validate_with_candidates(
        self, strategy_name: str, configs: list[BaseStrategy], data: pd.DataFrame
    ) -> tuple[ValidationReport, list[float], list[pd.Series]]:
        """Return this validation's ordered in-sample inputs to its caller only.

        No cache, persistence or reuse across families, frames or calls.
        """
        if len(configs) < 2:
            raise ValueError("need >= 2 configurations to estimate overfitting")

        returns_columns = []
        returns_series: list[pd.Series] = []
        sharpes = []
        for strategy in configs:
            result = self._engine.run_strategy(data, strategy)
            returns_columns.append(result.returns.to_numpy())
            returns_series.append(result.returns)
            sharpes.append(result.metrics.sharpe)

        performance = np.column_stack(returns_columns)
        pbo = probability_of_backtest_overfitting(performance, self._pbo_splits)

        best = int(np.argmax(sharpes))
        observed_sharpe = float(sharpes[best])
        sr_std = max(float(np.std(sharpes, ddof=1)), 1e-6)
        deflated = deflated_sharpe(observed_sharpe, n_trials=len(configs), sr_std=sr_std)
        stability = parameter_stability(sharpes).stability_score

        # ADR-012: regime breakdown for the BEST config — the same config whose
        # Sharpe drives observed_sharpe / deflated_sharpe above.
        regime_breakdown = self._regime_breakdown(returns_series[best], data)

        n_obs = len(data)
        wf_splits = walk_forward_splits(n_obs, self._walk_forward_count)
        # ADR-068: hold the same series across the same test blocks. Without it the OOS Sharpe
        # reads as skill when on a structure-free series it comes out at the underlying's drift.
        hold_returns = data["close"].pct_change().fillna(0.0).to_numpy(dtype=np.float64)
        walk_forward = walk_forward_evaluate(performance, wf_splits, benchmark=hold_returns)

        # ADR-039: purge by the grid's longest lookback, not a fixed 2 bars — an embargo shorter
        # than the rolling window leaves the boundary contaminated, which is what it exists to stop.
        embargo = lookback_embargo(configs, floor=self._embargo)
        cv_splits = purged_kfold_splits(n_obs, self._purged_folds, embargo)
        try:
            purged_cv = purged_cv_evaluate(
                performance, cv_splits, embargo=embargo, benchmark=hold_returns
            )
        except NoUsablePurgedFoldsError:
            # Too few bars to hold a fold AND an honest embargo. Reporting nothing is the correct
            # answer: shrinking the embargo to fit would produce a leaky number labelled "purged".
            purged_cv = None

        flags: list[str] = []
        if n_obs < _SHORT_SAMPLE:
            flags.append(f"short sample (<{_SHORT_SAMPLE} bars): low statistical confidence")
        if pbo >= 0.5:
            flags.append("high overfitting risk (PBO >= 0.5)")
        if purged_cv is None:
            flags.append(
                f"purged CV not measured: {n_obs} bars cannot hold {self._purged_folds} folds "
                f"plus a {embargo}-bar embargo"
            )

        report = ValidationReport(
            strategy_name=strategy_name,
            observed_sharpe=observed_sharpe,
            deflated_sharpe=deflated,
            pbo=pbo,
            parameter_stability_score=stability,
            n_walk_forward_splits=len(wf_splits),
            # ADR-159: report the folds that produced evidence, not the requested geometry.
            # A fold purged away cannot honestly remain in the diagnostic headline.
            n_purged_folds=purged_cv.n_folds if purged_cv is not None else 0,
            flags=flags,
            interpretations=_interpret(pbo, deflated, stability),
            regime_breakdown=regime_breakdown,
            walk_forward=walk_forward,
            purged_cv=purged_cv,
        )
        return report, sharpes, returns_series

    @staticmethod
    def _regime_breakdown(
        best_returns: pd.Series, data: pd.DataFrame
    ) -> dict[str, RegimeBreakdownEntry]:
        """Bucket the best config's bars into bull/bear regimes (ADR-012).

        Notes:
            Uses the canonical 'close' column for the market series — every PriceBar
            row in the validation data has it (strategies need it to backtest). Defaults
            to ``analyze_regimes``'s 20-bar trailing window.
        """
        raw = analyze_regimes(best_returns, data["close"])
        return {
            label: RegimeBreakdownEntry(
                n_bars=metrics.n_bars,
                total_return=metrics.total_return,
                sharpe=metrics.sharpe,
            )
            for label, metrics in raw.items()
        }
