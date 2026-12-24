"""Measured corrections to a published dossier, applied together (ADR-497)."""

from pydantic import BaseModel, ConfigDict, Field

from app.research.equity.margin_history import halfway
from app.research.equity.scenario import DossierInputs


class Corrections(BaseModel):
    """Each can only lower a return. Money is in the unit of the dossier's inputs."""

    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)

    cash: float = Field(default=0.0, le=0.0)
    claims: float = Field(default=0.0, ge=0.0)
    margin: float = Field(default=0.0, le=0.0)  # on today's margin and on every final margin
    five_year_average: float | None = None  # replaces the one in margins.json
    why: str = Field(min_length=1)


def correct(inputs: DossierInputs, corrections: Corrections) -> DossierInputs:
    """The same dossier with less cash, more owed and lower margins. Missing cash becomes debt."""
    cash = inputs.cash + corrections.cash
    return DossierInputs.model_validate(
        inputs.model_dump()
        | {
            "cash": max(cash, 0.0),
            "debt": inputs.debt + max(-cash, 0.0),
            "current_margin": inputs.current_margin + corrections.margin,
            "cases": {
                name: case.model_dump()
                | {
                    "claims": case.claims + corrections.claims,
                    "final_margin": case.final_margin + corrections.margin,
                }
                for name, case in inputs.cases.items()
            },
        }
    )


def fade(inputs: DossierInputs, average: float) -> DossierInputs:
    """The base case ending halfway to the average, but never above its own final margin."""
    base = inputs.cases["base"]
    margin = min(base.final_margin, halfway(inputs.current_margin, average))
    cases = {**inputs.cases, "base": base.model_copy(update={"final_margin": margin})}
    return inputs.model_copy(update={"cases": cases})
