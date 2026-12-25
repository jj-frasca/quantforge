"""Synthetic conformance review only; never read actual ADR-479 or GP input."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path

from app.data.total_returns import Step
from app.research.cross_sectional.adr480_inputs import (
    carried_shares,
    month_end,
    total_return_panel,
)
from app.research.cross_sectional.preregistered_account import (
    annual_buy_and_hold_returns,
)


def step(after: str, by: str, gross: float | None, *, ending: bool = False) -> Step:
    months = (int(by[:4]) - int(after[:4])) * 12 + int(by[5:]) - int(after[5:])
    return Step("invented", after, by, months, gross, 1.0, 0.0, 0.0, ending, ())


def run(
    last_mark: str | None,
    july_return: float,
    cost: float,
    formation_month: str = "2012-05",
) -> dict[str, float]:
    months = ["2012-05", "2012-06", "2012-07", "2012-08"]
    a = []
    for after, by in itertools.pairwise(months):
        if after == last_mark:
            a.append(step(after, by, None, ending=True))
            break
        a.append(step(after, by, 0.0))
    b = [
        step(after, by, july_return if by == "2012-07" else 0.0)
        for after, by in itertools.pairwise(months)
    ]
    panel = total_return_panel({"a": a, "b": b})
    net = annual_buy_and_hold_returns(
        panel.prices,
        [(month_end(formation_month), ["a", "b"])],
        cost_rate=cost,
        terminal_events=panel.events,
    )
    return {day.strftime("%Y-%m"): float(value) for day, value in net.items()}


def receipt() -> dict:
    june = run("2012-06", 0.1, 0.001)
    june_gross = run("2012-06", 0.1, 0.0)
    june_entry = run("2012-06", 0.1, 0.001, formation_month="2012-06")
    july = run("2012-07", 0.0, 0.001)
    complete = run(None, 0.0, 0.001)
    panel = total_return_panel(
        {
            "a": [
                step("2012-05", "2012-06", 0.0),
                step("2012-06", "2012-07", None, ending=True),
            ],
            "b": [step("2012-06", "2012-08", 0.0)],
        }
    )
    carry = carried_shares(panel, [(month_end("2012-06"), ["a", "b"])])[2013]
    # Independent algebra: sale of half A + purchase of half B costs c in June;
    # all wealth then participates in B's July return. No account implementation is reused.
    required = {"2012-05": -0.001, "2012-06": -0.001, "2012-07": 0.1, "2012-08": 0.0}
    assert june["2012-06"] == 0.0
    assert abs(june["2012-07"] - (0.05 - 0.001 / 1.05)) < 1e-14
    assert abs(june_gross["2012-07"] - 0.05) < 1e-14
    assert june_entry["2012-06"] == -0.001
    assert june_entry["2012-07"] == june["2012-07"]
    assert july == {
        "2012-05": -0.001,
        "2012-06": 0.0,
        "2012-07": -0.001,
        "2012-08": 0.0,
    }
    assert complete == {
        "2012-05": -0.001,
        "2012-06": 0.0,
        "2012-07": 0.0,
        "2012-08": 0.0,
    }
    assert carry == 1 / 3
    sources = [
        "backend/app/data/total_returns.py",
        "backend/app/research/cross_sectional/adr480_inputs.py",
        "backend/app/research/cross_sectional/preregistered_account.py",
        "docs/adr/ADR-480-adr454-rule-on-month-end-returns.md",
        "docs/evidence/ADR-480/implementation.md",
    ]
    return {
        "scope": "invented inputs only; zero economic trials; no OOS window",
        "source_sha256": {
            p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in sources
        },
        "june_fallback_net_actual": june,
        "june_fallback_net_contract": required,
        "june_fallback_gross_actual": june_gross,
        "june_fallback_formation_at_june_actual": june_entry,
        "july_fallback_net_control": july,
        "complete_net_control": complete,
        "carried_share_actual": carry,
        "carried_share_contract": 1 / 2,
        "contract_conforms": june == required and carry == 1 / 2,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--require-conformance", action="store_true")
    args = parser.parse_args()
    result = receipt()
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.require_conformance:
        assert result["contract_conforms"], (
            "June fallback violates draft sale-month contract"
        )
