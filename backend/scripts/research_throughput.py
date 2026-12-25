"""Write a throughput receipt for each hunt commit (ADR-498). Reads git only; no network.

Usage: PYTHONPATH=. uv run python scripts/research_throughput.py COMMIT [COMMIT ...] [--out DIR]
"""

import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from app.research.cross_sectional.pieces import PiecedCrossSectionalStore, PoolIntegrityError
from app.research.lab.throughput import (
    Lane,
    PaperBook,
    ThroughputReceipt,
    build_receipt,
    panel_record,
    render,
    symbol_record,
)

SYMBOL_POOL = "data/research_pool"
PANEL_POOL = "data/cross_sectional_pool"
UNIVERSE = "data/universes/discovery.txt"
BOOK = "data/paper_portfolio.json"


def _holds_experiments(name: str, pool: str) -> bool:
    if pool == SYMBOL_POOL:
        return name.startswith(f"{pool}/") and name.endswith(".json")
    return name == f"{pool}.json" or (name.startswith(f"{pool}/") and name.endswith(".json.gz"))


def _git(repo: Path, *args: str, stdin: str | None = None) -> bytes:
    done = subprocess.run(
        ["git", "-C", str(repo), *args],
        input=None if stdin is None else stdin.encode(),
        capture_output=True,
        check=True,
    )
    return done.stdout


def _files(repo: Path, revision: str, prefixes: tuple[str, ...]) -> dict[str, bytes]:
    """The committed files whose names start with a prefix, read with one git process."""
    listing = _git(repo, "ls-tree", "-r", "-z", "--name-only", revision, "data/").decode()
    names = [name for name in listing.split("\0") if name.startswith(prefixes)]
    output = _git(
        repo, "cat-file", "--batch", stdin="".join(f"{revision}:{name}\n" for name in names)
    )
    files = {}
    start = 0
    for name in names:
        header_end = output.index(b"\n", start)
        size = int(output[start:header_end].split()[2])
        files[name] = output[header_end + 1 : header_end + 1 + size]
        start = header_end + size + 2
    return files


def _symbol_pool(repo: Path, revision: str) -> list[dict[str, Any]]:
    files = _files(repo, revision, (f"{SYMBOL_POOL}/",))
    return [
        raw for name, body in files.items() if name.endswith(".json") for raw in json.loads(body)
    ]


def _panel_pool(repo: Path, revision: str) -> list[dict[str, Any]]:
    """Read through the pool's own store, so a pool it would refuse gives no receipt (ADR-473)."""
    files = _files(repo, revision, (f"{PANEL_POOL}.", f"{PANEL_POOL}/"))
    with tempfile.TemporaryDirectory() as folder:
        for name, body in files.items():
            path = Path(folder) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(body)
        store = PiecedCrossSectionalStore(Path(folder) / f"{PANEL_POOL}.json")
        records: list[dict[str, Any]] = json.loads(store.export())
    return records


def _panel_hunt(
    repo: Path, parent: str, commit: str
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    prior, current = _panel_pool(repo, parent), _panel_pool(repo, commit)
    earlier = [raw["experiment_id"] for raw in prior]
    if [raw["experiment_id"] for raw in current[: len(prior)]] != earlier:
        raise PoolIntegrityError(f"{commit} does not start with its parent's experiments")
    return prior, current


def _requested(repo: Path, revision: str) -> list[str]:
    text = _git(repo, "show", f"{revision}:{UNIVERSE}").decode()
    return [name for line in text.splitlines() if (name := line.split("#")[0].strip())]


def receipt_for(repo: Path, revision: str) -> ThroughputReceipt:
    commit = _git(repo, "rev-parse", f"{revision}^{{commit}}").decode().strip()
    parent = _git(repo, "rev-parse", f"{commit}^").decode().strip()
    changed = _git(repo, "diff", "--name-only", parent, commit).decode().splitlines()
    symbol = any(_holds_experiments(name, SYMBOL_POOL) for name in changed)
    panel = any(_holds_experiments(name, PANEL_POOL) for name in changed)
    if symbol == panel:
        raise SystemExit(f"{commit} must publish exactly one hunt")
    lane: Lane = "symbol" if symbol else "panel"
    if symbol:
        prior = [symbol_record(raw) for raw in _symbol_pool(repo, parent)]
        current = [symbol_record(raw) for raw in _symbol_pool(repo, commit)]
    else:
        before, after = _panel_hunt(repo, parent, commit)
        prior, current = [[panel_record(raw) for raw in pool] for pool in (before, after)]
    return build_receipt(
        lane=lane,
        commit=commit,
        parent=parent,
        prior=prior,
        current=current,
        requested=_requested(repo, commit) if symbol else None,
        book=PaperBook(positions=json.loads(_git(repo, "show", f"{commit}:{BOOK}")))
        if symbol
        else None,
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commits", nargs="+")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    for revision in args.commits:
        receipt = receipt_for(args.repo, revision)
        print(render(receipt))
        if args.out is not None:
            args.out.mkdir(parents=True, exist_ok=True)
            name = f"{receipt.finished_at[:10]}-{receipt.lane}-{receipt.commit[:9]}.json"
            (args.out / name).write_text(receipt.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
