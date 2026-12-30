import math
from collections.abc import Callable
from dataclasses import dataclass, field

from pydantic import BaseModel, ConfigDict, Field

from app.data.fundamentals import FundamentalCriteria, FundamentalSnapshot
from app.research.backtesting.manifest import ExperimentManifest, compute_parameter_hash
from app.research.dataset import ResearchDataset
from app.research.fundamentals.distress import DistressProvider
from app.research.lab.experiment import Experiment, ExperimentStore, selected_trial
from app.research.lab.gate import GateConfig
from app.research.lab.quality_filter import QualityGateConfig, QualityProvider, screen_quality
from app.research.lab.search import run_search
from app.research.lab.value_filter import ValueGateConfig, ValueProvider, screen_value
from app.research.valuation.intrinsic_value import DcfAssumptions

_TRADING_DAYS = 252

FrameProvider = Callable[[str], ResearchDataset]
FundamentalsProvider = Callable[[str], FundamentalSnapshot | None]


@dataclass(frozen=True)
class UniverseHuntResult:
    experiments: list[Experiment]
    errors: dict[str, str] = field(default_factory=dict)
    # Names skipped by the ADR-023 value pre-screen (symbol -> why). Empty when value is off.
    filtered: dict[str, str] = field(default_factory=dict)

    @property
    def yield_rate(self) -> float:
        """Share of the symbols this run actually FETCHED that produced an experiment (ADR-031).
        `filtered` names were deliberately screened out before any fetch, so they are not misses.
        A collapsed yield means the vendor throttled the run, not that the universe was thin — the
        cloud drivers fail loudly on it rather than reporting a green, empty success."""
        attempted = len(self.experiments) + len(self.errors)
        return 1.0 if attempted == 0 else len(self.experiments) / attempted


class LeaderboardRow(BaseModel):
    model_config = ConfigDict(frozen=True)

    symbol: str
    strategy_name: str
    deflated_sharpe: float
    graduated: bool
    holdout_sharpe: float | None = None
    # ADR-018: does the holdout Sharpe clear the best-of-N-under-the-null bar? A far stronger
    # claim than a per-symbol graduate. None for non-graduates.
    survives_universe_deflation: bool | None = None
    # ADR-023: the cited composite undervaluation score (0-1, cheap = high) recorded at hunt time.
    # None when value was off or the name is unscorable (e.g. an ETF with no 10-K).
    undervaluation_score: float | None = None
    dcf_assumptions: DcfAssumptions | None = Field(default=None, exclude=True)


def expected_max_sharpe_under_null(n_symbols: int, holdout_years: float) -> float:
    """ADR-018's cross-symbol annotation bar: SE·√(2·ln N) at the no-skill null.

    This is a leading-order Gaussian extreme-value scale, not the exact finite-N
    expected maximum or a cutoff calibrated to a specified false-positive probability.
    Lo (2002)'s iid asymptotic annualized SE reduces algebraically to √(1/T_years)
    at true Sharpe zero; that substitution does not make finite-sample Sharpe Gaussian.

    Independence and the marginal Gaussian approximation are model assumptions, not
    guarantees for real equities. Even under idealized iid standard normals, the
    chance that their maximum exceeds √(2·ln N) is positive. Clearing this annotation
    does not prove skill or eliminate selection luck, and it does not certify the
    composite graduation gate's Type-I error. See FINDING-281.

    Reject native NaN/signed-infinite history before shortcuts without float conversion.
    Finite nonpositive history and N<2 retain their zero-bar convention (ADR-344).
    Active results must be finite and positive; native warnings/errors propagate
    without numerical recovery or a finite-result accuracy guarantee (ADR-345)."""
    if holdout_years != holdout_years or holdout_years in (math.inf, -math.inf):
        raise ValueError("holdout_years must be finite")
    if n_symbols < 2 or holdout_years <= 0:
        return 0.0
    se = math.sqrt(1.0 / holdout_years)
    bar = se * math.sqrt(2.0 * math.log(n_symbols))
    if not math.isfinite(bar) or bar <= 0:
        raise ValueError("universe bar must be finite and positive (deflation_bar)")
    return bar


def run_universe_hunt(
    symbols: list[str],
    strategy_names: list[str],
    frame_provider: FrameProvider,
    *,
    fundamentals_provider: FundamentalsProvider | None = None,
    config: GateConfig | None = None,
    fundamental_criteria: FundamentalCriteria | None = None,
    distress_provider: DistressProvider | None = None,
    value_provider: ValueProvider | None = None,
    value_config: ValueGateConfig | None = None,
    quality_provider: QualityProvider | None = None,
    quality_config: QualityGateConfig | None = None,
    store: ExperimentStore | None = None,
    n_per_param: int = 3,
    refine: bool = False,
    refine_span: float = 0.25,
    rationale: str = "",
    reuse_validation: bool = False,
) -> UniverseHuntResult:
    """Hunt across a symbol universe, resiliently. A per-symbol failure (no data, too little
    history, no valid strategies) is recorded in `errors` and skipped; the rest still run. Trial
    counts are per-symbol (via the pool), so a wider universe is more independent shots, not a
    heavier overfitting penalty on any one name.

    Optional value gate (ADR-023, OFF by default so the existing hunt is unchanged): when a
    `value_provider` is given, each candidate's `UndervaluationScore` is recorded on its Experiment;
    when a `value_config` is ALSO given, names that fail the value pre-screen are skipped (recorded
    in `filtered`) and never hunted. Both are injectable so unit tests use fakes (no network).

    Optional quality pre-screen (ADR-029 4b, OFF by default): a `quality_provider` alone is not
    called or recorded; adding a `quality_config` skips names below the business-quality bar before
    downstream frame acquisition/search. Earlier value-provider acquisition may already occur.
    Effective optional configs persist in admission_policy (ADR-375), with hashes derivable from
    those complete snapshots; roster/source/outcome replay remains unmeasured (FINDING-317).
    This is the HONEST way to reduce the ADR-018
    universe-deflation N — testing fewer, better-motivated hypotheses rather than re-describing the
    same ones as non-independent (ADR-033).

    Optional distress veto (ADR-029 3c, OFF by default): when a `distress_provider` is given, a name
    in hard financial distress is blocked from graduation regardless of technicals — a business-
    quality safety rail on top of the ADR-017 fundamentals veto. Injectable for network-free tests.
    """
    experiments: list[Experiment] = []
    errors: dict[str, str] = {}
    filtered: dict[str, str] = {}
    for symbol in symbols:
        try:
            value_score = value_provider(symbol) if value_provider else None
            if value_provider is not None and value_config is not None:
                screen = screen_value(value_score, value_config)
                if not screen.passed:
                    filtered[symbol] = "; ".join(screen.reasons)
                    continue
            if quality_provider is not None and quality_config is not None:
                quality = screen_quality(quality_provider(symbol), quality_config)
                if not quality.passed:
                    filtered[symbol] = "; ".join(quality.reasons)
                    continue
            dataset = frame_provider(symbol)
            if not isinstance(dataset, ResearchDataset):
                raise TypeError("frame_provider must return ResearchDataset for real-data claims")
            frame = dataset.frame
            fundamentals = fundamentals_provider(symbol) if fundamentals_provider else None
            distress = distress_provider(symbol) if distress_provider else None
            prior = store.trials_for_symbol(symbol) if store else 0
            exp = run_search(
                frame,
                symbol,
                strategy_names,
                config=config,
                prior_trials=prior,
                n_per_param=n_per_param,
                refine=refine,
                refine_span=refine_span,
                fundamentals=fundamentals,
                fundamental_criteria=fundamental_criteria,
                distress_screen=distress,
                rationale=rationale,
                reuse_validation=reuse_validation,
            )
            finalist = selected_trial(exp)
            manifest_parameters: dict[str, object] = dict(finalist.parameters)
            manifest = ExperimentManifest(
                experiment_id=exp.experiment_id,
                created_at=exp.created_at,
                git_commit_hash=dataset.git_commit_hash,
                strategy_name=finalist.strategy_name,
                parameter_hash=compute_parameter_hash(manifest_parameters),
                data_source=dataset.source,
                symbol=exp.symbol,
                start_date=dataset.start.date(),
                end_date=dataset.end.date(),
                data_quality_report_id=dataset.quality_report.id,
                adapter_version=dataset.adapter_version,
                validation_config_hash=exp.gate_config.version_hash,
            )
            exp = Experiment.model_validate(
                {
                    **exp.model_dump(),
                    "manifest": manifest,
                    "data_quality_report": dataset.quality_report,
                    "admission_policy": {
                        "value_config": value_config if value_provider is not None else None,
                        "quality_config": quality_config if quality_provider is not None else None,
                    },
                }
            )
            if value_score is not None:
                exp = Experiment.model_validate(
                    {
                        **exp.model_dump(),
                        "undervaluation_score": value_score,
                    }
                )
        except (ValueError, KeyError, OSError, ArithmeticError, TypeError) as exc:
            # A per-symbol failure over unreliable vendor data must never kill the universe hunt.
            # ArithmeticError covers the OHLCV normalizer's decimal.InvalidOperation on a malformed
            # (NaN) bar (the same class of failure that took down the cross-sectional hunt in prod
            # 2026-07-26); TypeError guards other bad-data surprises.
            errors[symbol] = f"{type(exc).__name__}: {exc}"
            continue
        if store is not None:
            store.add(exp)
        experiments.append(exp)
    return UniverseHuntResult(experiments=experiments, errors=errors, filtered=filtered)


def rank_experiments(experiments: list[Experiment]) -> list[LeaderboardRow]:
    """Cross-symbol leaderboard: ONE row per symbol, representing its experiment's selected finalist.
    Graduates rank first, then by that finalist's deflated Sharpe. Repeated symbols collapse to
    their best experiment under that ordering — so the row is
    unique per symbol (no duplicate keys) and the board isn't padded with repeat experiments. Each
    graduate is annotated with whether it survives universe-level deflation (ADR-018), using the
    count of UNIQUE symbols searched as the selection breadth."""
    n_symbols = len({exp.symbol for exp in experiments})
    best_by_symbol: dict[str, LeaderboardRow] = {}
    for exp in experiments:
        if not exp.trials:
            continue
        best = selected_trial(exp)
        survives: bool | None = None
        if exp.graduate is not None:
            holdout_years = exp.graduate.holdout_n_bars / _TRADING_DAYS
            threshold = expected_max_sharpe_under_null(n_symbols, holdout_years)
            survives = exp.graduate.holdout_sharpe > threshold
        row = LeaderboardRow(
            symbol=exp.symbol,
            strategy_name=best.strategy_name,
            deflated_sharpe=best.deflated_sharpe,
            graduated=exp.graduate is not None,
            holdout_sharpe=exp.graduate.holdout_sharpe if exp.graduate else None,
            survives_universe_deflation=survives,
            undervaluation_score=(
                exp.undervaluation_score.score if exp.undervaluation_score else None
            ),
            dcf_assumptions=(
                exp.undervaluation_score.dcf_assumptions
                if exp.undervaluation_score is not None
                else None
            ),
        )
        current = best_by_symbol.get(exp.symbol)
        if current is None or (row.graduated, row.deflated_sharpe) > (
            current.graduated,
            current.deflated_sharpe,
        ):
            best_by_symbol[exp.symbol] = row
    return sorted(
        best_by_symbol.values(), key=lambda r: (r.graduated, r.deflated_sharpe), reverse=True
    )
