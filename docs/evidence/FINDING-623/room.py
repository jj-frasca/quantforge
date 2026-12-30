"""How much lower could sales growth and margin be? (FINDING-623)

From backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-623/room.py

Every input stays as published except the one being moved.
"""

import json
from collections.abc import Callable
from pathlib import Path

from app.research.equity.scenario import DossierInputs, evaluate

EQUITY = Path(__file__).resolve().parents[2] / "equity"
PAGES = ("HRB-2026-12-23", "FAF-2026-12-24", "LOPE-2026-12-23", "PRGS-2026-12-23")
# Slow growth seen in the findings; First American's is an assumption.
SLOW = {"HRB": 0.008, "FAF": 0.0, "LOPE": 0.02, "PRGS": -0.0084}
# Ten fiscal years; Grand Canyon only since it stopped running the university.
FIRST = {"HRB": "2017", "FAF": "2016", "LOPE": "2019", "PRGS": "2016"}
TARGETS = {"10 %": 0.10, "8 %": 0.08, "Treasury 4.86 %": 0.0486}


def base_return(raw: dict, field: str, value: float, **more: float) -> float:
    changed = json.loads(json.dumps(raw))
    changed["cases"]["base"].update({field: value, **more})
    result = evaluate(DossierInputs.model_validate(changed))
    return result["base"].annual_return


def solve(
    value_at: Callable[[float], float], target: float, low: float, high: float
) -> float:
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if value_at(middle) < target else (low, middle)
    return (low + high) / 2


def main() -> None:
    for page in PAGES:
        raw = json.loads((EQUITY / page / "inputs.json").read_text())
        base = raw["cases"]["base"]
        for field, low, high in (
            ("revenue_growth", -0.5, 0.5),
            ("final_margin", 0.001, 0.6),
            ("exit_multiple", 1.0, 40.0),
        ):
            now = base_return(raw, field, base[field])
            needed = {
                name: solve(lambda v, f=field: base_return(raw, f, v), t, low, high)
                for name, t in TARGETS.items()
            }
            shown = ", ".join(f"{name}: {v:.4f}" for name, v in needed.items())
            if field == "final_margin":
                room = needed["10 %"]
            print(
                f"{page.split('-')[0]} {field} {base[field]} returns {now:.3f}; {shown}"
            )
        history = json.loads((EQUITY / page / "margins.json").read_text())["annual"]
        name = page.split("-")[0]
        years = [v for k, v in sorted(history.items()) if k >= FIRST[name]]
        enough = sum(v >= room for v in years)
        weak = sum(sorted(years[-5:])[:2]) / 2
        both = base_return(raw, "final_margin", weak, revenue_growth=SLOW[name])
        print(
            f"{name} margin of {room:.1%} reached in {enough} of {len(years)} years; "
            f"weak margin {weak:.1%} with growth {SLOW[name]:.1%}: {both:+.1%} a year"
        )


if __name__ == "__main__":
    main()
