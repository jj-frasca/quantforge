"""ADR-439: withhold value on pool rows whose latest stored flow fact is not annual."""

from app.data.fundamentals import _annual_duration
from app.research.fundamentals.pool_guards import withhold_value
from app.research.fundamentals.record import FundamentalRecord

OUT_OF_BAND_LATEST_FLOW_FLAG = "out_of_band_latest_flow"


def _latest_flow_out_of_band(record: FundamentalRecord) -> bool:
    history = record.flow_fact_history
    if not history or history[-1].facts is None:
        return False
    facts = history[-1].facts
    return any(
        fact is not None and not _annual_duration(dict(fact.row))
        for fact in (facts.revenue, facts.net_income, facts.eps)
    )


def withhold_out_of_band_latest_flow(
    records: list[FundamentalRecord],
) -> tuple[list[FundamentalRecord], int]:
    """Flags potentially quarter-based carry-over rows the ADR-437 parser cannot produce."""
    return withhold_value(records, _latest_flow_out_of_band, OUT_OF_BAND_LATEST_FLOW_FLAG)
