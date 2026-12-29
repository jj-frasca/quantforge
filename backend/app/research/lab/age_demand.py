"""One idea: demand that follows from the ages of people already alive (ADR-531)."""

from collections.abc import Sequence

import numpy as np
import pandas as pd

from app.research.lab.industry_batch import IndustryPanel
from app.research.lab.one_look import END, OneLook, look_once

START = pd.Period("1957-01", "M")
MIN_INDUSTRIES = 20
# The survey's groups by the age of the head of the household: first age, and the five-year groups in it.
HEADS = {20: 1, 25: 2, 35: 2, 45: 2, 55: 2, 65: 2, 75: 1}
OLDEST = 75
REASONS = {
    "ageing_demand": "Births fix demand years ahead, but investors look only a few years forward."
}


def by_five(people: pd.DataFrame) -> pd.DataFrame:
    """People in five-year groups, with everybody from 75 in the last one."""
    if (np.diff(people.index) != 1).any():
        raise ValueError("years must be consecutive")
    if not (people > 0.0).all(axis=None):
        raise ValueError("counts must be above zero")
    groups = people.loc[:, people.columns < OLDEST].copy()
    groups[OLDEST] = people.loc[:, people.columns >= OLDEST].sum(axis=1)
    return groups


def look_ahead(groups: pd.DataFrame, steps: int) -> pd.DataFrame:
    """People `steps` times five years later, if each group fares as it did in the last five years.

    The youngest group is not born yet and stays as it is. The ideas never use it.
    """

    def younger(frame: pd.DataFrame) -> pd.DataFrame:
        moved = frame.shift(1, axis=1)
        moved[OLDEST] += frame[OLDEST]
        moved[frame.columns[0]] = frame[frame.columns[0]]
        return moved

    kept = groups / younger(groups).shift(5)
    ahead = groups
    for _ in range(steps):
        ahead = younger(ahead) * kept
    return ahead


def heads(groups: pd.DataFrame) -> pd.DataFrame:
    """People in the survey's age groups."""
    return pd.DataFrame(
        {
            first: groups[[first + 5 * n for n in range(parts)]].sum(axis=1)
            for first, parts in HEADS.items()
        }
    )


def demand_growth(people: pd.DataFrame, spending: pd.DataFrame) -> pd.DataFrame:
    """Growth of each industry's demand from five to ten years after each year, by ages alone.

    `spending` is each age group's total in the last year of `people`.
    """
    groups = by_five(people)
    per_person = spending / heads(groups).iloc[-1]
    near, far = (heads(look_ahead(groups, steps)) @ per_person.T for steps in (1, 2))
    return np.log(far / near).dropna(how="all")


def scores(
    people: pd.DataFrame, spending: pd.DataFrame, months: pd.PeriodIndex, names: Sequence[str]
) -> pd.DataFrame:
    """A year's count is used from the end of the next year. The highest are held."""
    newest = months.year - 1 - (months.month < 12)
    growth = demand_growth(people, spending).reindex(newest).set_axis(months)
    return growth.reindex(columns=names)


def run_once(industries: IndustryPanel, people: pd.DataFrame, spending: pd.DataFrame) -> OneLook:
    industries = industries.until(END)
    index, names = industries.value.index, industries.value.columns
    found = {"ageing_demand": scores(people, spending, index, names)}
    return look_once(
        industries, found, {"ageing_demand": START}, list(spending.index), MIN_INDUSTRIES
    )
