"""Scenario returns for one company against an index hurdle (ADR-489).

Owner earnings are before interest and after stock compensation, so shares stay flat and debt is
charged once. Cash accumulates at no interest and buybacks are not modelled. The cases are assumptions, never forecasts, and carry no probabilities.
"""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", allow_inf_nan=False)


class Case(_Strict):
    revenue_growth: float = Field(gt=-1.0)
    final_margin: float = Field(lt=1.0)
    exit_multiple: float = Field(ge=0.0)
    claims: float = Field(ge=0.0)
    why: str = ""


class DossierInputs(_Strict):
    """Money and shares in one consistent unit (for example millions)."""

    symbol: str
    price: float = Field(gt=0.0)
    price_date: date
    shares: float = Field(gt=0.0)
    cash: float = Field(ge=0.0)
    debt: float = Field(ge=0.0)
    after_tax_interest: float = Field(ge=0.0)  # a year, on the debt above
    revenue: float = Field(gt=0.0)
    current_margin: float = Field(lt=1.0)
    years: int = Field(ge=1, le=5)
    index_return: float = Field(gt=-1.0)
    required_return: float = Field(gt=-1.0)
    cases: dict[str, Case] = Field(min_length=1)

    @model_validator(mode="after")
    def _debt_has_interest(self) -> "DossierInputs":
        if self.debt > 0.0 and self.after_tax_interest == 0.0:
            raise ValueError(
                "debt needs its after-tax interest; owner earnings are before interest"
            )
        return self


class CaseResult(_Strict):
    owner_earnings: list[float]
    value_per_share: float
    annual_return: float
    excess_over_index: float
    price_for_index_return: float
    price_for_required_return: float
    exit_multiple_needed: float | None


def _evaluate(inputs: DossierInputs, case: Case) -> CaseResult:
    n = inputs.years
    step = (case.final_margin - inputs.current_margin) / n
    earnings = [
        inputs.revenue * (1 + case.revenue_growth) ** t * (inputs.current_margin + step * t)
        for t in range(1, n + 1)
    ]
    cash = inputs.cash - inputs.debt - case.claims
    cash += sum(earnings) - n * inputs.after_tax_interest
    value = max(0.0, case.exit_multiple * max(0.0, earnings[-1]) + cash) / inputs.shares
    annual = float((value / inputs.price) ** (1 / n)) - 1
    target = inputs.price * inputs.shares * (1 + inputs.required_return) ** n
    return CaseResult(
        owner_earnings=earnings,
        value_per_share=value,
        annual_return=annual,
        excess_over_index=annual - inputs.index_return,
        price_for_index_return=value / (1 + inputs.index_return) ** n,
        price_for_required_return=value / (1 + inputs.required_return) ** n,
        exit_multiple_needed=(target - cash) / earnings[-1] if earnings[-1] > 0 else None,
    )


def evaluate(inputs: DossierInputs) -> dict[str, CaseResult]:
    return {name: _evaluate(inputs, case) for name, case in inputs.cases.items()}
