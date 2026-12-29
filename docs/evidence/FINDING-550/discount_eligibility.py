"""Inspect invented ADR-549 targets only. Run from backend with PYTHONPATH=."""

from __future__ import annotations

import argparse
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

import numpy as np
import pandas as pd
from app.research.lab import fund_discounts as funds
from app.research.lab.bonds_on_top import END

from scripts import fund_discounts as cli

NAMES = list("ABCDEFGHIJ")
MONTHS = pd.period_range(funds.START - 37, END, freq="M")
FIRST = funds.START - 1


class TargetsCaptured(Exception):
    """Stop at the final comparison, before scoring."""


def inspect_targets(case: str) -> tuple[int, list[dict[str, float]]]:
    t = np.arange(len(MONTHS))[:, None]
    hedges = pd.DataFrame(
        0.01 * np.sin(t * np.array([0.2, 0.3, 0.4, 0.5])),
        index=MONTHS,
        columns=list(funds.HEDGES),
    )
    market = hedges["SPY"]
    bills = pd.Series(0.0, index=MONTHS)
    nav = pd.DataFrame({name: market for name in NAMES})
    discount = pd.DataFrame(-0.05, index=MONTHS, columns=NAMES)
    discount.loc[FIRST] = np.linspace(-0.20, -0.11, len(NAMES))
    if case == "missing prior":
        discount.loc[FIRST - 12 : FIRST - 1, "A"] = np.nan
    if case == "missing current":
        discount.loc[FIRST, "A"] = np.nan
    panel = funds.FundPanel(discount, nav.copy(), nav, nav * 0 + 500_000)
    out = StringIO()
    with (
        patch.object(cli, "load_months", return_value=(market, bills)),
        patch.object(cli, "load_table", side_effect=[*panel, hedges]),
        redirect_stdout(out),
    ):
        cli.main(["check", "funds", "hedges", "factors"])
    count = int(out.getvalue().splitlines()[0].split()[1])
    targets: list[dict[str, float]] = []

    def capture(
        returns: funds.Array, parts: funds.Array, fee: float
    ) -> tuple[funds.Array, funds.Array]:
        assert fee == funds.FUND_COST
        row = {k: float(w) for k, w in zip(NAMES, parts[0], strict=True) if w}
        assert all(np.isclose(w, 1 / len(row)) for w in row.values())
        targets.append(row)
        if len(targets) == 6:
            raise TargetsCaptured
        # Shape-only placeholders allow the next target to be inspected.
        return np.zeros(len(parts)), np.zeros(len(parts))

    with (
        patch.object(funds, "funded_returns", side_effect=capture),
        patch.object(funds, "judge", side_effect=AssertionError("unexpected scoring")),
    ):
        try:
            funds.look(market, bills, panel, hedges)
        except TargetsCaptured:
            return count, targets
    raise AssertionError("missing target calls")


def verify() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-conformance", action="store_true")
    options = parser.parse_args()
    observed = {
        "complete": (10, ["AB", "ABCDEFGHIJ"] * 3),
        "missing prior": (10, ["AB", "ABCDEFGHIJ"] + ["B", "ABCDEFGHIJ"] * 2),
        "missing current": (10, ["B", "BCDEFGHIJ"] * 3),
    }
    failures = []
    for case, baseline in observed.items():
        count, targets = inspect_targets(case)
        actual = count, ["".join(row) for row in targets]
        print(case, actual)
        expected = (
            (10, ["AB", "ABCDEFGHIJ"] * 3)
            if case == "complete"
            else (9, ["B", "BCDEFGHIJ"] * 3)
        )
        if actual != expected:
            failures.append(case)
        if not options.require_conformance:
            assert actual == baseline
    if options.require_conformance and failures:
        raise SystemExit(f"Eligibility mismatch: {failures}")


if __name__ == "__main__":
    verify()
