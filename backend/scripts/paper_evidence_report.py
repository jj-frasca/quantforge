"""Read-only retained paper evidence (ADR-413).

Usage from backend: PYTHONPATH=. uv run python scripts/paper_evidence_report.py
Optional positional input is a historical paper-portfolio snapshot. Writes stdout
only; no vendor, broker, network, experiment or generated-state writer is called.
"""

import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

from app.research.lab.paper import PaperPosition
from app.research.lab.paper_evidence import summarize_paper_evidence


def expected_date(value: str) -> date:
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() == value:
            return parsed
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("expected a UTC session date in YYYY-MM-DD form")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[2] / "data" / "paper_portfolio.json",
    )
    parser.add_argument(
        "--expected-score-date",
        type=expected_date,
        help="Compare open scores with the supplied completed session date in UTC (YYYY-MM-DD). No calendar date is inferred.",
    )
    args = parser.parse_args()
    raw = args.input.read_bytes()
    positions = [PaperPosition.model_validate(row) for row in json.loads(raw)]
    report = summarize_paper_evidence(positions)
    if args.expected_score_date is not None:
        counts = {"before": 0, "on": 0, "after": 0, "missing": 0}
        for position in positions:
            if position.status != "open":
                continue
            if position.score is None:
                counts["missing"] += 1
                continue
            day = position.score.as_of.date()  # ForwardScore validates and normalizes to UTC.
            if day < args.expected_score_date:
                counts["before"] += 1
            elif day > args.expected_score_date:
                counts["after"] += 1
            else:
                counts["on"] += 1
        report["open_score_freshness"] = {
            "expected_utc_date": args.expected_score_date.isoformat(),
            "counts": counts,
        }
    report["input_sha256"] = hashlib.sha256(raw).hexdigest()
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
