"""Rebuild docs/findings/IDEA-LEDGER.md from the saved results of each batch.

Usage: PYTHONPATH=. uv run python scripts/idea_ledger.py
"""

import json
from pathlib import Path
from typing import Any

from app.research.lab import calendar_batch, filing_batch, industry_batch, style_batch, timing_batch
from app.research.lab.idea_ledger import Batch, render

DOCS = Path(__file__).resolve().parents[2] / "docs"
BATCHES = (
    (
        "Industry rotation",
        "ADR-499-industry-hypothesis-batch",
        industry_batch.REASONS,
        "FINDING-422",
    ),
    (
        "Market timing and sizing",
        "ADR-500-market-timing-batch",
        timing_batch.REASONS,
        "FINDING-423",
    ),
    ("Large companies", "ADR-501-large-company-batch", style_batch.REASONS, "FINDING-424"),
    ("Calendar", "ADR-502-calendar-batch", calendar_batch.REASONS, "FINDING-425"),
    ("SEC filing counts", "ADR-503-filing-count-batch", filing_batch.REASONS, "FINDING-426"),
)


def _screen(folder: Path) -> dict[str, Any]:
    """The first stage, or the whole result of a batch that looked only once."""
    once = folder / "result.json"
    saved: dict[str, Any] = json.loads(
        (once if once.exists() else folder / "screen.json").read_text()
    )
    return saved["screen"] if once.exists() else saved


def build(docs: Path = DOCS) -> str:
    batches = []
    for title, protocol, reasons, finding in BATCHES:
        folder = docs / "evidence" / finding
        confirmed = folder / "confirm.json"
        batches.append(
            Batch(
                title=title,
                protocol=f"../adr/{protocol}.md",
                reasons=reasons,
                screen=_screen(folder),
                confirm=json.loads(confirmed.read_text()) if confirmed.exists() else None,
            )
        )
    return render(batches)


if __name__ == "__main__":
    (DOCS / "findings" / "IDEA-LEDGER.md").write_text(build())
