"""ADR-442/444 single final-window entry point. No overrides, retries or out-of-window execution."""

import json
from datetime import UTC, datetime
from pathlib import Path

from app.research.cross_sectional.second_cohort_evaluator import (
    ROOT,
    Provider,
    check_window,
    evaluate,
    prepare,
)

REPO = Path(__file__).resolve().parents[2]


def utc_now() -> datetime:
    return datetime.now(UTC)


def main() -> None:
    check_window(utc_now())
    prepared = prepare(REPO)

    def provider_factory() -> Provider:
        from app.data.sources.yfinance import YFinanceAdapter

        return YFinanceAdapter().fetch_price_bars

    result = evaluate(prepared, ROOT, provider_factory=provider_factory, clock=utc_now)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
