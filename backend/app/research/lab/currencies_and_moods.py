"""Countries with a cheap currency (ADR-566) or gloomy consumers (ADR-567), each judged once."""

import numpy as np
import pandas as pd

from app.research.lab.bonds_on_top import OverlayLook
from app.research.lab.follow_americans import thirds_on_top

END = pd.Period("2025-12", "M")
STARTS = {
    "cheap_currencies": pd.Period("1977-06", "M"),
    "gloomy_consumers": pd.Period("1988-01", "M"),
}
FIVE_YEARS = 60
# A real exchange rate needs consumer prices. Australia and New Zealand publish those only once a
# quarter. The confidence figures are smoothed, so the newest months can still change.
PUBLISHED = 4

REASONS = {
    "cheap_currencies": "A cheap currency helps exporters, and tends to rise again.",
    "gloomy_consumers": "Shares are cheap when people expect the worst, and recover with the mood.",
}


def scores(idea: str, figures: pd.DataFrame) -> pd.DataFrame:
    """Each month's end, once published: how far a figure has fallen.

    An exchange rate is compared with the one of five years before, in logs. Confidence is compared
    with its average over the five years before.
    """
    whole = pd.period_range(figures.index[0], figures.index[-1], freq="M")
    if not whole.equals(figures.index):
        raise ValueError("months must be consecutive")
    if idea == "cheap_currencies":
        fall = -np.log(figures / figures.shift(FIVE_YEARS))
    else:
        fall = figures.shift(1).rolling(FIVE_YEARS).mean() - figures
    return fall.shift(PUBLISHED, freq="M")


def look(
    idea: str, market: pd.Series, bills: pd.Series, countries: pd.DataFrame, figures: pd.DataFrame
) -> OverlayLook:
    """Monthly returns in dollars; a higher figure means a dearer currency or a better mood."""
    span = pd.period_range(STARTS[idea], END, freq="M")
    return thirds_on_top(idea, scores(idea, figures), span, market, bills, countries)
