"""Two ideas about industries that sell to governments or abroad (ADR-532)."""

from collections.abc import Sequence

import numpy as np
import pandas as pd

from app.research.lab.industry_batch import IndustryPanel
from app.research.lab.linked_industries import GROUPS, PRINTED
from app.research.lab.one_look import END, OneLook, look_once

STARTS = {
    "state_customers": pd.Period("1975-01", "M"),
    "weak_dollar": pd.Period("1980-01", "M"),
}
MIN_INDUSTRIES = 30
# The first and last month-ends with a Democrat as president.
DEMOCRATS = (
    ("1977-01", "1980-12"),
    ("1993-01", "2000-12"),
    ("2009-01", "2016-12"),
    ("2021-01", "2024-12"),
)
REASONS = {
    "state_customers": "Investors expect too little of public spending under Democrats, and too much under Republicans.",
    "weak_dollar": "A cheaper dollar helps exporters for a long time, and investors notice slowly.",
}


def democrat(months: pd.PeriodIndex) -> pd.Series:
    terms = [(months >= pd.Period(a, "M")) & (months <= pd.Period(b, "M")) for a, b in DEMOCRATS]
    return pd.Series(np.any(terms, axis=0), months)


def shares(buyers: pd.DataFrame, kind: str, months: pd.PeriodIndex) -> pd.DataFrame:
    """The part of each industry's sales that goes to `kind`, from the last table printed."""
    wide = buyers.assign(part=buyers[kind] / buyers["total"]).pivot(
        index="table", columns="group", values="part"
    )
    if kind == "abroad":  # the first table prints exports only after imports are taken off
        wide.loc[min(PRINTED)] = np.nan
    wide.index = pd.PeriodIndex([f"{PRINTED[year]}-12" for year in wide.index], freq="M")
    found = pd.DataFrame({name: wide[g] for g, names in GROUPS.items() for name in names})
    everything = found.index.union(months)
    return found.reindex(everything).ffill().reindex(months)


def scores(
    buyers: pd.DataFrame, dollar: pd.Series, months: pd.PeriodIndex, names: Sequence[str]
) -> dict[str, pd.DataFrame]:
    """The highest are held. `dollar` is its change over the 12 months that end with each month."""
    sign = democrat(months).map({True: 1.0, False: -1.0})
    fall = -np.sign(dollar.reindex(months))
    found = {
        "state_customers": shares(buyers, "government", months).mul(sign, axis=0),
        "weak_dollar": shares(buyers, "abroad", months).mul(fall, axis=0),
    }
    return {idea: frame.reindex(columns=names) for idea, frame in found.items()}


def run_once(industries: IndustryPanel, buyers: pd.DataFrame, dollar: pd.Series) -> OneLook:
    industries = industries.until(END)
    index, names = industries.value.index, industries.value.columns
    group = [name for members in GROUPS.values() for name in members]
    return look_once(
        industries, scores(buyers, dollar, index, names), STARTS, group, MIN_INDUSTRIES
    )
