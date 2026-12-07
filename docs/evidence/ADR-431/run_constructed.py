"""Run the fixed constructed ADR431 software comparison; never acquire data."""

import argparse
import dataclasses
import gzip
import hashlib
import json
import platform
import subprocess
from datetime import date, datetime
from decimal import Decimal, getcontext
from importlib.metadata import version
from pathlib import Path
from typing import Any

from app.data.quality.engine import QualityConfig
from app.research.cross_sectional.original_filing_panel import (
    evaluate_original_filing_panel,
)
from app.research.valuation.intrinsic_value import DcfAssumptions
from pydantic import BaseModel
from tests.fixtures.synthetic.original_panel import constructed_panel_bundle

REPO = Path(__file__).resolve().parents[3]
SOURCES = (
    "docs/adr/ADR-431-offline-original-filing-panel-evaluation.md",
    "docs/evidence/ADR-431/CONTRACT.md",
    "docs/evidence/ADR-431/run_constructed.py",
    "backend/tests/fixtures/synthetic/original_panel.py",
    "backend/app/data/original_filing_bundle.py",
    "backend/app/research/cross_sectional/original_filing_panel.py",
    "backend/app/research/cross_sectional/published_portfolio.py",
    "backend/app/research/cross_sectional/prospective_portfolio.py",
    "backend/app/research/fundamentals/record.py",
    "backend/app/research/fundamentals/quality.py",
    "backend/app/research/valuation/price_join.py",
    "backend/app/research/valuation/multiples.py",
    "backend/app/research/valuation/intrinsic_value.py",
    "backend/app/research/valuation/score.py",
    "backend/app/data/quality/engine.py",
    "backend/app/data/models/price_bar.py",
    "backend/app/data/fundamentals.py",
    "backend/uv.lock",
)


def portable(value: Any) -> Any:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {
            field.name: portable(getattr(value, field.name))
            for field in dataclasses.fields(value)
        }
    if isinstance(value, dict):
        return {str(key): portable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [portable(item) for item in value]
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, bytes):
        return value.decode("utf-8")
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    raise TypeError(f"unsupported evidence leaf: {type(value).__name__}")


def encoded(value: Any) -> bytes:
    return json.dumps(
        portable(value), sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new scratch artifact directory")
    args = parser.parse_args()
    source_hashes = {
        source: hashlib.sha256((REPO / source).read_bytes()).hexdigest()
        for source in SOURCES
    }
    predecessor = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=REPO, text=True
    ).strip()
    output = args.output.resolve()
    # Scientific generated records and frozen study roots are never destinations.
    if output.is_relative_to(REPO / "data") or "qf-adr418" in str(output):
        raise ValueError("refuse research-data or prospective-study destination")
    output.mkdir(exist_ok=False)
    fixture = constructed_panel_bundle()
    raw_input = encoded(fixture)
    (output / "input.json.gz").write_bytes(gzip.compress(raw_input, mtime=0))
    result = evaluate_original_filing_panel(fixture)
    raw_result = encoded(result)
    (output / "result.json.gz").write_bytes(gzip.compress(raw_result, mtime=0))
    summary = {
        "scope": "CONSTRUCTED OFFLINE SOFTWARE CAPABILITY ONLY",
        "status": "COMPLETE_CONSTRUCTED_EVALUATION",
        "source_acquisitions": 0,
        "new_market_trials": 0,
        "financial_gates": result.financial_gates,
        "alpha_improved": result.alpha_improved,
        "observations": len(result.observations),
        "universe": [security.prices.symbol for security in fixture.securities],
        "evaluation_labels": [
            stamp.isoformat() for stamp in fixture.evaluation_sessions
        ],
        "synthetic_calendar": True,
        "input_decoded_sha256": hashlib.sha256(raw_input).hexdigest(),
        "result_decoded_sha256": hashlib.sha256(raw_result).hexdigest(),
        "source_hashes": source_hashes,
        "resolved_scoring_defaults": portable(DcfAssumptions()),
        "resolved_quality_defaults": portable(QualityConfig()),
        "decimal_context": {
            **{
                name: getattr(getcontext(), name)
                for name in ("prec", "rounding", "Emin", "Emax", "capitals", "clamp")
            },
            "traps": {
                signal.__name__: enabled
                for signal, enabled in getcontext().traps.items()
            },
        },
        "runtime_versions": {
            "python": platform.python_version(),
            **{name: version(name) for name in ("numpy", "pandas", "pydantic", "lxml")},
        },
        "predecessor_git_revision": predecessor,
        "execution_note": "New evaluator/fixture executed before their publication; exact source hashes above pin the dirty source bytes.",
        "accounts": [
            {
                "ordinal": segment.ordinal,
                "n_closes": len(segment.sessions),
                "n_price_intervals": len(segment.sessions) - 1,
                "selected": list(segment.selected),
                "top_quintile": portable(segment.top_quintile),
                "eligible_equalweight": portable(segment.eligible_equalweight),
                "SPY": portable(segment.spy),
                "exact_screen": segment.exact_screen,
            }
            for segment in result.segments
        ],
        "resources_usd": 0,
    }
    (output / "summary.json").write_bytes(encoded(summary))
    print(
        json.dumps(
            {
                "status": summary["status"],
                "observations": summary["observations"],
                "selected": [list(s.selected) for s in result.segments],
                "alpha_improved": False,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
