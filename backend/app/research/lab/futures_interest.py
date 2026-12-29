"""Three ideas from the weekly reports on who holds futures, judged once (ADR-552)."""

import numpy as np
import pandas as pd

from app.research.backtesting.engine import DEFAULT_COST_RATE
from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.timing_batch import BORROWING_SPREAD

START = pd.Period("2009-01", "M")
WINDOW = 60
YEAR = 12
DELAY = pd.Timedelta(days=7)
LEAST_MARKETS = 15
NOTES = "ten-year notes"

# Reports dated in these spans came out late, because the government was shut or a clearing firm was
# down. They count only after the span.
LATE = (
    ("2013-10-01", "2013-11-08"),
    ("2018-12-24", "2019-03-08"),
    ("2023-01-31", "2023-03-24"),
    ("2025-09-30", "2026-01-15"),
)

REASONS = {
    "commodities_when_interest_grows": "More open contracts show demand before prices do.",
    "notes_when_interest_fades": "Fewer open contracts point to a weaker economy, which helps notes.",
    "notes_when_speculators_are_short": "Speculators who are all short must buy back when they are wrong.",
}

SIZES = {
    "commodities_when_interest_grows": ("DBC", 0.5),
    "notes_when_interest_fades": ("IEF", 1.0),
    "notes_when_speculators_are_short": ("IEF", 1.0),
}


def known_at_month_ends(table: pd.DataFrame, months: pd.PeriodIndex) -> pd.DataFrame:
    """For each month's end, the last row that was public by then. `table` is indexed by day."""
    out = pd.Series(table.index + DELAY, index=table.index)
    for first, last in LATE:
        inside = (table.index >= first) & (table.index <= last)
        out[inside] = np.maximum(out[inside], pd.Timestamp(last))
    rows = {}
    for month in months:
        public = table[(out <= month.end_time).to_numpy()]
        rows[month] = public.ffill().iloc[-1] if len(public) else pd.Series(np.nan, table.columns)
    return pd.DataFrame(rows).T


def signals(positions: pd.DataFrame, months: pd.PeriodIndex) -> pd.DataFrame:
    """1 where an idea holds its fund for the next month, 0 where it does not.

    `positions` has market, day, open_interest, long and short; the last two are speculators'.
    """
    wide = positions.pivot(index="day", columns="market", values="open_interest").astype(float)
    seen = np.log(known_at_month_ends(wide.drop(columns=NOTES), months))
    change = seen - seen.shift(YEAR)
    growth = change.mean(axis=1).where(change.notna().sum(axis=1) >= LEAST_MARKETS)
    notes = positions[positions["market"] == NOTES].set_index("day")
    net = ((notes["long"] - notes["short"]) / notes["open_interest"]).to_frame("net")
    lean = known_at_month_ends(net, months)["net"]
    usual_growth, usual_lean = (data.rolling(WINDOW).median() for data in (growth, lean))
    found = pd.DataFrame(
        {
            "commodities_when_interest_grows": growth > usual_growth,
            "notes_when_interest_fades": growth <= usual_growth,
            "notes_when_speculators_are_short": lean < usual_lean,
        }
    ).astype(float)
    return found.where(usual_growth.notna() & usual_lean.notna())


def look(
    market: pd.Series, bills: pd.Series, positions: pd.DataFrame, funds: pd.DataFrame
) -> OverlayLook:
    """`market`, `bills` and `funds` are monthly total returns."""
    span = pd.period_range(START, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills, funds)):
        raise ValueError("the data does not cover the tested months")
    chosen = signals(positions, pd.period_range(START - 1 - YEAR - WINDOW, END - 1, freq="M"))
    chosen = chosen.loc[START - 1 :]
    if chosen.isna().any().any() or positions["day"].max() < END.start_time:
        raise ValueError("a month has no report")
    chosen.index = chosen.index + 1
    gaps, held = {}, {}
    for idea, (fund, size) in SIZES.items():
        part = chosen[idea] * size
        traded = part.diff().abs().fillna(part)
        extra = (funds[fund] - bills).loc[span] - BORROWING_SPREAD / 12.0
        gaps[idea], held[idea] = part * extra - DEFAULT_COST_RATE * traded, part
    return judge(gaps, held, market, bills)
