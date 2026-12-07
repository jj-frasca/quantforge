"""ADR-439: withhold value on pool rows whose latest stored flow fact is not annual."""

from app.data.fundamentals import _annual_duration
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
    out: list[FundamentalRecord] = []
    changed = 0
    for r in records:
        if _latest_flow_out_of_band(r) and (
            OUT_OF_BAND_LATEST_FLOW_FLAG not in r.flags or r.value_score is not None
        ):
            flags = (
                r.flags
                if OUT_OF_BAND_LATEST_FLOW_FLAG in r.flags
                else (*r.flags, OUT_OF_BAND_LATEST_FLOW_FLAG)
            )
            r = FundamentalRecord.model_validate(
                {**r.model_dump(), "value_score": None, "combined_score": None, "flags": flags}
            )
            changed += 1
        out.append(r)
    return out, changed
