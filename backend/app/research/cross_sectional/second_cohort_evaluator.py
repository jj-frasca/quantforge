"""Final-window evaluator for the sealed ADR-442 cohort (implementation ADR-444).

Importing or testing this module makes no network call; only the CLI builds a vendor, inside the
window. Synthetic runs refuse the registered root. Pure helpers are imported from the hash-pinned
ADR-418 module, which is never edited.
"""

import gzip
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from decimal import Decimal
from importlib.metadata import distributions, version
from pathlib import Path
from typing import Any

import pandas as pd

from app.data.models import PriceBar
from app.data.quality.engine import DataQualityEngine, QualityConfig
from app.data.sources.retry import RetryPolicy
from app.research.cross_sectional.prospective_portfolio import (
    POLICY_PATHS,
    _decimal_policy,
    exact_funded_screen,
    session_prices,
    sync_directory,
    write_json,
)
from app.research.cross_sectional.published_portfolio import funded_hold
from app.research.dataset import ResearchDataset
from app.research.frames import bars_to_frame

COHORT_GZIP_SHA = "7116e9e4c932e959699cccd2c79a3ee41d6214b73b661772d7a55d4c0735bbc1"
COHORT_SHA = "663ee36f1817af5e02d5bb0047dc6e8ffbbf582936caf8e7b891a6478146a26d"
POLICY_MANIFEST_SHA = "baf99d2f872c1fbe717be7abe24f9788003adb5b55ab7710cd373588af31b3b8"
EVIDENCE = "docs/evidence/ADR-442"
PROTOCOL = "docs/adr/ADR-442-seal-second-prospective-quality-value-portfolio.md"
ROOT = Path("/tmp/qf-adr442-prospective-20261214-20270317")
WINDOW_START = datetime(2027, 3, 18, tzinfo=UTC)
WINDOW_END = datetime(2027, 3, 19, tzinfo=UTC)
REQUEST_START = datetime(2026, 12, 14, tzinfo=UTC)
REQUEST_END = WINDOW_START
COST_RATE = 0.001
PACE_SECONDS = 2.0  # pause between requests, not a retry (ADR-444 amendment 1)
SEAL_COMMIT = "9ccb8085408ccb13ee89756b24f027a9d62aa5df"

Provider = Callable[[str, datetime, datetime], list[PriceBar]]
Clock = Callable[[], datetime]


def read_bytes(path: Path) -> bytes:
    return path.read_bytes()


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def check_window(now: datetime) -> datetime:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("evaluation clock must be aware")
    now = now.astimezone(UTC)
    if now < WINDOW_START:
        raise ValueError("before final evaluation window")
    if now >= WINDOW_END:
        raise ValueError("EXPIRED final evaluation window")
    return now


def _commit_receipt(root: Path, result: dict[str, Any]) -> dict[str, Any]:
    """Durable metadata only; observed writer failures never return COMPLETE.

    Best-effort invalidation cannot prove durability. If cleanup also fails,
    retained forensic JSON does not authorize the known-failed attempt.
    """
    path = root / "result.json"
    try:
        write_json(path, result)
    except BaseException as error:
        if not isinstance(error, FileExistsError):
            try:
                path.unlink(missing_ok=True)
                sync_directory(root)
            except BaseException as cleanup:
                error.add_note(f"Receipt invalidation failed: {type(cleanup).__name__}: {cleanup}")
        raise
    return result


def _publish_candidate(root: Path, candidate: dict[str, Any], *, clock: Clock) -> dict[str, Any]:
    """Finish all economic durability before one final completion-decision sample."""
    digest = write_json(root / "candidate.json", candidate)
    observed = clock()
    common = {
        key: candidate[key]
        for key in ("protocol", "synthetic", "cohort_sha256", "start_sha256", "source_hashes")
    }
    common.update(candidate_sha256=digest, gate_status="NOT MEASURED")
    try:
        decision = check_window(observed)
    except ValueError:
        return _commit_receipt(
            root,
            {
                **common,
                "status": "INCOMPLETE",
                "reason": "economic candidate completed outside evaluation window",
                "decision_observed_at": observed.isoformat(),
            },
        )
    # This observation is BEFORE the small receipt write, not a claim about its
    # eventual fsync time. No financial computation or serialization follows.
    metadata_observed = clock()
    if metadata_observed.tzinfo is None or metadata_observed.utcoffset() is None:
        raise ValueError("metadata observation clock must be aware")
    return _commit_receipt(
        root,
        {
            **common,
            "status": "COMPLETE",
            "decision_at": decision.isoformat(),
            "metadata_write_observed_at": metadata_observed.astimezone(UTC).isoformat(),
            "metadata_observation_basis": "before metadata write; not its fsync completion time",
        },
    )


def _read_object(path: Path) -> tuple[bytes, dict[str, Any]]:
    try:
        raw = read_bytes(path)
        value = json.loads(raw)
    except (OSError, ValueError) as error:
        raise ValueError(f"missing or corrupt completion evidence: {path.name}") from error
    if not isinstance(value, dict):
        raise ValueError(f"completion evidence must be an object: {path.name}")
    return raw, value


def _completion_evidence(root: Path) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Check structure/bindings, not past fsync success or unknown writer errors."""
    _, receipt = _read_object(root / "result.json")
    start_raw, start = _read_object(root / "START.json")
    allowed_metadata = {
        "protocol",
        "status",
        "synthetic",
        "cohort_sha256",
        "start_sha256",
        "source_hashes",
        "gate_status",
        "candidate_sha256",
        "decision_at",
        "decision_observed_at",
        "metadata_write_observed_at",
        "metadata_observation_basis",
        "reason",
        "failed_symbol",
        "error",
    }
    if set(receipt) - allowed_metadata:
        raise ValueError("completion receipt must contain metadata only")
    if (
        not isinstance(receipt.get("status"), str)
        or receipt.get("status") not in {"COMPLETE", "INCOMPLETE", "UNEVALUABLE"}
        or receipt.get("protocol") != "ADR-442/444"
        or start.get("protocol") != receipt["protocol"]
        or receipt.get("cohort_sha256") != COHORT_SHA
        or start.get("cohort_sha256") != COHORT_SHA
        or receipt.get("start_sha256") != sha(start_raw)
        or not isinstance(receipt.get("synthetic"), bool)
        or start.get("synthetic") is not receipt["synthetic"]
    ):
        raise ValueError("completion receipt/START identity mismatch")
    if receipt["status"] != "COMPLETE":
        return receipt, None
    raw, candidate = _read_object(root / "candidate.json")
    if sha(raw) != receipt.get("candidate_sha256"):
        raise ValueError("candidate hash mismatch")
    if candidate.get("authority") != "UNCOMMITTED_ECONOMIC_CANDIDATE" or any(
        candidate.get(key) != receipt.get(key)
        for key in ("protocol", "synthetic", "cohort_sha256", "start_sha256", "source_hashes")
    ):
        raise ValueError("candidate/receipt identity mismatch")
    try:
        check_window(datetime.fromisoformat(receipt["decision_at"]))
        observation = datetime.fromisoformat(receipt["metadata_write_observed_at"])
        if observation.tzinfo is None or observation.utcoffset() is None:
            raise ValueError("metadata observation must be aware")
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("invalid completion decision timestamp") from error
    return receipt, candidate


def read_result(root: Path) -> dict[str, Any]:
    """Read a structurally bound receipt; never promote an uncommitted candidate.

    JSON cannot prove past fsync success. A known failed writer attempt remains
    INCOMPLETE even if failed cleanup leaves structurally acceptable forensic bytes.
    """
    return _completion_evidence(root)[0]


def completed_candidate(root: Path) -> dict[str, Any]:
    """Expose economics only with a matching structurally valid COMPLETE receipt."""
    receipt, candidate = _completion_evidence(root)
    if receipt["status"] != "COMPLETE" or candidate is None:
        raise ValueError("no committed economic candidate")
    return candidate


@dataclass(frozen=True)
class PreparedStudy:
    cohort_json: bytes
    identity: dict[str, Any]

    @property
    def cohort(self) -> dict[str, Any]:
        if sha(self.cohort_json) != COHORT_SHA:
            raise ValueError("cohort hash mismatch")
        result: dict[str, Any] = json.loads(self.cohort_json)
        return result


def _defaults() -> tuple[dict[str, Any], dict[str, Any]]:
    quality = asdict(QualityConfig())
    quality = {k: str(v) if hasattr(v, "as_tuple") else v for k, v in quality.items()}
    if quality != {
        "price_anomaly_pct": "0.20",
        "stale_max_repeats": 5,
        "adj_factor_low": "0.5",
        "adj_factor_high": "2.0",
        "corporate_action_pct": "0.50",
        "flag_survivorship": True,
        "min_bars": 2,
    }:
        raise ValueError("default quality policy mismatch")
    retry = asdict(RetryPolicy())
    if retry != {"attempts": 1, "base_delay": 1.0, "max_delay": 60.0, "min_interval": 0.0}:
        raise ValueError("default retry policy mismatch")
    return quality, retry


def prepare(repo: Path) -> PreparedStudy:
    """Verify the sealed cohort, frozen protocol and source policy, without building a vendor."""
    decimal_policy = _decimal_policy()
    compressed = read_bytes(repo / EVIDENCE / "cohort.json.gz")
    if sha(compressed) != COHORT_GZIP_SHA:
        raise ValueError("cohort compressed hash mismatch")
    raw = gzip.decompress(compressed)
    cohort = PreparedStudy(raw, {}).cohort
    if sha(read_bytes(repo / PROTOCOL)) != cohort["protocol_sha256"]:
        raise ValueError("frozen ADR-442 protocol hash mismatch")
    manifest_raw = read_bytes(repo / EVIDENCE / "policy-manifest.json")
    if sha(manifest_raw) != POLICY_MANIFEST_SHA:
        raise ValueError("policy manifest hash mismatch")
    manifest = json.loads(manifest_raw)
    policy: dict[str, str] = manifest["paths"]
    if manifest["seal_commit"] != SEAL_COMMIT or set(policy) != {
        f"backend/{p}" for p in POLICY_PATHS
    }:
        raise ValueError("policy manifest does not cover the ADR-418 policy paths at the seal")
    for name, expected in policy.items():
        if sha(read_bytes(repo / name)) != expected:
            raise ValueError(f"source policy hash mismatch: {name}")
    quality, retry = _defaults()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    if os.environ.get("GITHUB_SHA", revision) != revision:
        raise ValueError("environment Git identity does not match actual HEAD")
    code_paths = [
        *sorted((repo / "backend/app").rglob("*.py")),
        repo / "backend/scripts/second_cohort_study.py",
        repo / "backend/tests/unit/test_second_cohort_evaluator.py",
        repo / "docs/adr/ADR-444-implement-second-prospective-cohort-evaluator.md",
    ]
    identity = {
        "cohort_sha256": COHORT_SHA,
        "cohort_gzip_sha256": COHORT_GZIP_SHA,
        "policy_manifest_sha256": POLICY_MANIFEST_SHA,
        "policy_sha256": policy,
        "actual_application_sha256": {
            str(path.relative_to(repo)): sha(read_bytes(path)) for path in code_paths
        },
        "git_revision": revision,
        "lock_sha256": sha(read_bytes(repo / "backend/uv.lock")),
        "python": sys.version,
        "platform": platform.platform(),
        "adapter_version": f"yfinance-{version('yfinance')}",
        "installed_distributions": sorted((d.metadata["Name"], d.version) for d in distributions()),
        "decimal": decimal_policy,
        "default_quality": quality,
        "default_retry": retry,
    }
    return PreparedStudy(raw, identity)


def evaluate_synthetic(
    prepared: PreparedStudy, root: Path, *, provider_factory: Callable[[], Provider], clock: Clock
) -> dict[str, Any]:
    """Exercise the full sealed geometry with fake sources and temporary roots only."""
    candidates = (Path(os.path.abspath(root)), root.resolve())
    protected = (Path(os.path.abspath(ROOT)), ROOT.resolve())
    if any(c == r or r in c.parents for c in candidates for r in protected):
        raise ValueError("synthetic API forbids the registered root, descendants and aliases")
    return evaluate(
        prepared,
        root,
        provider_factory=provider_factory,
        clock=clock,
        synthetic=True,
        sleep=lambda seconds: None,
    )


def evaluate(
    prepared: PreparedStudy,
    root: Path,
    *,
    provider_factory: Callable[[], Provider],
    clock: Clock,
    synthetic: bool = False,
    sleep: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    started = check_window(clock())
    cohort = prepared.cohort
    if not synthetic and root != ROOT:
        raise ValueError("production root is fixed")
    root.mkdir()
    sync_directory(root.parent)
    start_sha = write_json(
        root / "START.json",
        {
            "protocol": "ADR-442/444",
            "synthetic": synthetic,
            "started_at": started.isoformat(),
            "cohort_sha256": COHORT_SHA,
            "identity": prepared.identity,
        },
    )
    hashes: dict[str, str] = {}
    columns: dict[str, pd.Series] = {}
    endpoints: dict[str, tuple[Decimal, Decimal]] = {}

    def terminal(status: str, **details: Any) -> dict[str, Any]:
        result: dict[str, Any] = json.loads(
            json.dumps(
                {
                    "protocol": "ADR-442/444",
                    "status": status,
                    "synthetic": synthetic,
                    "cohort_sha256": COHORT_SHA,
                    "start_sha256": start_sha,
                    "source_hashes": hashes,
                    "gate_status": "NOT MEASURED",
                    **details,
                },
                allow_nan=False,
            )
        )
        return _commit_receipt(root, result)

    def expired() -> bool:
        try:
            check_window(clock())
        except ValueError:
            return True
        return False

    if expired():
        return terminal("INCOMPLETE", reason="evaluation window ended during START")
    provider = provider_factory()
    labels = cohort["geometry"]["labels"]
    for ordinal, symbol in enumerate([*cohort["selection"]["eligible"], "SPY"]):
        if ordinal:
            sleep(PACE_SECONDS)
        if expired():
            return terminal("INCOMPLETE", reason="evaluation window ended before next request")
        write_json(
            root / f"attempt-{ordinal:04d}.json",
            {"symbol": symbol, "start": REQUEST_START.isoformat(), "end": REQUEST_END.isoformat()},
        )
        if expired():
            return terminal("INCOMPLETE", reason="evaluation window ended during attempt marker")
        try:
            bars = provider(symbol, REQUEST_START, REQUEST_END)
        except (ValueError, OSError, KeyError) as exc:
            status = "INCOMPLETE" if expired() else "UNEVALUABLE"
            return terminal(status, failed_symbol=symbol, error=f"{type(exc).__name__}: {exc}")
        hashes[symbol] = write_json(
            root / f"source-{ordinal:04d}.json", [bar.model_dump(mode="json") for bar in bars]
        )
        report = DataQualityEngine().check(
            bars,
            symbol,
            expected_source="yfinance",
            expected_start=REQUEST_START,
            expected_end=REQUEST_END,
        )
        write_json(root / f"quality-{ordinal:04d}.json", report.model_dump(mode="json"))
        if expired():
            return terminal(
                "INCOMPLETE", failed_symbol=symbol, reason="request returned outside window"
            )
        if not report.passed:
            return terminal("UNEVALUABLE", failed_symbol=symbol, error="source quality failed")
        try:
            dataset = ResearchDataset(
                frame=bars_to_frame(bars),
                quality_report=report,
                source="yfinance",
                adapter_version="synthetic"
                if synthetic
                else str(prepared.identity["adapter_version"]),
                start=REQUEST_START,
                end=REQUEST_END,
                git_commit_hash=prepared.identity["git_revision"],
            )
        except ValueError as exc:
            return terminal(
                "UNEVALUABLE", failed_symbol=symbol, error=f"{type(exc).__name__}: {exc}"
            )
        write_json(
            root / f"evidence-{ordinal:04d}.json", dataset.evidence().model_dump(mode="json")
        )
        try:
            columns[symbol] = session_prices(bars, labels)
        except ValueError as exc:
            return terminal(
                "UNEVALUABLE", failed_symbol=symbol, error=f"{type(exc).__name__}: {exc}"
            )
        endpoints[symbol] = (bars[0].close, bars[-1].close)
    if expired():
        return terminal("INCOMPLETE", reason="evaluation window ended before accounts")
    prices = pd.DataFrame(columns)
    selected, eligible = cohort["selection"]["selected"], cohort["selection"]["eligible"]
    accounts = {
        "top_quintile": funded_hold(prices[selected], cost_rate=COST_RATE),
        "eligible_equalweight": funded_hold(prices[eligible], cost_rate=COST_RATE),
        "SPY": funded_hold(prices[["SPY"]], cost_rate=COST_RATE),
    }
    screen = exact_funded_screen(endpoints, selected, eligible)
    entry_turnover = 1 / (1 + COST_RATE)
    cost_breakdown = {
        name: {
            "entry_turnover": entry_turnover,
            "exit_turnover": account.turnover - entry_turnover,
            "entry_fee": COST_RATE * entry_turnover,
            "exit_fee": COST_RATE * (account.turnover - entry_turnover),
        }
        for name, account in accounts.items()
    }
    if expired():
        return terminal("INCOMPLETE", reason="evaluation window ended during accounts")
    candidate = dict(
        authority="UNCOMMITTED_ECONOMIC_CANDIDATE",
        protocol="ADR-442/444",
        synthetic=synthetic,
        cohort_sha256=COHORT_SHA,
        start_sha256=start_sha,
        source_hashes=hashes,
        gate_status="NOT MEASURED",
        accounts={name: asdict(account) for name, account in accounts.items()},
        cost_breakdown=cost_breakdown,
        **screen,
        cash_return=0.0,
        sessions=len(labels),
        exposure={"after_entry": 1.0, "after_liquidation": 0.0},
        inference="Single economic screen only; no inferential alpha or financial graduation",
    )
    return _publish_candidate(root, candidate, clock=clock)
