"""Consolidation guards that withhold value/combined on flagged pool rows (ADR-436/439)."""

from collections.abc import Callable

from app.research.fundamentals.record import FundamentalRecord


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
