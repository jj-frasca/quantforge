"""Known corrections applied together, never to a published file (ADR-497)."""

import json
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st
from pydantic import ValidationError

from app.research.equity.corrections import Corrections, correct, fade
from app.research.equity.scenario import DossierInputs, evaluate

EQUITY = Path(__file__).resolve().parents[3] / "docs" / "equity"


def _inputs(**changes: Any) -> DossierInputs:
    return DossierInputs.model_validate(
        {
            "symbol": "XYZ",
            "price_date": "2026-12-23",
            "price": 10,
            "shares": 10,
            "cash": 30,
            "debt": 40,
            "after_tax_interest": 2,
            "revenue": 100,
            "current_margin": 0.12,
            "years": 3,
            "index_return": 0.08,
            "required_return": 0.1,
            "cases": {
                name: {
                    "revenue_growth": 0.02,
                    "final_margin": margin,
                    "exit_multiple": 10,
                    "claims": 1,
                }
                for name, margin in (("bear", 0.08), ("base", 0.13), ("bull", 0.16))
            },
        }
        | changes
    )


def test_each_correction_reaches_its_own_input() -> None:
    fixed = correct(_inputs(), Corrections(cash=-10, claims=5, margin=-0.01, why="x"))
    assert (fixed.cash, fixed.debt) == (20, 40)
    assert fixed.current_margin == pytest.approx(0.11)
    assert [c.claims for c in fixed.cases.values()] == [6, 6, 6]
    assert [c.final_margin for c in fixed.cases.values()] == pytest.approx([0.07, 0.12, 0.15])


@pytest.mark.parametrize("own", [{}, {"debt": 0, "after_tax_interest": 0}])
def test_more_cash_than_there_was_becomes_a_claim(own: dict[str, Any]) -> None:
    before = _inputs(**own)
    fixed = correct(before, Corrections(cash=-50, claims=5, why="x"))
    assert (fixed.cash, fixed.debt) == (0, before.debt)
    assert [c.claims for c in fixed.cases.values()] == [26, 26, 26]


@given(st.floats(-60, 0), st.floats(0, 60), st.floats(-0.05, 0), st.floats(0, 0.3))
def test_no_correction_can_raise_a_return(cash, claims, margin, average) -> None:
    before = _inputs()
    after = fade(
        correct(before, Corrections(cash=cash, claims=claims, margin=margin, why="x")), average
    )
    old, new = evaluate(before), evaluate(after)
    assert all(new[k].annual_return <= old[k].annual_return + 1e-12 for k in old)


@pytest.mark.parametrize("bad", [{"cash": 1}, {"claims": -1}, {"margin": 0.01}, {"why": ""}])
def test_a_correction_that_helps_or_gives_no_reason_is_refused(bad: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Corrections.model_validate({"why": "x"} | bad)


def test_fade_lowers_only_the_base_case_and_never_raises_it() -> None:
    faded = fade(_inputs(), 0.06)
    assert [c.final_margin for c in faded.cases.values()] == pytest.approx([0.08, 0.09, 0.16])
    assert fade(_inputs(), 0.20).cases["base"].final_margin == 0.13


@pytest.mark.parametrize(
    "path", sorted(EQUITY.glob("*/corrections.json")), ids=lambda p: p.parent.name
)
def test_every_saved_correction_can_be_applied(path: Path) -> None:
    saved = Corrections.model_validate_json(path.read_text())
    for source in path.parent.glob("inputs*.json"):
        assert evaluate(correct(DossierInputs.model_validate_json(source.read_text()), saved))
    assert json.loads(path.read_text()).keys() - {"why"}
