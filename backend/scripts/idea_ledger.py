"""Rebuild docs/findings/IDEA-LEDGER.md from the saved results of each batch.

Usage: PYTHONPATH=. uv run python scripts/idea_ledger.py
"""

import json
from pathlib import Path
from typing import Any

from app.research.lab import (
    calendar_batch,
    country_batch,
    filing_batch,
    industry_batch,
    labour_batch,
    linked_industries,
    producer_prices,
    style_batch,
    timing_batch,
)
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
    (
        "Winners outside the US",
        "ADR-504-large-winners-abroad",
        {"winners_abroad": "Large companies that rose most keep rising in other markets too."},
        "FINDING-427",
    ),
    (
        "Insider buying",
        "ADR-505-insider-buying-industries",
        {"insider_buying": "Managers buy their own shares when they know they are cheap."},
        "FINDING-428",
    ),
    ("Employment", "ADR-506-labour-batch", labour_batch.REASONS, "FINDING-429"),
    (
        "Producer prices",
        "ADR-508-producer-price-batch",
        producer_prices.REASONS,
        "FINDING-430",
    ),
    ("Countries", "ADR-509-country-batch", country_batch.REASONS, "FINDING-431"),
    (
        "Linked industries",
        "ADR-510-linked-industry-batch",
        linked_industries.REASONS,
        "FINDING-432",
    ),
)


# Supported ideas that had a stricter test of their own (ADR-511).
FOLLOW_UPS = {"partners_year": "FINDING-433"}


def _failed_follow_up(evidence: Path, idea: str) -> bool:
    if idea not in FOLLOW_UPS:
        return False
    saved = json.loads((evidence / FOLLOW_UPS[idea] / "result.json").read_text())
    return not saved["supported"]


def _screen(folder: Path, idea: str) -> dict[str, Any]:
    """The first stage, or the whole result of a batch or single `idea` that looked only once."""
    once = folder / "result.json"
    saved: dict[str, Any] = json.loads(
        (once if once.exists() else folder / "screen.json").read_text()
    )
    if "ideas" in saved:
        rows = [
            {"name": name, "family": name, "p": result.get("p_vs_market", result.get("p_vs_us"))}
            for name, result in saved["ideas"].items()
        ]
        supported = [name for name, result in saved["ideas"].items() if result["supported"]]
        overturned = [name for name in supported if _failed_follow_up(folder.parent, name)]
        return {
            "results": rows,
            "survivors": [],
            "supported": supported,
            "overturned": overturned,
        }
    if single := saved.get("together", saved if "p_vs_market" in saved else None):
        p = max(single["p_vs_market"], single.get("p_vs_large", 0.0))
        return {"results": [{"name": idea, "family": idea, "p": p}], "survivors": []}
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
                screen=_screen(folder, next(iter(reasons))),
                confirm=json.loads(confirmed.read_text()) if confirmed.exists() else None,
            )
        )
    # ADR-518 opened both windows together, regardless of the early result.
    receipt = docs / "evidence/FINDING-446/result.json"
    rate = json.loads(receipt.read_text())
    if rate["protocol"] != "ADR-518" or rate["supported"]:
        raise ValueError("expected the closed ADR-518 receipt")

    def joint(key: str) -> float:
        return max(float(rate[key]["comparisons"][control]["p"]) for control in ("market", "equal"))

    name = "rate_sensitivity"
    batches.append(
        Batch(
            title="Short-rate sensitivity",
            protocol="../adr/ADR-518-industry-short-rate-sensitivity.md",
            reasons={name: "Industries may pass funding changes through with a delay."},
            screen={
                "results": [{"name": name, "family": name, "p": joint("early")}],
                "survivors": [],
                "paired_late": {name: joint("late")},
            },
            confirm=None,
        )
    )
    note = (
        "ADR-518 opened both historical windows together. Its later p covers one setting. "
        f"The larger pooled p was {joint('pooled'):.4f} against 0.05 / {rate['settings']}. "
        "Both comparisons and both windows had to pass."
    )
    return render(batches, note=note)


if __name__ == "__main__":
    (DOCS / "findings" / "IDEA-LEDGER.md").write_text(build())
