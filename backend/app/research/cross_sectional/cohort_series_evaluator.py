"""ADR-450: window evaluator for ADR-448 series cohorts (seal proof, custody, window, completion).

Notes:
    Environment problems (shallow clone, missing origin/master, git errors) raise
    EnvironmentRefusalError before any root exists and may be fixed and rerun inside the window.
    Only a content-proven defect raises SealDefectError, which the CLI records as CANCELLED.
"""

import gzip
import hashlib
import json
import math
import os
import shutil
import subprocess
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from app.data.models import PriceBar
from app.data.quality.engine import DataQualityEngine
from app.research.cross_sectional.cohort_custody import (
    RECEIPT_FIELDS,
    git_blob_sha,
    iso_week,
    load_custody,
)
from app.research.cross_sectional.cohort_series import NY
from app.research.cross_sectional.cohort_series_stats import net_value
from app.research.cross_sectional.cohort_sources import (
    Aligned,
    align,
    choose,
    cohort_unevaluable,
    identity_spread,
)
from app.research.cross_sectional.prospective_portfolio import sync_directory, write_json

EVIDENCE = "docs/evidence/ADR-448"
PROTOCOL = "docs/adr/ADR-448-quarterly-prospective-cohort-series.md"
CUSTODY_MODULE = "backend/app/research/cross_sectional/cohort_custody.py"
ORIGIN = "origin/master"
RULE_DOCS = (
    PROTOCOL,
    "docs/adr/ADR-449-cohort-series-evaluator.md",
    "docs/adr/ADR-450-cohort-series-window-mechanics.md",
)
RULE_MODULES = (
    "backend/app/research/cross_sectional/cohort_series_evaluator.py",
    "backend/app/research/cross_sectional/cohort_sources.py",
    CUSTODY_MODULE,
    "backend/app/research/cross_sectional/cohort_series_stats.py",
)


class EnvironmentRefusalError(RuntimeError):
    """A fixable environment problem; nothing is written and the run may be retried."""


class SealDefectError(ValueError):
    """A content-proven defect in the sealed cohort; the cohort is CANCELLED."""


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _utc(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(UTC)


@dataclass(frozen=True)
class GitRepo:
    root: Path

    def run(self, *args: str) -> str:
        done = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)
        if done.returncode != 0:
            raise EnvironmentRefusalError(f"git {args[0]} failed ({done.returncode})")
        return done.stdout

    def show(self, rev: str, path: str) -> bytes:
        done = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=self.root, capture_output=True)
        if done.returncode != 0:
            raise EnvironmentRefusalError(f"git show {rev}:{path} failed")
        return done.stdout

    def is_ancestor(self, ancestor: str, head: str) -> bool:
        check = ["git", "merge-base", "--is-ancestor", ancestor, head]
        return subprocess.run(check, cwd=self.root, capture_output=True).returncode == 0

    def commits(self, path: str, *, adds: bool = False) -> list[str]:
        args = ["log", "--full-history", "--no-renames", "--format=%H"]
        if adds:
            args.append("--diff-filter=A")
        return self.run(*args, ORIGIN, "--", path).split()

    def committer_time(self, commit: str) -> int:
        return int(self.run("show", "-s", "--format=%ct", commit).strip())

    def blobs(self, path: str) -> set[str]:
        return {self.run("rev-parse", f"{c}:{path}").strip() for c in self.commits(path)}

    def listing(self, directory: str) -> list[str]:
        out = (
            self.run("ls-tree", "--name-only", f"{ORIGIN}:{directory}")
            if self._has(directory)
            else ""
        )
        return sorted(out.split())

    def _has(self, directory: str) -> bool:
        check = ["git", "cat-file", "-e", f"{ORIGIN}:{directory}"]
        return subprocess.run(check, cwd=self.root, capture_output=True).returncode == 0


def check_environment(repo: GitRepo) -> None:
    if repo.run("rev-parse", "--is-shallow-repository").strip() != "false":
        raise EnvironmentRefusalError("shallow repository")
    repo.run("rev-parse", "--verify", "--quiet", f"{ORIGIN}^{{commit}}")


def ci_proof(
    repo: GitRepo,
    commit: str,
    runs: Sequence[Mapping[str, Any]],
    before: datetime,
    *,
    need_success: bool,
) -> dict[str, Any] | None:
    """The earliest push-triggered CI run on ``commit`` or a descendant created before ``before``."""
    for run in sorted(runs, key=lambda r: str(r["createdAt"])):
        if run.get("event") != "push" or _utc(str(run["createdAt"])) >= before:
            continue
        if need_success and run.get("conclusion") != "success":
            continue
        if repo.is_ancestor(commit, str(run["headSha"])):
            return {"databaseId": run.get("databaseId"), "createdAt": run["createdAt"]}
    return None


def find_runs(
    repo: GitRepo,
    commit: str,
    limit: datetime,
    list_runs: Callable[[str], list[dict[str, Any]]],
    *,
    need_success: bool,
) -> list[dict[str, Any]]:
    """Scan push-CI runs in 2-day spans from the commit's day until a proof is found or ``limit``."""
    day = datetime.fromtimestamp(repo.committer_time(commit), UTC).date()
    last = limit.date()
    runs: list[dict[str, Any]] = []
    while day <= last:
        span_end = min(day + timedelta(days=1), last)
        runs.extend(list_runs(f"{day.isoformat()}..{span_end.isoformat()}"))
        if ci_proof(repo, commit, runs, limit, need_success=need_success) is not None:
            break
        day += timedelta(days=2)
    return runs


def check_rule_paths_clean(repo: GitRepo) -> None:
    """Refuse when a rule document or series module differs from HEAD; other paths may be dirty."""
    if repo.run("status", "--porcelain", "--", *RULE_DOCS, *RULE_MODULES).strip():
        raise EnvironmentRefusalError("uncommitted changes in ADR-448/449/450 rule paths")


def cohort_digest(cohort: Mapping[str, Any]) -> str:
    return sha(
        json.dumps(cohort, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    )


def _single_adding_commit(repo: GitRepo, path: str) -> str | None:
    touching = repo.commits(path)
    if len(touching) != 1 or repo.commits(path, adds=True) != touching:
        return None
    return touching[0]


def prove_seal(
    repo: GitRepo, index: int, runs: Sequence[Mapping[str, Any]]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return (cohort, seal record), or raise SealDefectError (ADR-450 §2)."""
    path = f"{EVIDENCE}/cohort-{index}.json.gz"
    commit = _single_adding_commit(repo, path)
    if commit is None:
        raise SealDefectError(f"cohort {index}: artifact is not exactly one adding commit")
    blob = repo.show(commit, path)
    if repo.show("HEAD", path) != blob:
        raise SealDefectError(f"cohort {index}: HEAD bytes differ from the seal commit")
    cohort: dict[str, Any] = json.loads(gzip.decompress(blob))
    if cohort.get("series_index") != index:
        raise SealDefectError(f"cohort {index}: artifact series_index mismatch")
    if sha(repo.show(commit, PROTOCOL)) != cohort.get("protocol_sha256"):
        raise SealDefectError(f"cohort {index}: protocol hash at the seal commit mismatch")
    deadline = _utc(cohort["geometry"]["deadline_utc"])
    proof = ci_proof(repo, commit, runs, deadline, need_success=True)
    if proof is None:
        raise SealDefectError(f"cohort {index}: no successful push CI before the seal deadline")
    record = {
        "seal_commit": commit,
        "committer_time": repo.committer_time(commit),
        "ci_run": proof,
        "artifact_sha256": sha(blob),
    }
    return cohort, record


def window_open(cohort: Mapping[str, Any]) -> datetime:
    return datetime.combine(
        date.fromisoformat(cohort["geometry"]["evaluation_day_utc"]), datetime.min.time(), UTC
    )


def holding_weeks(cohort: Mapping[str, Any]) -> set[str]:
    labels = cohort["geometry"]["labels"]
    day, last = date.fromisoformat(labels[0]) + timedelta(days=1), date.fromisoformat(labels[-1])
    weeks: set[str] = set()
    while day <= last:
        weeks.add(iso_week(datetime.combine(day, datetime.min.time(), UTC).replace(hour=17)))
        day += timedelta(days=1)
    return weeks


@dataclass
class Inventory:
    usable: list[dict[str, Any]] = field(default_factory=list)
    counts: dict[str, int] = field(
        default_factory=lambda: dict.fromkeys(
            ("usable", "late", "corrupt", "missing", "unreceipted", "aborted"), 0
        )
    )


def _receipt_class(
    repo: GitRepo,
    path: str,
    receipt: Mapping[str, Any],
    *,
    index: int,
    week: str,
    weeks: set[str],
    module_blobs: set[str],
    runs: Sequence[Mapping[str, Any]],
    opens: datetime,
) -> str:
    commit = _single_adding_commit(repo, path)
    if commit is None or set(receipt) != RECEIPT_FIELDS:
        return "corrupt"
    if receipt["cohort_index"] != index or receipt["week"] != week or week not in weeks:
        return "corrupt"
    if receipt["module_blob"] not in module_blobs:
        return "corrupt"
    proof = ci_proof(repo, commit, runs, opens, need_success=False)
    if proof is None or _utc(str(receipt["fetched_at_utc"])) >= _utc(str(proof["createdAt"])):
        return "late"
    return "usable"


def custody_inventory(
    repo: GitRepo,
    cohort: Mapping[str, Any],
    runs: Sequence[Mapping[str, Any]],
    store_root: Path,
) -> Inventory:
    """Classify every custody receipt and store file; hashes only, never decompresses."""
    index = int(cohort["series_index"])
    directory = f"{EVIDENCE}/custody/cohort-{index}"
    store = store_root / f"cohort-{index}"
    weeks, opens = holding_weeks(cohort), window_open(cohort)
    module_blobs = repo.blobs(CUSTODY_MODULE)
    inventory = Inventory()
    receipted: set[str] = set()
    for name in repo.listing(directory):
        if not name.endswith(".json"):
            continue
        week = name.removesuffix(".json")
        receipted.add(week)
        path = f"{directory}/{name}"
        try:
            receipt = json.loads(repo.show(ORIGIN, path))
        except ValueError:
            inventory.counts["corrupt"] += 1
            continue
        kind = _receipt_class(
            repo,
            path,
            receipt,
            index=index,
            week=week,
            weeks=weeks,
            module_blobs=module_blobs,
            runs=runs,
            opens=opens,
        )
        if kind == "usable":
            data_path = store / f"{week}.json.gz"
            try:
                digest = sha(data_path.read_bytes())
            except OSError:
                kind = "missing"
            else:
                if digest != receipt["sha256"]:
                    kind = "corrupt"
        inventory.counts[kind] += 1
        if kind == "usable":
            inventory.usable.append(
                {"week": week, "path": str(store / f"{week}.json.gz"), "sha256": receipt["sha256"]}
            )
    if store.is_dir():
        for item in sorted(store.iterdir()):
            if (
                item.name.endswith(".json.gz")
                and item.name.removesuffix(".json.gz") not in receipted
            ):
                inventory.counts["unreceipted"] += 1
            elif (
                item.name.startswith("week-")
                and item.name.endswith(".lock")
                and item.name.removeprefix("week-").removesuffix(".lock") not in receipted
            ):
                inventory.counts["aborted"] += 1
    inventory.usable.sort(key=lambda u: str(u["week"]))
    return inventory


# --- ADR-450 §1, §3-§5: the window run -------------------------------------------------------

PROTOCOL_TAG = "ADR-448/450"
PACE_SECONDS = 2.0
COST_RATE = 0.001
MAX_STALE_GAP = 10
ROOT_PREFIX = "/tmp/qf-adr448-cohort-"
FLOOR = {"critical_excess": 0.0198, "mde": 0.0300, "recent_critical": 0.0265, "recent_mde": 0.0401}
FLOOR_GEOMETRY = (94, 468)
REPORTING_RULE = (
    "An |excess| below the critical excess is indistinguishable from a random selection of the "
    "same size (FINDING-370, rescaled to the sealed counts by ADR-450)."
)
KINDS = ("window", "custody", "stale-custody", "cash-from-entry")
RECEIPT_METADATA = frozenset(
    {
        "protocol",
        "status",
        "synthetic",
        "cohort_index",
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
)

IDENTITY_KEYS = (
    "protocol",
    "synthetic",
    "cohort_index",
    "cohort_sha256",
    "start_sha256",
    "source_hashes",
)

Provider = Callable[[str, datetime, datetime], list[PriceBar]]
Clock = Callable[[], datetime]


@dataclass(frozen=True)
class Prepared:
    cohort: dict[str, Any]
    seal: dict[str, Any]
    inventory: Inventory
    identity: dict[str, Any]


def root_for(index: int) -> Path:
    return Path(f"{ROOT_PREFIX}{index}")


def check_window(cohort: Mapping[str, Any], now: datetime) -> datetime:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("evaluation clock must be aware")
    now = now.astimezone(UTC)
    opens = window_open(cohort)
    if now < opens:
        raise ValueError("before the cohort evaluation window")
    if now >= opens + timedelta(days=1):
        raise ValueError("EXPIRED cohort evaluation window")
    return now


def request_bounds(cohort: Mapping[str, Any]) -> tuple[datetime, datetime]:
    entry = date.fromisoformat(cohort["geometry"]["labels"][0])
    return datetime.combine(entry, datetime.min.time(), UTC), window_open(cohort)


def bar_rows(bars: Sequence[PriceBar]) -> list[dict[str, Any]]:
    return [
        {"date": bar.timestamp_utc.astimezone(NY).date().isoformat(), "adj_close": float(bar.close)}
        for bar in bars
    ]


def rescaled_floor(k: int, n: int) -> dict[str, float]:
    k0, n0 = FLOOR_GEOMETRY
    factor = math.sqrt((1 / k - 1 / n) / (1 / k0 - 1 / n0))
    return {
        "factor": factor,
        "critical_excess": FLOOR["critical_excess"] * factor,
        "mde": FLOOR["mde"] * factor,
        "critical_excess_recent": FLOOR["recent_critical"] * factor,
        "mde_recent": FLOOR["recent_mde"] * factor,
    }


def _commit_receipt(root: Path, result: dict[str, Any]) -> dict[str, Any]:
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


def _publish_candidate(
    root: Path, cohort: Mapping[str, Any], candidate: dict[str, Any], *, clock: Clock
) -> dict[str, Any]:
    """ADR-445: finish all economic durability before one completion-decision sample."""
    digest = write_json(root / "candidate.json", candidate)
    observed = clock()
    common = {key: candidate[key] for key in IDENTITY_KEYS}
    common.update(candidate_sha256=digest, gate_status="NOT MEASURED")
    try:
        decision = check_window(cohort, observed)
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
        raw = path.read_bytes()
        value = json.loads(raw)
    except (OSError, ValueError) as error:
        raise ValueError(f"missing or corrupt completion evidence: {path.name}") from error
    if not isinstance(value, dict):
        raise ValueError(f"completion evidence must be an object: {path.name}")
    return raw, value


def _completion(
    root: Path, cohort: Mapping[str, Any]
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    _, receipt = _read_object(root / "result.json")
    start_raw, start = _read_object(root / "START.json")
    index = cohort["series_index"]
    if set(receipt) - RECEIPT_METADATA:
        raise ValueError("completion receipt must contain metadata only")
    digest = cohort_digest(cohort)
    if (
        not isinstance(receipt.get("status"), str)
        or receipt["status"] not in {"COMPLETE", "INCOMPLETE", "UNEVALUABLE"}
        or receipt.get("cohort_sha256") != digest
        or start.get("cohort_sha256") != digest
        or receipt.get("protocol") != PROTOCOL_TAG
        or start.get("protocol") != PROTOCOL_TAG
        or receipt.get("cohort_index") != index
        or start.get("cohort_index") != index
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
        candidate.get(key) != receipt.get(key) for key in IDENTITY_KEYS
    ):
        raise ValueError("candidate/receipt identity mismatch")
    try:
        check_window(cohort, datetime.fromisoformat(receipt["decision_at"]))
        observation = datetime.fromisoformat(receipt["metadata_write_observed_at"])
        if observation.tzinfo is None or observation.utcoffset() is None:
            raise ValueError("metadata observation must be aware")
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("invalid completion decision timestamp") from error
    return receipt, candidate


def read_result(root: Path, cohort: Mapping[str, Any]) -> dict[str, Any]:
    return _completion(root, cohort)[0]


def completed_candidate(root: Path, cohort: Mapping[str, Any]) -> dict[str, Any]:
    receipt, candidate = _completion(root, cohort)
    if receipt["status"] != "COMPLETE" or candidate is None:
        raise ValueError("no committed economic candidate")
    return candidate


def _load_custody(
    usable: Sequence[Mapping[str, Any]], labels: list[str]
) -> tuple[list[dict[str, Aligned | None]], list[dict[str, str]], int]:
    """Aligned custody per file (week order), the files used, and the corrupt-after-START count."""
    files: list[dict[str, Aligned | None]] = []
    used: list[dict[str, str]] = []
    corrupt = 0
    for entry in usable:
        payload = load_custody(Path(str(entry["path"])), str(entry["sha256"]))
        if payload is None:
            corrupt += 1
            continue
        files.append(
            {
                str(n["symbol"]): None if n["rows"] is None else align(n["rows"], labels)
                for n in payload["names"]
            }
        )
        used.append({"week": str(entry["week"]), "sha256": str(entry["sha256"])})
    return files, used, corrupt


def _last_present(files: list[dict[str, Aligned | None]]) -> int | None:
    if not files:
        return None
    ends = [max(i for i, v in enumerate(s) if v is not None) for s in files[-1].values() if s]
    return max(ends) if ends else None


def evaluate_synthetic(
    prepared: Prepared,
    root: Path,
    *,
    provider: Provider,
    clock: Clock,
    sleep: Callable[[float], None],
) -> dict[str, Any]:
    """Exercise the full window with fake sources and temporary roots only."""
    registered = root_for(int(prepared.cohort["series_index"]))
    candidates = (Path(os.path.abspath(root)), root.resolve())
    protected = (Path(os.path.abspath(registered)), registered.resolve())
    if any(c == r or r in c.parents for c in candidates for r in protected):
        raise ValueError("synthetic API forbids the registered root, descendants and aliases")
    return evaluate(prepared, root, provider=provider, clock=clock, sleep=sleep, synthetic=True)


def evaluate(
    prepared: Prepared,
    root: Path,
    *,
    provider: Provider,
    clock: Clock,
    sleep: Callable[[float], None] = time.sleep,
    synthetic: bool = False,
) -> dict[str, Any]:
    cohort = prepared.cohort
    index = int(cohort["series_index"])
    digest = cohort_digest(cohort)
    started = check_window(cohort, clock())
    if not synthetic and root != root_for(index):
        raise ValueError("production root is fixed")
    root.mkdir()
    sync_directory(root.parent)
    start_sha = write_json(
        root / "START.json",
        {
            "protocol": PROTOCOL_TAG,
            "synthetic": synthetic,
            "cohort_index": index,
            "cohort_sha256": digest,
            "started_at": started.isoformat(),
            "seal": prepared.seal,
            "custody_inventory": prepared.inventory.counts,
            "custody_usable": [
                {"week": u["week"], "sha256": u["sha256"]} for u in prepared.inventory.usable
            ],
            "identity": prepared.identity,
        },
    )
    hashes: dict[str, str] = {}

    def terminal(status: str, **details: Any) -> dict[str, Any]:
        result = {
            "protocol": PROTOCOL_TAG,
            "status": status,
            "synthetic": synthetic,
            "cohort_index": index,
            "cohort_sha256": digest,
            "start_sha256": start_sha,
            "source_hashes": hashes,
            "gate_status": "NOT MEASURED",
            **details,
        }
        return _commit_receipt(root, result)

    def expired() -> bool:
        try:
            check_window(cohort, clock())
        except ValueError:
            return True
        return False

    if expired():
        return terminal("INCOMPLETE", reason="evaluation window ended during START")
    labels: list[str] = list(cohort["geometry"]["labels"])
    custody, custody_used, corrupt_after_start = _load_custody(prepared.inventory.usable, labels)
    start, end = request_bounds(cohort)
    eligible: list[str] = list(cohort["selection"]["eligible"])
    window: dict[str, Aligned | None] = {}
    failures: dict[str, str] = {}
    for ordinal, symbol in enumerate([*eligible, "SPY"]):
        if ordinal:
            sleep(PACE_SECONDS)
        if expired():
            return terminal("INCOMPLETE", reason="evaluation window ended before next request")
        write_json(
            root / f"attempt-{ordinal:04d}.json",
            {"symbol": symbol, "start": start.isoformat(), "end": end.isoformat()},
        )
        if expired():
            return terminal("INCOMPLETE", reason="evaluation window ended during attempt marker")
        try:
            bars = provider(symbol, start, end)
        except (ValueError, OSError, KeyError) as exc:
            if expired():
                return terminal("INCOMPLETE", reason="request returned outside window")
            failures[symbol] = type(exc).__name__
            write_json(
                root / f"failure-{ordinal:04d}.json",
                {"symbol": symbol, "failure": failures[symbol]},
            )
            window[symbol] = None
            continue
        hashes[symbol] = write_json(
            root / f"source-{ordinal:04d}.json", [bar.model_dump(mode="json") for bar in bars]
        )
        report = DataQualityEngine().check(
            bars, symbol, expected_source="yfinance", expected_start=start, expected_end=end
        )
        write_json(root / f"quality-{ordinal:04d}.json", report.model_dump(mode="json"))
        if expired():
            return terminal("INCOMPLETE", reason="request returned outside window")
        aligned = align(bar_rows(bars), labels) if report.passed else None
        if aligned is None:
            failures[symbol] = "quality" if not report.passed else "align"
        window[symbol] = aligned
    spy = window.pop("SPY")
    if spy is None or any(v is None for v in spy):
        return terminal(
            "UNEVALUABLE", failed_symbol="SPY", reason="SPY is the calendar witness (ADR-450 §3)"
        )
    failures.pop("SPY", None)

    last = _last_present(custody)
    names: dict[str, dict[str, Any]] = {}
    closes: dict[str, Sequence[float | None]] = {}
    for symbol in eligible:
        history = [f.get(symbol) for f in custody]
        choice = choose(
            window[symbol], history, window_failed=symbol in failures, custody_last_label=last
        )
        held = next((h for h in history if h is not None), None)
        gap = None
        if choice.kind == "stale-custody" and choice.last_label is not None:
            gap = len(labels) - 1 - choice.last_label
        if gap is not None and gap > MAX_STALE_GAP:
            return terminal(
                "UNEVALUABLE",
                failed_symbol=symbol,
                reason=f"stale custody {gap} sessions before exit exceeds {MAX_STALE_GAP}",
            )
        names[symbol] = {
            "source": choice.kind,
            "last_label": choice.last_label,
            "identity_spread": identity_spread(held, choice.series)
            if held is not None and choice.series is not None
            else None,
            "failure": failures.get(symbol),
            "stale_gap": gap,
        }
        closes[symbol] = choice.series if choice.series is not None else [None] * len(labels)
    selected: list[str] = list(cohort["selection"]["selected"])
    counts = {
        group: {k: sum(names[s]["source"] == k for s in members) for k in KINDS}
        for group, members in (("selected", selected), ("eligible", eligible))
    }
    gone = {g: c["cash-from-entry"] + c["stale-custody"] for g, c in counts.items()}
    if cohort_unevaluable(cash_selected=gone["selected"], cash_eligible=gone["eligible"]):
        return terminal(
            "UNEVALUABLE",
            reason=f"cash-from-entry or stale custody: {gone['selected']} selected, "
            f"{gone['eligible']} eligible (ADR-449/450 thresholds 2/5)",
        )
    if expired():
        return terminal("INCOMPLETE", reason="evaluation window ended before accounts")
    cohort_net = net_value({s: closes[s] for s in selected}, COST_RATE)
    ew_net = net_value(closes, COST_RATE)
    spy_net = net_value({"SPY": spy}, COST_RATE)
    histogram: dict[str, int] = {}
    for failure in failures.values():
        histogram[failure] = histogram.get(failure, 0) + 1
    candidate = {
        "authority": "UNCOMMITTED_ECONOMIC_CANDIDATE",
        "protocol": PROTOCOL_TAG,
        "synthetic": synthetic,
        "cohort_index": index,
        "cohort_sha256": digest,
        "start_sha256": start_sha,
        "source_hashes": hashes,
        "gate_status": "NOT MEASURED",
        "cohort_net": cohort_net,
        "ew_net": ew_net,
        "spy_net": spy_net,
        "cash_net": 1.0,
        "excess": cohort_net - ew_net,
        "log_excess": math.log(cohort_net / ew_net),
        "excess_over_spy": cohort_net - spy_net,
        "floor": rescaled_floor(len(selected), len(eligible)),
        "reporting_rule": REPORTING_RULE,
        "source_counts": counts,
        "failure_classes": histogram,
        "custody_counts": {**prepared.inventory.counts, "corrupt_after_start": corrupt_after_start},
        "custody_used": custody_used,
        "names": names,
        "sessions": len(labels),
        "inference": "Per-cohort description only; the single ADR-448 test runs after cohort 8",
    }
    candidate = json.loads(json.dumps(candidate, allow_nan=False))
    return _publish_candidate(root, cohort, candidate, clock=clock)


def rules_in_force(repo_root: Path) -> dict[str, dict[str, str]]:
    """ADR-450 §2: the rule documents and code blobs a cohort was evaluated under."""
    return {
        "docs_sha256": {d: sha((repo_root / d).read_bytes()) for d in RULE_DOCS},
        "module_blobs": {m: git_blob_sha((repo_root / m).read_bytes()) for m in RULE_MODULES},
    }


def archive(root: Path, dest: Path) -> None:
    """Copy the evaluation root into the repo; never overwrites."""
    shutil.copytree(root, dest)


def archive_custody(dest: Path, cohort: Mapping[str, Any], store_root: Path, now: datetime) -> None:
    """After the window closes, copy the custody payloads the candidate used, hash-verified."""
    if now < window_open(cohort) + timedelta(days=1):
        raise ValueError("custody payloads are archived only after the evaluation window")
    used = json.loads((dest / "candidate.json").read_bytes())["custody_used"]
    store = store_root / f"cohort-{int(cohort['series_index'])}"
    target = dest / "custody"
    target.mkdir()
    for entry in used:
        data = (store / f"{entry['week']}.json.gz").read_bytes()
        if sha(data) != entry["sha256"]:
            raise ValueError(f"custody payload {entry['week']} no longer matches its hash")
        (target / f"{entry['week']}.json.gz").write_bytes(data)
