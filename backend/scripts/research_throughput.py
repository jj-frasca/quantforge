"""Write a throughput receipt for each hunt commit (ADR-498). Reads git only; no network.

Usage: PYTHONPATH=. uv run python scripts/research_throughput.py COMMIT [COMMIT ...] [--out DIR]
"""

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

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
PANEL_POOL = "data/cross_sectional_pool.json"
UNIVERSE = "data/universes/discovery.txt"
BOOK = "data/paper_portfolio.json"


def _git(repo: Path, *args: str, stdin: str | None = None) -> bytes:
    done = subprocess.run(
        ["git", "-C", str(repo), *args],
        input=None if stdin is None else stdin.encode(),
        capture_output=True,
        check=True,
    )
    return done.stdout


def _records(repo: Path, revision: str, path: str) -> list[dict[str, Any]]:
    """Every stored experiment under `path`, read with one git process."""
    listing = _git(repo, "ls-tree", "-r", "-z", "--name-only", revision, path).decode()
    names = [name for name in listing.split("\0") if name.endswith(".json")]
    output = _git(
        repo, "cat-file", "--batch", stdin="".join(f"{revision}:{name}\n" for name in names)
    )
    records: list[dict[str, Any]] = []
    start = 0
    for _ in names:
        header_end = output.index(b"\n", start)
        size = int(output[start:header_end].split()[2])
        body = header_end + 1
        records += json.loads(output[body : body + size])
        start = body + size + 1
    return records


def _requested(repo: Path, revision: str) -> list[str]:
    text = _git(repo, "show", f"{revision}:{UNIVERSE}").decode()
    return [name for line in text.splitlines() if (name := line.split("#")[0].strip())]


def receipt_for(repo: Path, revision: str) -> ThroughputReceipt:
    commit = _git(repo, "rev-parse", f"{revision}^{{commit}}").decode().strip()
    parent = _git(repo, "rev-parse", f"{commit}^").decode().strip()
    changed = _git(repo, "diff", "--name-only", parent, commit).decode().splitlines()
    symbol = any(name.startswith(f"{SYMBOL_POOL}/") for name in changed)
    panel = PANEL_POOL in changed
    if symbol == panel:
        raise SystemExit(f"{commit} must publish exactly one hunt")
    lane: Lane = "symbol" if symbol else "panel"
    path, convert = (SYMBOL_POOL, symbol_record) if symbol else (PANEL_POOL, panel_record)
    return build_receipt(
        lane=lane,
        commit=commit,
        parent=parent,
        prior=[convert(raw) for raw in _records(repo, parent, path)],
        current=[convert(raw) for raw in _records(repo, commit, path)],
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
