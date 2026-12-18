"""Invented outgoing-lot closing-mark contract; no sources, ranks or GP evaluation."""

import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

from app.data.total_returns import Step
from app.research.cross_sectional.adr480_inputs import (
    carried_shares,
    month_end,
    total_return_panel,
)
from app.research.cross_sectional.preregistered_account import (
    annual_buy_and_hold_returns,
)


def step(key: str, after: str, by: str, gross: float) -> Step:
    span = (int(by[:4]) - int(after[:4])) * 12 + int(by[5:]) - int(after[5:])
    return Step(
        key, after, by, span, gross, 1.0, 0.0, 0.0, False, ("gap",) if span > 1 else ()
    )


def run() -> dict[str, object]:
    months = [str(m) for m in pd.period_range("2012-06", "2013-08", freq="M")]
    others = [f"C{i:02d}" for i in range(19)]
    schedules = [(month_end("2012-06"), ["X", *others]), (month_end("2013-06"), others)]
    common = {
        key: [step(key, a, b, 0.0) for a, b in zip(months, months[1:])]
        for key in others
    }
    before = [step("X", a, b, 0.0) for a, b in zip(months[:11], months[1:12])]
    cases = {
        "missing_june": [
            *before,
            step("X", "2013-05", "2013-07", 0.2),
            step("X", "2013-07", "2013-08", 0.0),
        ],
        "observed_june": [
            *before,
            step("X", "2013-05", "2013-06", 0.2),
            step("X", "2013-06", "2013-07", 0.0),
            step("X", "2013-07", "2013-08", 0.0),
        ],
    }
    output = {}
    for label, path in cases.items():
        panel = total_return_panel({**common, "X": path})
        carries = carried_shares(panel, schedules)
        assert max(carries.values()) < 0.02
        assert not panel.events and not panel.fallbacks
        try:
            net = annual_buy_and_hold_returns(
                panel.prices, schedules, cost_rate=0.001, terminal_events=panel.events
            )
        except ValueError as exc:
            output[label] = {
                "refused": True,
                "reason": str(exc),
                "carried_share": carries,
            }
        else:
            output[label] = {
                "refused": False,
                "carried_share": carries,
                "june_net": float(net.loc[month_end("2013-06")]),
                "july_net": float(net.loc[month_end("2013-07")]),
                "x_june_index": float(panel.prices.loc[month_end("2013-06"), "X"]),
                "x_july_index": float(panel.prices.loc[month_end("2013-07"), "X"]),
            }
    control = output["observed_june"]
    assert not control["refused"]
    assert abs(control["june_net"] - (0.01 - 0.001 * (2 * 0.06 / 1.01))) < 1e-14
    missing = output["missing_june"]
    if not missing["refused"]:
        assert abs(missing["june_net"] + 0.0001) < 1e-14
        assert missing["july_net"] == 0.0
    paths = (
        "backend/app/data/total_returns.py",
        "backend/app/research/cross_sectional/adr480_inputs.py",
        "backend/app/research/cross_sectional/preregistered_account.py",
        "docs/adr/ADR-480-adr454-rule-on-month-end-returns.md",
        "docs/evidence/ADR-480/implementation.md",
    )
    return {
        "source_sha256": {
            p: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths
        },
        "cases": output,
        "closing_mark_contract_conforms": bool(missing["refused"]),
        "constructed_configurations": 2,
        "economic_trials": 0,
        "untouched_market_windows": 0,
    }


if __name__ == "__main__":
    receipt = run()
    print(json.dumps(receipt, indent=2, sort_keys=True))
    if "--require-conformance" in sys.argv:
        assert receipt["closing_mark_contract_conforms"], (
            "outgoing lot liquidated at unobserved June mark"
        )
