"""One fixed batch of three ideas from what factories, mines and utilities produce (ADR-530)."""

import numpy as np
import pandas as pd

from app.research.lab.industry_batch import IndustryPanel
from app.research.lab.one_look import END, OneLook, look_once

STARTS = {
    "output_growth": pd.Period("1974-01", "M"),
    "quiet_growth": pd.Period("1974-01", "M"),
    "idle_plant": pd.Period("1977-02", "M"),
}
YEAR, AVERAGE = 12, 60
MIN_INDUSTRIES = 25
REASONS = {
    "output_growth": "Output shows demand before company reports do, and investors notice slowly.",
    "quiet_growth": "Output that has risen more than the share price is news not yet priced.",
    "idle_plant": "Companies stop building when plant stands idle, so profits then recover.",
}


def scores(
    industries: IndustryPanel, output: pd.DataFrame, use: pd.DataFrame
) -> dict[str, pd.DataFrame]:
    """The highest are held. A month's figures are used from the end of the next month."""
    index = industries.value.index
    for frame in (output, use):
        if (np.diff(frame.index.asi8) != 1).any():
            raise ValueError("months must be consecutive")
        if (frame <= 0.0).any(axis=None):
            raise ValueError("figures must be above zero")
    growth = (output / output.shift(YEAR) - 1.0).shift(1, freq="M").reindex(index)
    shares = (1.0 + industries.value[output.columns]).rolling(YEAR).apply(np.prod, raw=True)
    both = growth.notna() & shares.notna()
    quiet = growth.where(both).rank(axis=1) - shares.where(both).rank(axis=1)
    idle = -(use / use.rolling(AVERAGE).mean()).shift(1, freq="M").reindex(index)
    names = industries.value.columns
    return {
        "output_growth": growth.reindex(columns=names),
        "quiet_growth": quiet.reindex(columns=names),
        "idle_plant": idle.reindex(columns=names),
    }


def run_once(industries: IndustryPanel, output: pd.DataFrame, use: pd.DataFrame) -> OneLook:
    industries = industries.until(END)
    if list(output.columns) != list(use.columns):
        raise ValueError("output and capacity use must cover the same industries")
    return look_once(
        industries, scores(industries, output, use), STARTS, list(output.columns), MIN_INDUSTRIES
    )
