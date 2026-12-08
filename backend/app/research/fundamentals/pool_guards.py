"""Consolidation guards that withhold value/combined on flagged pool rows (ADR-436/439/446)."""

from collections.abc import Callable

from app.research.fundamentals.record import FundamentalRecord

NON_OPERATING_NET_INCOME_FLAG = "non_operating_net_income"


def withhold_value(
    records: list[FundamentalRecord],
    predicate: Callable[[FundamentalRecord], bool],
    flag: str,
) -> tuple[list[FundamentalRecord], int]:
    """Clear value/combined and add `flag` on rows matching `predicate`; idempotent."""
    out: list[FundamentalRecord] = []
    changed = 0
    for r in records:
        if predicate(r) and (flag not in r.flags or r.value_score is not None):
            flags = r.flags if flag in r.flags else (*r.flags, flag)
            r = FundamentalRecord.model_validate(
                {**r.model_dump(), "value_score": None, "combined_score": None, "flags": flags}
            )
            changed += 1
        out.append(r)
    return out, changed


def non_operating_net_income(record: FundamentalRecord) -> bool:
    """Flags potentially non-operating net income in FINDING-368's measured class."""
    history = record.flow_fact_history
    if not history or history[-1].facts is None:
        return False
    facts = history[-1].facts
    if facts.revenue is None or facts.net_income is None or facts.operating_income is None:
        return False
    if record.sic_code is None or record.sic_code.startswith("6"):
        return False
    if facts.net_income.row.get("end") != facts.operating_income.row.get("end"):
        return False
    revenue, ni, oi = (
        facts.revenue.row.get("val"),
        facts.net_income.row.get("val"),
        facts.operating_income.row.get("val"),
    )
    if not (
        isinstance(revenue, int | float)
        and isinstance(ni, int | float)
        and isinstance(oi, int | float)
    ) or any(isinstance(v, bool) for v in (revenue, ni, oi)):
        return False
    return revenue > 0 and ni / revenue > 0.5 and ni > 1.5 * max(oi, 0.0)


def withhold_non_operating_net_income(
    records: list[FundamentalRecord],
) -> tuple[list[FundamentalRecord], int]:
    return withhold_value(records, non_operating_net_income, NON_OPERATING_NET_INCOME_FLAG)
