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

import hashlib
import math
import os
import sys
from collections import Counter
from contextlib import suppress
from datetime import UTC, datetime
from functools import cache
from pathlib import Path
from types import CodeType, TracebackType

from pydantic import ValidationError

from app.data.fundamentals import FundamentalCriteria, FundamentalSnapshot
from app.data.models import PriceBar
from app.data.normalizers import ohlcv
from app.data.normalizers.ohlcv import OHLCVNormalizer, RawBar
from app.data.sources.edgar import SecEdgarFundamentalsSource
from app.data.sources.retry import CLOUD
from app.data.sources.yfinance import YFinanceAdapter
from app.data.sources.yfinance_pending_close import PendingCloseYFinanceAdapter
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
USER_AGENT = "QuantForge-research-bot"
MIN_YIELD = 0.25


# This mapping describes call sites in one reviewed source version. Bind it to
# both the file digest and the loaded code before interpreting traceback lines.
_NORMALIZER_SHA256 = "bd6784bb58cc66360e967ba6936142a4f681e9af3f8674a960c64e99bec04216"


@cache
def _verified_codes() -> tuple[CodeType, CodeType] | None:
    path = Path(ohlcv.__file__)
    source = path.read_bytes()
    if hashlib.sha256(source).hexdigest() != _NORMALIZER_SHA256:
        return None
    module = compile(source, str(path), "exec", dont_inherit=True)

    def child(code: CodeType, name: str) -> CodeType:
        return next(c for c in code.co_consts if isinstance(c, CodeType) and c.co_name == name)

    normalize = OHLCVNormalizer.normalize.__code__
    scaled = ohlcv._scaled.__code__
    if normalize == child(child(module, "OHLCVNormalizer"), "normalize") and scaled == child(
        module, "_scaled"
    ):
        return normalize, scaled
    return None


def _row_detail(tb: TracebackType) -> tuple[str, list[str]]:
    codes = _verified_codes()
    if codes is None or tb.tb_frame.f_code is not codes[0]:
        return "unknown", []
    inner = tb.tb_next
    if (
        inner is not None
        and inner.tb_frame.f_code is codes[1]
        and inner.tb_lineno == 34
        and inner.tb_next is None
    ):
        operation = "scale_quantize" if tb.tb_lineno in (52, 57, 58) else "unknown"
    elif inner is None:
        operation = {
            50: "close_guard",
            51: "adjustment_factor",
            53: "adjusted_close_quantize",
            57: "high_comparison",
            58: "low_comparison",
        }.get(tb.tb_lineno, "unknown")
    else:
        operation = "bar_construction" if tb.tb_lineno == 60 else "unknown"

    row = tb.tb_frame.f_locals.get("row")
    if operation == "unknown" or type(row) is not RawBar:
        return operation, []
    values = vars(row)
    if type(values) is not dict or not all(type(key) is str for key in values):
        return operation, []
    fields = []
    for name in ("open", "high", "low", "close", "adj_close", "volume"):
        value = values.get(name)
        if type(value) is int:
            kind = "finite"
        elif type(value) is float:
            kind = "finite" if math.isfinite(value) else "nonfinite"
        else:
            kind = "unknown"
        fields.append(f"{name}/{kind}")
    return operation, fields


class DiscoveryPriceAdapter(PendingCloseYFinanceAdapter):
    def __init__(self) -> None:
        super().__init__(retry=CLOUD)
        self.operations: Counter[str] = Counter()
        self.row_fields: Counter[str] = Counter()
        self.failures: Counter[tuple[str, str]] = Counter()

    def _fetch_once(self, symbol: str, start: datetime, end: datetime) -> list[PriceBar]:
        try:
            return super()._fetch_once(symbol, start, end)
        except Exception as exc:
            # Observation must never replace the adapter's original exception.
            with suppress(Exception):
                self._record_failure(exc)
            raise

    def _record_failure(self, exc: Exception) -> None:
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
        current = observed.__traceback__
        while current is not None:
            frame = current.tb_frame
            if frame.f_code is YFinanceAdapter._download_yf.__code__:
                stage = "source_or_decode"
                break
            if frame.f_code is OHLCVNormalizer.normalize.__code__:
                stage = "normalize"
                break
            current = current.tb_next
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
        if stage == "normalize" and current is not None:
            operation = "unknown"
            fields: list[str] = []
            with suppress(Exception):
                operation, fields = _row_detail(current)
            self.operations[operation] += 1
            self.row_fields.update(fields)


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
    fundamental_invocations: Counter[str] = Counter()
    fundamental_unavailable: set[str] = set()

    def dataset_provider(symbol: str) -> ResearchDataset:
        return fetch_research_dataset(
            adapter,
            symbol,
            SEARCH_HISTORY_START,
            now,
            git_commit_hash=git_commit_hash,
        )

    def fundamentals_provider(symbol: str) -> FundamentalSnapshot | None:
        fundamental_invocations[symbol] += 1
        try:
            return edgar.fetch(symbol)
        except ValidationError:
            raise
        except OSError:
            fundamental_unavailable.add(symbol)
            return None
        except ValueError:
            return None  # Missing identity/decoding is unknown, not proven inapplicability.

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
        reuse_validation=os.environ.get("DISCOVERY_REUSE_VALIDATION") == "1",
        rationale=f"daily discovery shard {shard_index}/{n_shards}",
    )
    graduates = [e for e in result.experiments if e.graduate is not None]
    # ADR-465: terminal evidence for ONE shell invocation, not pooled retry attempts.
    # Only returned experiments can attest a screening verdict. A later search or
    # manifest failure leaves a reached symbol unknown even if a snapshot existed.
    screens = {e.symbol: e.fundamental_screen for e in result.experiments}
    coverage = dict.fromkeys(
        (
            "screened_pass",
            "screened_fail",
            "independently_verified_inapplicable",
            "unavailable",
            "unknown",
            "not_reached",
        ),
        0,
    )
    for symbol in set(symbols):
        screen = screens.get(symbol)
        if screen is not None:
            status = "screened_pass" if screen.passed else "screened_fail"
        elif symbol in fundamental_unavailable:
            status = "unavailable"
        else:
            status = "unknown" if symbol in fundamental_invocations else "not_reached"
        coverage[status] += 1
    totals = {
        "requested_unique": len(set(symbols)),
        "provider_invocations": sum(fundamental_invocations.values()),
        "returned_experiments": len(result.experiments),
        **coverage,
    }
    print("Fundamentals coverage: " + ", ".join(f"{key}={n}" for key, n in totals.items()))
    print(
        f"shard {shard_index}: {len(result.experiments)} experiments, {len(graduates)} graduate rows, "
        f"{len(result.errors)} error(s), yield {result.yield_rate:.0%} -> {out_pool}"
    )
    if adapter.pending_symbols:
        print(
            f"Newest close not yet published, row dropped: {len(adapter.pending_symbols)} symbol(s)"
        )
    if adapter.unfinished_symbols:
        print(f"Session still open, row dropped: {len(adapter.unfinished_symbols)} symbol(s)")
    if result.yield_rate < MIN_YIELD:
        if adapter.operations:
            operations = ", ".join(f"{k}={v}" for k, v in sorted(adapter.operations.items()))
            fields = ", ".join(f"{k}={v}" for k, v in sorted(adapter.row_fields.items()))
            print(
                f"Normalization operations: {operations}; row field classes: {fields or 'none'}",
                file=sys.stderr,
            )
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
