"""Which industry a company belongs to, and which month's end may use its filing (ADR-503)."""

import re
from collections.abc import Iterator

import pandas as pd

NOT_COMPANIES = (6189, 6770)  # Asset-backed trusts and blank-cheque shells.


def industry_ranges(text: str) -> Iterator[tuple[int, int, str]]:
    """Code ranges of Ken French's 49 industries. The last industry is everything else."""
    name = ""
    for line in text.splitlines():
        if head := re.match(r"\s*\d{1,2}\s+(\S+)\s+\S", line):
            name = head[1]
        elif span := re.match(r"\s+(\d{4})-(\d{4})", line):
            yield int(span[1]), int(span[2]), name


def industry_of(codes: pd.Series, text: str) -> pd.Series:
    ranges = list(industry_ranges(text))
    names = pd.Series("Other", index=codes.index)
    for low, high, name in ranges:
        names[codes.between(low, high)] = name
    return names[~codes.isin(NOT_COMPANIES)]


def decision_month(filed: pd.Series) -> pd.Series:
    """The month whose end may use a filing. One from the last weekday on counts a month later."""
    month = filed.dt.to_period("M")
    last = month.dt.end_time.dt.normalize()
    last_weekday = last - pd.to_timedelta((last.dt.weekday - 4).clip(lower=0), unit="D")
    return month + (filed >= last_weekday).astype(int)
