"""Four ideas that time the market by what forecasters and banks say, judged once (ADR-534)."""

from collections.abc import Mapping

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import holm, one_sided_p
from app.research.lab.timing_batch import excess_returns

END = pd.Period("2026-10", "M")
ALPHA = 0.05
MORE, LESS = 1.5, 0.5
PAST_SURVEYS = 20

REASONS = {
    "gloomy_forecasts": "Investors want more pay for holding shares when the economy looks weak.",
    "doubted_shares": "Forecasters expect most after shares have risen, and are then let down.",
    "forecasters_disagree": "Investors want more pay when nobody agrees on what comes next.",
    "easier_loans": "Cheaper credit reaches profits slowly.",
}
STARTS = {
    "gloomy_forecasts": pd.Period("1957-02", "M"),
    "doubted_shares": pd.Period("1962-08", "M"),
    "forecasters_disagree": pd.Period("1957-02", "M"),
    "easier_loans": pd.Period("1990-07", "M"),
}


def _against_its_past(answers: pd.Series) -> pd.Series:
    """This survey's answer less the middle of the last 20 surveys that had one."""
    if not answers.index.is_monotonic_increasing:
        raise ValueError("the surveys are not in order of time")
    known = answers.dropna()
    return known - known.shift(1).rolling(PAST_SURVEYS).median()


def _shares(more: pd.Series, months: pd.PeriodIndex, late: int) -> pd.Series:
    """The share chosen at each month's end, from the newest survey published by then."""
    choice = pd.Series(np.where(more, MORE, LESS), index=more.index + late)
    return choice.reindex(months, method="ffill")


def shares(forecasts: pd.DataFrame, tightening: pd.Series, months: pd.PeriodIndex) -> pd.DataFrame:
    """`forecasts` is indexed by survey month and `tightening` by the last month of the quarter.

    The June and December forecasts are often printed early in the next month, so they are used
    from its end. The banks' survey is printed inside the quarter it is named after.
    """
    output = _against_its_past(forecasts["output"]).dropna()
    prices = _against_its_past(forecasts["prices"]).dropna()
    spread = _against_its_past(forecasts["spread"]).dropna()
    return pd.DataFrame(
        {
            "gloomy_forecasts": _shares(output < 0.0, months, 1),
            "doubted_shares": _shares(prices < 0.0, months, 1),
            "forecasters_disagree": _shares(spread > 0.0, months, 1),
            "easier_loans": _shares(tightening < 0.0, months, 0),
        }
    )


class SurveyResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    middle: str
    average_share: float
    changes: int
    yearly_vs_market: float
    yearly_vs_matched: float
    p_vs_market: float
    p_vs_matched: float
    adjusted_p: float
    first_half_vs_matched: float
    second_half_vs_matched: float
    since_2004_vs_matched: float
    supported: bool


class SurveyLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    end: str
    ideas: dict[str, SurveyResult]


def _yearly(gap: pd.Series) -> float:
    return float(gap.mean() * 12.0)


def look(
    market: pd.Series,
    bills: pd.Series,
    chosen: pd.DataFrame,
    starts: Mapping[str, pd.Period] = STARTS,
) -> SurveyLook:
    """`market` and `bills` are monthly total returns. ADR-536 uses this test again."""
    if market.index[-1] < END:
        raise ValueError("the monthly returns end too early")
    market, bills, chosen = market.loc[:END], bills.loc[:END], chosen.loc[:END]
    found: dict[str, dict[str, float | int | str]] = {}
    worst: list[float] = []
    for idea, start in starts.items():
        share = chosen[idea].loc[start - 1 :]
        if share.isna().any():
            raise ValueError(f"{idea}: a month has no survey to use")
        net = excess_returns(share, market.loc[start - 1 :], bills.loc[start - 1 :]).loc[start:]
        plain = (market - bills).loc[start:]
        average = float(share.iloc[:-1].mean())
        matched = net - average * plain
        half = len(net) // 2
        p_market, p_matched = one_sided_p(net - plain), one_sided_p(matched)
        worst.append(max(p_market, p_matched))
        found[idea] = {
            "start": str(start),
            "middle": str(net.index[half - 1]),
            "average_share": average,
            "changes": int((share.iloc[:-1].diff().dropna() != 0.0).sum()),
            "yearly_vs_market": _yearly(net - plain),
            "yearly_vs_matched": _yearly(matched),
            "p_vs_market": p_market,
            "p_vs_matched": p_matched,
            "first_half_vs_matched": _yearly(matched.iloc[:half]),
            "second_half_vs_matched": _yearly(matched.iloc[half:]),
            "since_2004_vs_matched": _yearly(matched.loc["2004-01":]),
        }
    ideas = {
        idea: SurveyResult.model_validate(
            {
                **values,
                "adjusted_p": p,
                "supported": p <= ALPHA
                and float(values["first_half_vs_matched"]) > 0.0
                and float(values["second_half_vs_matched"]) > 0.0,
            }
        )
        for (idea, values), p in zip(found.items(), holm(worst), strict=True)
    }
    return SurveyLook(end=str(END), ideas=ideas)
