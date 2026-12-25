"""Score a copy of the paper book for one completed session, with no path to orders (ADR-464).

Usage: PYTHONPATH=. uv run python scripts/paper_observe.py --session YYYY-MM-DD --output NEW_DIR

Local only: no hosted workflow may run this, and it uses no credentials. Exits 0 when every active
row measured the session and kept its dated history intact, and 3 otherwise. Neither status checks the
exchange calendar or whether the vendor's bars are final.
"""

import argparse
import json
import subprocess
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime
from hashlib import sha256
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from app.data.sources.base import DataSourceAdapter
from app.data.sources.yfinance import YFinanceAdapter
from app.research.dataset import ResearchDataset, fetch_research_dataset
from app.research.lab.experiment import PartitionedExperimentStore
from app.research.lab.history import RECENT_HISTORY_START
from app.research.lab.paper import JsonFilePaperPortfolio
from app.research.lab.paper_observation import (
    NEW_YORK,
    ObservedRow,
    accrual_shown,
    compare_books,
    session_window,
)
from app.research.lab.portfolio_manager import manage_portfolio

ROOT = Path(__file__).resolve().parents[2]
BOOK = "data/paper_portfolio.json"
NOT_SHOWN = 3


class ObservedInput(BaseModel):
    symbol: str
    file: str | None = None
    sha256: str | None = None
    bars: int = 0
    last_session: date | None = None
    error: str | None = None


class Receipt(BaseModel):
    session: date
    accrual_shown: bool
    session_sequence: Literal["unknown"] = "unknown"
    vendor_finality: Literal["unknown"] = "unknown"
    started_at: datetime
    finished_at: datetime
    data_end: datetime
    revision: str
    book_commit: str
    book_attempt: str | None
    book_sha256: str
    result_sha256: str
    source: str
    adapter_version: str
    inputs: list[ObservedInput]
    rows: list[ObservedRow]


def _git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def _state(root: Path) -> tuple[str, str]:
    return (
        _git(root, "rev-parse", "HEAD"),
        _git(root, "status", "--porcelain", "--untracked-files=all", "--", "backend", "data"),
    )


def _counts(values: Sequence[str]) -> str:
    return ", ".join(f"{n} {value}" for value, n in sorted(Counter(values).items())) or "none"


def _days(gaps: Counter[date]) -> str:
    return ", ".join(f"{day} ({n})" for day, n in sorted(gaps.items())) or "none"


def observe(
    session: date,
    output: Path,
    *,
    adapter: DataSourceAdapter,
    clock: Callable[[], datetime],
    root: Path = ROOT,
) -> bool:
    started_at = clock()
    data_end = session_window(session, started_at)
    output = output.resolve()
    if output.is_relative_to(root.resolve()):
        raise ValueError("output must be outside the checkout")
    revision, changes = _state(root)
    if changes:
        raise ValueError("uncommitted changes under backend/ or data/")
    output.mkdir(parents=True)

    book_bytes = (root / BOOK).read_bytes()
    (output / "book_before.json").write_bytes(book_bytes)
    before = JsonFilePaperPortfolio(output / "book_before.json").positions()
    experiments = PartitionedExperimentStore(root / "data" / "research_pool").all()

    inputs: dict[str, ObservedInput] = {}
    fetched: dict[str, ResearchDataset] = {}

    def provide(symbol: str) -> ResearchDataset:
        if symbol in fetched:
            return fetched[symbol]
        if symbol in inputs:
            raise OSError(f"{symbol} already failed in this observation")
        try:
            dataset = fetch_research_dataset(
                adapter, symbol, RECENT_HISTORY_START, data_end, git_commit_hash=revision
            )
        except Exception as exc:
            inputs[symbol] = ObservedInput(symbol=symbol, error=type(exc).__name__)
            raise
        frame = dataset.frame
        content = frame.to_csv().encode()
        name = f"input-{len(inputs):03d}.csv"
        (output / name).write_bytes(content)
        inputs[symbol] = ObservedInput(
            symbol=symbol,
            file=name,
            sha256=sha256(content).hexdigest(),
            bars=len(frame),
            last_session=frame.index[-1].astimezone(NEW_YORK).date(),
        )
        fetched[symbol] = dataset
        return dataset

    after = manage_portfolio(
        before,
        [e for e in experiments if e.graduate is not None],
        provide,
        now=started_at,
        universe_n_symbols=len({e.symbol for e in experiments}),
    )
    JsonFilePaperPortfolio(output / "book_after.json").save(after)
    rows = compare_books(
        before,
        after,
        session,
        {i.symbol: i.last_session for i in inputs.values() if i.last_session is not None},
    )
    if _state(root) != (revision, ""):
        raise ValueError("the checkout changed during the observation")

    book_commit, _, attempt = _git(
        root,
        "log",
        "-1",
        "--format=%H %(trailers:key=Paper-Attempt,valueonly,separator=%x2C)",
        "--",
        BOOK,
    ).partition(" ")
    receipt = Receipt(
        session=session,
        accrual_shown=accrual_shown(rows),
        started_at=started_at,
        finished_at=clock(),
        data_end=data_end,
        revision=revision,
        book_commit=book_commit,
        book_attempt=attempt or None,
        book_sha256=sha256(book_bytes).hexdigest(),
        result_sha256=sha256((output / "book_after.json").read_bytes()).hexdigest(),
        source=adapter.source,
        adapter_version=adapter.adapter_version,
        inputs=list(inputs.values()),
        rows=rows,
    )
    (output / "receipt.json").write_text(
        json.dumps(receipt.model_dump(mode="json"), indent=2) + "\n"
    )
    print(f"{session}: {len(rows)} active rows")
    print(f"  source reached the session: {sum(row.source_reached for row in rows)}")
    print(f"  session measured: {_counts([row.measurement for row in rows])}")
    print(f"  dated history: {_counts([row.history for row in rows])}")
    inserted = sum(bool(row.inserted_sessions) for row in rows)
    gaps = Counter(day for row in rows for day in row.weekdays_without_bars)
    print(f"  rows with sessions inserted into known history: {inserted}")
    print(f"  weekdays without a bar (rows): {_days(gaps)}")
    print(f"  labels: {_counts([row.kind for row in rows])}")
    print("  expected session sequence: unknown; vendor finality: unknown")
    print("ACCRUAL SHOWN" if receipt.accrual_shown else "ACCRUAL NOT SHOWN")
    return receipt.accrual_shown


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", type=date.fromisoformat, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    shown = observe(
        args.session, args.output, adapter=YFinanceAdapter(), clock=lambda: datetime.now(UTC)
    )
    return 0 if shown else NOT_SHOWN


if __name__ == "__main__":
    raise SystemExit(main())
