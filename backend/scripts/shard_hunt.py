"""One shard of the daily discovery matrix (ADR-026).

Usage: PYTHONPATH=. uv run python scripts/shard_hunt.py SHARD_INDEX N_SHARDS UNIVERSE_FILE OUT_POOL

Hunts shard `SHARD_INDEX` of `N_SHARDS` (a deterministic round-robin slice of UNIVERSE_FILE) with
the FULL current strategy catalog on max-history daily data, and writes THIS shard's experiments to
OUT_POOL (its own file — no shared-pool write race). The consolidation job merges every shard's
OUT_POOL into the research pool; paper-forward reconciles promotions from the committed pool on its
next run (ADR-152). The committed pool at data/research_pool/ is read as a prior for the lifetime
trial count (ADR-062), never written here. Local-only / cloud matrix (live network); never in CI.

DATA SOURCE: forces YFinanceAdapter (the search window starts 1990-01-01 per ADR-063 and
MinTRL needs every year of it; Alpaca IEX is far too short — ADR-015).

VENDOR THROTTLING (ADR-031): Yahoo rate-limits the shared GitHub-runner egress IPs at the yfinance
session bootstrap, so one hot minute can wipe out a whole shard. The adapter retries with jittered
backoff and paces its fetches, and this script EXITS NON-ZERO when the shard's yield falls below
MIN_YIELD — a green-but-empty run is worse than a red one.
"""

import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from traceback import walk_tb

from pydantic import ValidationError

from app.data.fundamentals import FundamentalCriteria, FundamentalSnapshot
from app.data.models import PriceBar
from app.data.normalizers.ohlcv import OHLCVNormalizer
from app.data.sources.edgar import SecEdgarFundamentalsSource
from app.data.sources.retry import CLOUD
from app.data.sources.yfinance import YFinanceAdapter
from app.research.dataset import ResearchDataset, current_git_revision, fetch_research_dataset
from app.research.lab.experiment import (
    JsonFileExperimentStore,
    PartitionedExperimentStore,
    PriorAwareExperimentStore,
)
from app.research.lab.gate import GateConfig
from app.research.lab.history import SEARCH_HISTORY_START
from app.research.lab.sharding import shard_universe
from app.research.lab.universe import run_universe_hunt
from app.research.lab.universe_files import load_universe
from app.research.strategies.catalog import STRATEGY_CATALOG

DATA = Path(__file__).resolve().parents[2] / "data"
POOL = DATA / "research_pool"  # ADR-032 partitions — this shard's READ-ONLY prior (ADR-062)
USER_AGENT = "QuantForge research jjfrasca10@gmail.com"
MIN_YIELD = 0.25


class DiscoveryPriceAdapter(YFinanceAdapter):
    def __init__(self) -> None:
        super().__init__(retry=CLOUD)
        self.failures: Counter[tuple[str, str]] = Counter()

    def _fetch_once(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        try:
            return super()._fetch_once(symbol, start, end)
        except Exception as exc:
            observed: BaseException = exc
            # Unwrap only the shared adapter's own OSError wrapper. Vendor exceptions
            # can have causes of their own that were raised outside the observed stage.
            tb = exc.__traceback__
            while tb is not None and tb.tb_next is not None:
                tb = tb.tb_next
            if (
                type(exc) is OSError
                and exc.__cause__ is not None
                and tb is not None
                and tb.tb_frame.f_code is YFinanceAdapter._fetch_once.__code__
            ):
                observed = exc.__cause__

            stage = "unknown"
            for frame, _ in walk_tb(observed.__traceback__):
                if frame.f_code is YFinanceAdapter._download_yf.__code__:
                    stage = "source_or_decode"
                    break
                if frame.f_code is OHLCVNormalizer.normalize.__code__:
                    stage = "normalize"
                    break
            name = type(observed).__name__
            if name not in {
                "InvalidOperation",
                "OSError",
                "TimeoutError",
                "ConnectionError",
                "ValueError",
                "KeyError",
                "TypeError",
                "OverflowError",
                "ValidationError",
                "YFRateLimitError",
            }:
                name = "OtherError"
            self.failures[stage, name] += 1
            raise


def main() -> None:
    shard_index = int(sys.argv[1])
    n_shards = int(sys.argv[2])
    universe_file = sys.argv[3]
    out_pool = sys.argv[4]

    symbols = shard_universe(load_universe(universe_file), n_shards, shard_index)
    names = [entry.name for entry in STRATEGY_CATALOG]
    adapter = DiscoveryPriceAdapter()
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    # ADR-062: write only this shard's file, but count the trials the committed pool already
    # records for these symbols — otherwise the DSR/MinTRL denominator resets on every run.
    store = PriorAwareExperimentStore(
        writer=JsonFileExperimentStore(Path(out_pool)),
        prior=PartitionedExperimentStore(POOL),
    )
    now = datetime.now(UTC)
    git_commit_hash = current_git_revision()

    def dataset_provider(symbol: str) -> ResearchDataset:
        return fetch_research_dataset(
            adapter,
            symbol,
            SEARCH_HISTORY_START,
            now,
            git_commit_hash=git_commit_hash,
        )

    def fundamentals_provider(symbol: str) -> FundamentalSnapshot | None:
        try:
            return edgar.fetch(symbol)
        except ValidationError:
            raise
        except (ValueError, OSError):
            return None  # ETFs/indices have no 10-K revenue

    print(
        f"Shard {shard_index}/{n_shards}: {len(symbols)} symbols x {len(names)} strategies "
        f"(yfinance max history)...\n"
    )
    result = run_universe_hunt(
        symbols,
        names,
        dataset_provider,
        fundamentals_provider=fundamentals_provider,
        config=GateConfig(),
        fundamental_criteria=FundamentalCriteria(),
        store=store,
        refine=True,
        rationale=f"daily discovery shard {shard_index}/{n_shards}",
    )
    graduates = [e for e in result.experiments if e.graduate is not None]
    print(
        f"shard {shard_index}: {len(result.experiments)} experiments, {len(graduates)} graduate(s), "
        f"{len(result.errors)} error(s), yield {result.yield_rate:.0%} -> {out_pool}"
    )
    if result.yield_rate < MIN_YIELD:
        counts = ", ".join(
            f"{stage}/{name}={count}" for (stage, name), count in sorted(adapter.failures.items())
        )
        print(
            f"FAILED: yield {result.yield_rate:.0%} < {MIN_YIELD:.0%} floor — "
            f"{len(result.errors)}/{len(symbols)} symbols failed. "
            f"Observed price adapter failed attempts: {counts or 'none'}",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
