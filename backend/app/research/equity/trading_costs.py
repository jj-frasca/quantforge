"""Read-only, one purchase and liquidation of an ADR-489 scenario (ADR-491)."""

from typing import TypedDict

from app.research.equity.scenario import DossierInputs, evaluate


class NetPreview(TypedDict):
    symbol: str
    price_date: str
    price: float
    years: int
    entry_bps: float
    exit_bps: float
    funded_price: float
    assumed_net_index_return: float
    required_net_return: float
    cases: dict[str, dict[str, float]]


def net_preview(inputs: DossierInputs, entry_bps: float, exit_bps: float) -> NetPreview:
    """All dollar values are per share. Hurdles and returns are annual fractions."""
    if not (0 <= entry_bps < 10000 and 0 <= exit_bps < 10000):
        raise ValueError("Expected basis points in [0, 10000)")
    buy = 1 + entry_bps / 10000
    sell = 1 - exit_bps / 10000
    funded = inputs.price * buy
    rows = {}
    for name, gross in evaluate(inputs).items():
        proceeds = gross.value_per_share * sell
        annual = float((proceeds / funded) ** (1 / inputs.years)) - 1
        rows[name] = {
            "gross_annual_return": gross.annual_return,
            "sale_proceeds": proceeds,
            "net_annual_return": annual,
            "net_excess_over_index": annual - inputs.index_return,
            "quoted_price_for_index": gross.price_for_index_return * sell / buy,
            "quoted_price_for_required": gross.price_for_required_return * sell / buy,
        }
    return NetPreview(
        symbol=inputs.symbol,
        price_date=inputs.price_date.isoformat(),
        price=inputs.price,
        years=inputs.years,
        entry_bps=entry_bps,
        exit_bps=exit_bps,
        funded_price=funded,
        assumed_net_index_return=inputs.index_return,
        required_net_return=inputs.required_return,
        cases=rows,
    )
