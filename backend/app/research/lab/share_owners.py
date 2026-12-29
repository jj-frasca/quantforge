"""Four ideas that time the market by who owns shares and how many are sold (ADR-536)."""

import numpy as np
import pandas as pd

from app.research.lab.survey_timing import LESS, MORE

START = pd.Period("1963-04", "M")
PAST_QUARTERS = 40
MONTHS_LATE = 3

REASONS = {
    "households_out": "When households hold few shares, there are more buyers left.",
    "households_selling": "Households sell after falls, when shares are cheap.",
    "few_new_shares": "Companies sell shares when they are dear and buy them back when cheap.",
    "little_margin": "Shares bought with borrowed money must be sold in a fall.",
}
STARTS = dict.fromkeys(REASONS, START)


def levels(accounts: pd.DataFrame) -> pd.DataFrame:
    """`accounts` is indexed by the last month of each quarter. A low level favours shares."""
    if not (np.diff(accounts.index.asi8) == 3).all():
        raise ValueError("a quarter is missing")
    year = accounts[["bought", "issued"]].rolling(4).sum()
    return pd.DataFrame(
        {
            "households_out": accounts["held"],
            "households_selling": year["bought"] / accounts["owned"],
            "few_new_shares": year["issued"] / accounts["worth"],
            "little_margin": accounts["margin"] / accounts["worth"],
        }
    )


def shares(accounts: pd.DataFrame, months: pd.PeriodIndex) -> pd.DataFrame:
    """The share chosen at each month's end. The accounts are printed ten weeks after the quarter."""
    level = levels(accounts)
    middle = level.shift(1).rolling(PAST_QUARTERS).median()
    chosen = pd.DataFrame(
        np.where(level < middle, MORE, LESS), index=level.index + MONTHS_LATE, columns=level.columns
    ).where((level.notna() & middle.notna()).to_numpy())
    return chosen.reindex(months, method="ffill")
