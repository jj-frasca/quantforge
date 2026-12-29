"""Three ideas about the days of planned announcements, judged once on later years (ADR-533)."""

from collections.abc import Collection, Mapping
from dataclasses import dataclass
from datetime import date

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.calendar_batch import DayPanel, monthly, monthly_net
from app.research.lab.industry_batch import holm, one_sided_p

Mask = npt.NDArray[np.bool_]
Array = npt.NDArray[np.float64]
Dates = Mapping[str, Collection[date]]

END = pd.Period("2026-10", "M")
ALPHA = 0.05
MORE, LESS = 1.5, 0.5
# Sessions since the last meeting that fall in weeks 0, 2, 4 and 6 of the Fed's cycle.
EVEN_WEEKS = (range(0, 4), range(9, 14), range(19, 24), range(29, 34))


@dataclass(frozen=True)
class Idea:
    known_from: pd.Period
    start: pd.Period
    why: str


IDEAS = {
    "fed_day": Idea(
        pd.Period("1994-03", "M"),
        pd.Period("2011-04", "M"),
        "Investors want to be paid for holding shares into a Fed decision.",
    ),
    "report_days": Idea(
        pd.Period("2003-01", "M"),
        pd.Period("2010-01", "M"),
        "The same, for the reports on jobs and consumer prices.",
    ),
    "fed_weeks": Idea(
        pd.Period("1994-03", "M"),
        pd.Period("2017-01", "M"),
        "News from the Fed reaches investors every second week after a meeting.",
    ),
}

REASONS = {name: idea.why for name, idea in IDEAS.items()}


def _as_days(days: Collection[date]) -> npt.NDArray[np.datetime64]:
    return np.array(sorted(days), dtype="datetime64[D]")


def _even_week(panel: DayPanel, meetings: npt.NDArray[np.datetime64]) -> Mask:
    after = np.searchsorted(meetings, panel.days, side="right")
    if after.max() == len(meetings):
        raise ValueError("the next meeting after the last day is missing")
    before_first = after == 0
    since = panel.sessions(meetings[np.maximum(after - 1, 0)], panel.days)
    until = panel.sessions(panel.days, meetings[after])
    even = np.isin(since, [day for week in EVEN_WEEKS for day in week]) | (until == 1)
    return np.asarray(even & ~before_first, dtype=np.bool_)


def shares(panel: DayPanel, dates: Dates) -> dict[str, pd.Series]:
    """The part of the money in the market each day. It is chosen at the close before."""
    fed = _as_days(dates["fed"])
    reports = _as_days({*dates["jobs"], *dates["cpi"]} - set(dates["fed"]))
    chosen = {
        "fed_day": np.where(np.isin(panel.days, fed), MORE, 1.0),
        "report_days": np.where(np.isin(panel.days, reports), MORE, 1.0),
        "fed_weeks": np.where(_even_week(panel, fed), MORE, LESS),
    }
    return {idea: pd.Series(values, index=panel.index) for idea, values in chosen.items()}


class AnnouncementResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    middle: str
    days_held_more: int
    average_share: float
    yearly_vs_market: float
    yearly_vs_matched: float
    p_vs_market: float
    p_vs_matched: float
    adjusted_p: float
    first_half_vs_matched: float
    second_half_vs_matched: float
    known_years_vs_matched: float
    known_years_p: float
    supported: bool


class AnnouncementLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    end: str
    ideas: dict[str, AnnouncementResult]


def _gaps(
    panel: DayPanel, share: pd.Series, first: pd.Period, last: pd.Period
) -> tuple[pd.Series, pd.Series, float]:
    """Monthly net return less the market, and less the market at the idea's average share."""
    average = float(share.loc[first.start_time : last.end_time].mean())
    net = monthly_net(panel, share, panel.market)
    matched = monthly(average * panel.market + (1.0 - average) * panel.bills)
    return (
        (net - monthly(panel.market)).loc[first:last],
        (net - matched).loc[first:last],
        average,
    )


def _yearly(gap: pd.Series) -> float:
    return float(gap.mean() * 12.0)


def look(panel: DayPanel, dates: Dates) -> AnnouncementLook:
    if panel.index[-1].to_period("M") < END:
        raise ValueError("the daily returns end too early")
    panel = panel.until(END)
    found: dict[str, dict[str, float | int | str]] = {}
    worst: list[float] = []
    for name, share in shares(panel, dates).items():
        idea = IDEAS[name]
        market, matched, average = _gaps(panel, share, idea.start, END)
        _, known, _ = _gaps(panel, share, idea.known_from, idea.start - 1)
        half = len(matched) // 2
        p_market, p_matched = one_sided_p(market), one_sided_p(matched)
        worst.append(max(p_market, p_matched))
        found[name] = {
            "start": str(idea.start),
            "middle": str(matched.index[half - 1]),
            "days_held_more": int((share.loc[idea.start.start_time :] == MORE).sum()),
            "average_share": average,
            "yearly_vs_market": _yearly(market),
            "yearly_vs_matched": _yearly(matched),
            "p_vs_market": p_market,
            "p_vs_matched": p_matched,
            "first_half_vs_matched": _yearly(matched.iloc[:half]),
            "second_half_vs_matched": _yearly(matched.iloc[half:]),
            "known_years_vs_matched": _yearly(known),
            "known_years_p": one_sided_p(known),
        }
    ideas = {
        name: AnnouncementResult.model_validate(
            {
                **values,
                "adjusted_p": p,
                "supported": p <= ALPHA
                and float(values["first_half_vs_matched"]) > 0.0
                and float(values["second_half_vs_matched"]) > 0.0,
            }
        )
        for (name, values), p in zip(found.items(), holm(worst), strict=True)
    }
    return AnnouncementLook(end=str(END), ideas=ideas)
