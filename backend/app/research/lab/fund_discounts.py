"""Three ideas that buy closed-end funds far below the value they own, judged once (ADR-549)."""

from typing import NamedTuple

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.bonds_on_top import END, OverlayLook, judge
from app.research.lab.funded_returns import funded_returns
from app.research.lab.timing_batch import BORROWING_SPREAD

Array = npt.NDArray[np.float64]

START = pd.Period("2012-03", "M")
HISTORY = 36
YEAR = 12
LEAST_DOLLARS = 250_000.0
SHARE_CORRELATION = 0.7
SHARE_BETA = 0.6
FUND_COST = 0.0025
HEDGE_COST = 0.0002
SIZE = 0.5
HEDGES = ("SPY", "IEF", "HYG", "MUB")

REASONS = {
    "wide_discounts": "Few large investors can buy small funds, so some stay below what they own.",
    "wider_than_usual": "Fear or neglect pushes a fund below its usual discount, and that passes.",
    "wider_than_usual_hedged": "The same, with the ups and downs of shares and bonds taken out.",
}


class FundPanel(NamedTuple):
    """Months by funds. `discount` is known one day before the month's end."""

    discount: pd.DataFrame
    price_return: pd.DataFrame
    value_return: pd.DataFrame
    daily_dollars: pd.DataFrame


class DiscountLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    look: OverlayLook
    yearly_vs_all_funds: dict[str, float]
    average_funds_held: dict[str, float]
    yearly_turnover: dict[str, float]


class Exposures(NamedTuple):
    """What each fund's value did with the four hedges over 36 months.

    A month's last value is published that evening, so each row stands one month later.
    """

    betas: dict[pd.Period, pd.DataFrame]
    is_share_fund: pd.DataFrame


def exposures(panel: FundPanel, hedges: pd.DataFrame, bills: pd.Series) -> Exposures:
    months = panel.value_return.index
    extra = hedges.loc[:, list(HEDGES)].sub(bills.reindex(hedges.index), axis=0).reindex(months)
    betas, share = {}, {}
    for place in range(HISTORY - 1, len(months)):
        window = slice(place - HISTORY + 1, place + 1)
        right = extra.iloc[window].to_numpy()
        values = panel.value_return.iloc[window]
        whole = values.columns[values.notna().all()]
        if not np.isfinite(right).all() or whole.empty:
            continue
        left = values[whole].sub(bills.reindex(values.index), axis=0).to_numpy()
        design = np.column_stack([np.ones(HISTORY), right])
        found = np.linalg.lstsq(design, left, rcond=None)[0][1:]
        month = months[place] + 1
        betas[month] = pd.DataFrame(found, index=list(HEDGES), columns=whole)
        shares, middle = right[:, 0] - right[:, 0].mean(), left - left.mean(axis=0)
        single = shares @ middle / (shares @ shares)
        matched = shares @ middle / np.sqrt((shares @ shares) * (middle**2).sum(axis=0))
        share[month] = pd.Series(
            (matched >= SHARE_CORRELATION) & (single >= SHARE_BETA), index=whole
        )
    return Exposures(betas, pd.DataFrame(share).T.reindex(columns=values.columns).fillna(False))


def choose(score: pd.DataFrame, allowed: pd.DataFrame) -> pd.DataFrame:
    """Equal parts in the lowest fifth. A held fund stays while it is in the lowest two fifths."""
    rows = {}
    held: list[str] = []
    for month in score.index:
        ranked = (
            score.loc[month][allowed.loc[month].astype(bool)].dropna().sort_values(kind="stable")
        )
        size = len(ranked) // 5
        if size == 0:
            raise ValueError(f"{month}: too few funds")
        low = set(ranked.index[: 2 * size])
        kept = [name for name in ranked.index if name in held and name in low][:size]
        fresh = [name for name in ranked.index if name not in kept][: size - len(kept)]
        held = kept + fresh
        rows[month] = pd.Series(1.0 / size, index=held)
    return pd.DataFrame(rows).T.reindex(columns=score.columns).fillna(0.0)


def _next(frame: pd.DataFrame) -> pd.DataFrame:
    moved = frame.copy()
    moved.index = moved.index + 1
    return moved


def look(
    market: pd.Series, bills: pd.Series, panel: FundPanel, hedges: pd.DataFrame
) -> DiscountLook:
    """All returns are monthly and total. `hedges` holds the four funds that take risk out."""
    span = pd.period_range(START, END, freq="M")
    if not all(span.isin(data.index).all() for data in (market, bills, *panel, hedges)):
        raise ValueError("the data does not cover the tested months")
    found = exposures(panel, hedges, bills)
    chosen = span - 1
    if not chosen.isin(found.is_share_fund.index).all():
        raise ValueError("a month has no history")
    known = pd.DataFrame(
        {name: name in found.betas[month].columns for name in panel.discount} for month in chosen
    ).set_index(chosen)
    traded = panel.daily_dollars.loc[chosen] >= LEAST_DOLLARS
    allowed = known & traded & panel.discount.loc[chosen].notna()
    shares = allowed & found.is_share_fund.loc[chosen]
    usual = panel.discount.rolling(YEAR, min_periods=YEAR).mean().shift(1)
    change = (panel.discount - usual).loc[chosen]
    weights = {
        "wide_discounts": choose(panel.discount.loc[chosen], shares),
        "wider_than_usual": choose(change, shares),
        "wider_than_usual_hedged": choose(change, allowed),
    }
    everyone = {
        name: group.div(group.sum(axis=1), axis=0).astype(float)
        for name, group in (("shares", shares), ("all", allowed))
    }
    returns = panel.price_return.loc[span].to_numpy()

    def hold(parts: pd.DataFrame) -> tuple[pd.Series, float]:
        net, turnover = funded_returns(returns, _next(parts).loc[span].to_numpy(), FUND_COST)
        return pd.Series(net, index=span), float(turnover[1:].mean() * 6.0)

    bill, plain = bills.loc[span], market.loc[span]
    gaps, peers, turnovers, held = {}, {}, {}, {}
    for idea, parts in weights.items():
        net, turnovers[idea] = hold(parts)
        hedged = idea.endswith("hedged")
        peers[idea] = float((net - hold(everyone["all" if hedged else "shares"])[0]).mean() * 12.0)
        if not hedged:
            gaps[idea], held[idea] = net - plain, pd.Series(1.0, index=span)
            continue
        owed = pd.DataFrame(
            {
                month + 1: found.betas[month].reindex(columns=parts.columns).fillna(0.0)
                @ parts.loc[month]
                for month in chosen
            }
        ).T.loc[span]
        hedge_gain = (owed * hedges.loc[span, list(HEDGES)].sub(bill, axis=0)).sum(axis=1)
        trades = owed.diff().abs().sum(axis=1)
        trades.iloc[0] = owed.iloc[0].abs().sum()
        charge = BORROWING_SPREAD / 12.0 * (1.0 + owed.abs().sum(axis=1))
        gaps[idea] = SIZE * (net - bill - hedge_gain - charge - HEDGE_COST * trades)
        held[idea] = pd.Series(SIZE, index=span)
    return DiscountLook(
        look=judge(gaps, held, market, bills),
        yearly_vs_all_funds=peers,
        average_funds_held={k: float((v > 0.0).sum(axis=1).mean()) for k, v in weights.items()},
        yearly_turnover=turnovers,
    )
