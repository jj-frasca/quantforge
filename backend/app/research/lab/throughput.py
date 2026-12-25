"""One receipt for one hunt, keeping new ideas apart from repeated tests (ADR-498)."""

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from app.research.lab.experiment import Experiment

Lane = Literal["symbol", "panel"]
Finalist = tuple[str, str]
LEGACY_SEARCH = Experiment.model_fields["search_config_version"].default

CHECKS = {
    "dsr_ok": "deflated Sharpe",
    "pbo_ok": "chance of overfitting",
    "stability_ok": "stable settings",
    "mintrl_ok": "long enough record",
    "holdout_ok": "holdout above zero",
    "beats_buy_and_hold_ok": "beats holding the same asset",
}
NOT_RECORDED = (
    "Broker fills: the repository stores account snapshots, not fills.",
    "A comparison with the S&P 500: each result is compared with holding the same asset.",
    "Why a requested symbol gave no result: only the job log says.",
)


@dataclass(frozen=True)
class SearchRecord:
    """The part of a stored experiment that a receipt counts."""

    experiment_id: str
    scope: str
    created_at: str
    finalists: tuple[Finalist, ...]
    settings: int
    lifetime_trials: int
    search_version: str | None
    failed_checks: frozenset[str]
    passed: bool
    graduate: Finalist | None
    holdout_sharpe: float | None
    holdout_n_bars: int | None
    source_commits: frozenset[str]
    data_sources: frozenset[str]
    data_ends: frozenset[str]


def _finalist(raw: Mapping[str, Any]) -> Finalist:
    return raw["strategy_name"], json.dumps(raw["parameters"], sort_keys=True)


def _record(
    raw: Mapping[str, Any],
    scope: str,
    search_version: str | None,
    commit: str | None,
    sources: Sequence[Mapping[str, Any]],
) -> SearchRecord:
    gate = raw["best_gate_result"] or {}
    graduate = raw["graduate"]
    return SearchRecord(
        experiment_id=raw["experiment_id"],
        scope=scope,
        created_at=raw["created_at"],
        finalists=tuple(_finalist(trial) for trial in raw["trials"]),
        settings=sum(trial.get("n_evaluated_configs", 1) for trial in raw["trials"]),
        lifetime_trials=raw["lifetime_trials"],
        search_version=search_version,
        failed_checks=frozenset(name for name in CHECKS if gate.get(name) is False),
        passed=gate.get("passed", False),
        graduate=None if graduate is None else _finalist(graduate),
        holdout_sharpe=gate.get("holdout_sharpe"),
        holdout_n_bars=gate.get("holdout_n_bars"),
        source_commits=frozenset() if commit is None else frozenset({commit}),
        data_sources=frozenset(source["data_source"] for source in sources),
        data_ends=frozenset(source["end_date"] for source in sources),
    )


def symbol_record(raw: Mapping[str, Any]) -> SearchRecord:
    manifest = raw.get("manifest")
    commit = None if manifest is None else manifest["git_commit_hash"]
    version = raw.get("search_config_version", LEGACY_SEARCH)
    return _record(
        raw,
        raw["symbol"],
        None if version == LEGACY_SEARCH else version,
        commit,
        [] if manifest is None else [manifest],
    )


def panel_record(raw: Mapping[str, Any]) -> SearchRecord:
    manifest = raw.get("panel_manifest")
    members = ",".join(sorted(raw["universe_symbols"]))
    scope = f"{raw.get('weighting', 'long_short')}:{members}"
    # Panel rows store no search fingerprint, so each family with its settings count stands in.
    version = json.dumps(
        sorted((t["strategy_name"], t["n_evaluated_configs"]) for t in raw["trials"])
    )
    if manifest is None:
        return _record(raw, scope, version, None, [])
    return _record(raw, scope, version, manifest["git_commit_hash"], manifest["components"])


class _Score(BaseModel):
    as_of: datetime | None = None


class _Position(BaseModel):
    symbol: str
    strategy_name: str
    status: Literal["open", "closed"]
    frozen_at: datetime
    score: _Score | None = None


class PaperBook(BaseModel):
    positions: list[_Position]

    def status(self, scope: str, strategy: str) -> str:
        held = [
            p.status for p in self.positions if (p.symbol, p.strategy_name) == (scope, strategy)
        ]
        if not held:
            return "not in the book"
        return "open" if "open" in held else "closed"


class GraduateLine(BaseModel):
    scope: str
    strategy: str
    parameters: str
    holdout_sharpe: float | None
    holdout_n_bars: int | None
    repeat: bool
    paper_status: str


class ThroughputReceipt(BaseModel):
    model_config = ConfigDict(frozen=True)

    lane: Lane
    commit: str
    parent: str
    started_at: str
    finished_at: str
    source_commits: list[str]
    data_sources: list[str]
    data_end_dates: list[str]
    strategy_families: int
    new_strategy_families: list[str]
    experiments: int
    experiments_with_known_search: int
    finalist_rows: int
    finalists_seen_before: int
    settings_tested: int
    lifetime_trials_added: int
    symbols_requested: int | None
    symbols_without_result: list[str]
    rejected: int
    passed_gate_then_vetoed: int
    failed_checks: dict[str, int]
    graduates: list[GraduateLine]
    paper_open: int | None
    paper_closed: int | None
    paper_last_scored_bar: str | None
    paper_last_admission: str | None
    not_recorded: list[str]


def _union(parts: Sequence[frozenset[str]]) -> list[str]:
    return sorted(frozenset().union(*parts))


def build_receipt(
    *,
    lane: Lane,
    commit: str,
    parent: str,
    prior: Sequence[SearchRecord],
    current: Sequence[SearchRecord],
    requested: Sequence[str] | None = None,
    book: PaperBook | None = None,
) -> ThroughputReceipt:
    known_ids = {record.experiment_id for record in prior}
    added = [record for record in current if record.experiment_id not in known_ids]
    if not added:
        raise ValueError(f"{commit} adds no experiment to its parent")

    known_families = {name for record in prior for name, _ in record.finalists}
    known_finalists = {
        (record.scope, finalist) for record in prior for finalist in record.finalists
    }
    known_searches = {
        (record.scope, record.search_version) for record in prior if record.search_version
    }
    known_graduates = {(record.scope, record.graduate) for record in prior if record.graduate}
    prior_trials: dict[str, int] = {}
    for record in prior:
        prior_trials[record.scope] = max(prior_trials.get(record.scope, 0), record.lifetime_trials)
    latest_trials: dict[str, int] = {}
    for record in added:
        latest_trials[record.scope] = max(
            latest_trials.get(record.scope, 0), record.lifetime_trials
        )

    families = {name for record in added for name, _ in record.finalists}
    failed = {
        label: sum(name in record.failed_checks for record in added)
        for name, label in CHECKS.items()
    }
    graduates = [
        GraduateLine(
            scope=record.scope,
            strategy=record.graduate[0],
            parameters=record.graduate[1],
            holdout_sharpe=record.holdout_sharpe,
            holdout_n_bars=record.holdout_n_bars,
            repeat=(record.scope, record.graduate) in known_graduates,
            paper_status="unknown"
            if book is None
            else book.status(record.scope, record.graduate[0]),
        )
        for record in added
        if record.graduate is not None
    ]
    wanted = None if requested is None else set(requested)
    positions = [] if book is None else book.positions
    scored = [p.score.as_of for p in positions if p.score is not None and p.score.as_of is not None]
    return ThroughputReceipt(
        lane=lane,
        commit=commit,
        parent=parent,
        started_at=min(record.created_at for record in added),
        finished_at=max(record.created_at for record in added),
        source_commits=_union([record.source_commits for record in added]),
        data_sources=_union([record.data_sources for record in added]),
        data_end_dates=_union([record.data_ends for record in added]),
        strategy_families=len(families),
        new_strategy_families=sorted(families - known_families),
        experiments=len(added),
        experiments_with_known_search=sum(
            (record.scope, record.search_version) in known_searches for record in added
        ),
        finalist_rows=sum(len(record.finalists) for record in added),
        finalists_seen_before=sum(
            (record.scope, finalist) in known_finalists
            for record in added
            for finalist in record.finalists
        ),
        settings_tested=sum(record.settings for record in added),
        lifetime_trials_added=sum(
            count - prior_trials.get(scope, 0) for scope, count in latest_trials.items()
        ),
        symbols_requested=None if wanted is None else len(wanted),
        symbols_without_result=[]
        if wanted is None
        else sorted(wanted - {record.scope for record in added}),
        rejected=len(added) - len(graduates),
        passed_gate_then_vetoed=sum(record.passed and record.graduate is None for record in added),
        failed_checks=failed,
        graduates=graduates,
        paper_open=None if book is None else sum(p.status == "open" for p in positions),
        paper_closed=None if book is None else sum(p.status == "closed" for p in positions),
        paper_last_scored_bar=max(scored).date().isoformat() if scored else None,
        paper_last_admission=max(p.frozen_at for p in positions).date().isoformat()
        if positions
        else None,
        not_recorded=list(NOT_RECORDED),
    )


def render(receipt: ThroughputReceipt) -> str:
    new = ", ".join(receipt.new_strategy_families) or "none"
    lines = [
        f"{receipt.lane} hunt {receipt.commit[:9]}, "
        f"data to {', '.join(receipt.data_end_dates) or 'unknown'}",
        f"  Strategy families: {receipt.strategy_families}; new: {new}",
        f"  Experiments: {receipt.experiments:,}; "
        f"same search as before: {receipt.experiments_with_known_search:,}",
        f"  Finalist rows: {receipt.finalist_rows:,}; "
        f"seen before: {receipt.finalists_seen_before:,}",
        f"  Settings tested: {receipt.settings_tested:,}; "
        f"added to the trial count: {receipt.lifetime_trials_added:,}",
        f"  Rejected: {receipt.rejected:,}; graduates: {len(receipt.graduates)}",
        "  Failed checks: " + ", ".join(f"{k} {v}" for k, v in receipt.failed_checks.items()),
    ]
    if receipt.symbols_requested is not None:
        lines.append(
            f"  Symbols requested: {receipt.symbols_requested}; "
            f"no result: {len(receipt.symbols_without_result)}"
        )
    lines += [
        f"  Graduate {g.scope} / {g.strategy}: {'repeat' if g.repeat else 'first time'}, "
        f"paper position {g.paper_status}"
        for g in receipt.graduates
    ]
    if receipt.paper_open is not None:
        lines.append(
            f"  Paper book: {receipt.paper_open} open, {receipt.paper_closed} closed; "
            f"last admission {receipt.paper_last_admission}, "
            f"last scored bar {receipt.paper_last_scored_bar}"
        )
    return "\n".join(lines)
