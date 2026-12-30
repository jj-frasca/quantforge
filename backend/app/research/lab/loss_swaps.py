"""Selling at a loss, buying a similar fund at once and using the loss against tax (ADR-583)."""

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.cross_sectional.preregistered_active_test import hac_one_sided_t

Array = npt.NDArray[np.float64]

START_MONEY = 100_000.0
MONTHLY = 1_000.0
YEARS = 20
INCOME_TAX = 0.24
GAINS_TAX = 0.15
YEARLY_LIMIT = 3_000.0
LEAST_LOSS = 0.05
MONTHS_BETWEEN = 2
COST = 0.0005
INDEX_FEE = 0.0003
SECTOR_FEE = 0.0009
APRIL = 3
LIMIT = 0.05
# With these two the ledger holds 228.
IDEAS_TRIED = 228
LEAST_POINTS = 0.5
LEAST_AHEAD = 0.9

REASONS = {
    "swap_index": "A loss on an index fund saves tax now, and the tax on the gain comes years later.",
    "swap_sectors": "The same, with sector funds, because some sector is down in most years.",
}


@dataclass(frozen=True)
class Outcome:
    sold: float  # after the final sale and its tax
    kept: float  # never sold
    losses: float
    swaps: int


class LossSwapResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    starts: int
    average_gain: float
    worst_gain: float
    best_gain: float
    share_ahead: float
    p_vs_market: float
    first_half: float
    second_half: float
    average_money: float
    without_swaps: float
    never_sold: float
    no_monthly_money: float
    average_losses: float
    average_swaps: float
    supported: bool
    lead: bool


class LossSwapLook(BaseModel):
    model_config = ConfigDict(frozen=True)

    start: str
    end: str
    ideas: dict[str, LossSwapResult]


def _final_tax(gain: Array, months_held: Array, carried: float) -> float:
    """Tax on selling everything; losses go against long-term gains first."""
    short = float(gain[months_held < 12].sum())
    long = float(gain[months_held >= 12].sum()) - carried
    if short + long <= 0.0:
        return -INCOME_TAX * min(YEARLY_LIMIT, -(short + long))
    if long < 0.0:
        return INCOME_TAX * (short + long)
    if short < 0.0:
        return GAINS_TAX * (short + long)
    return INCOME_TAX * short + GAINS_TAX * long


def account(
    total: Array,
    price: Array,
    weights: Array,
    fee: float,
    swap: bool,
    start: float,
    monthly: float,
) -> Outcome:
    """One saver's account. Rows are months from a January on, columns are funds.

    `weights` has one more row: the market weights at the start and after each month.
    """
    months, funds = total.shape
    worth, basis = np.zeros((months, funds)), np.zeros((months, funds))
    spent = start * weights[0]
    worth[0], basis[0] = spent * (1.0 - COST), spent
    last_swap = np.full(funds, -MONTHS_BETWEEN)
    carried = losses = refund = 0.0
    swaps = 0
    for month in range(months):
        held = worth[: month + 1]
        dividends = (held * (total[month] - price[month])).sum(axis=0)
        held *= (1.0 + price[month]) * (1.0 - fee / 12.0)
        new_money = dividends * (1.0 - GAINS_TAX)
        proceeds = np.zeros(funds)
        if swap:
            old = held[:month]
            low = (old > 0.0) & (old < basis[:month] * (1.0 - LEAST_LOSS))
            low &= month - last_swap >= MONTHS_BETWEEN
            sold = np.where(low, old, 0.0).sum(axis=0)
            loss = np.where(low, basis[:month] - old, 0.0).sum(axis=0) + COST * sold
            recent = held[month]
            blocked = loss * np.minimum(1.0, recent / np.where(sold > 0.0, sold, 1.0))
            basis[month] += blocked
            used = float((loss - blocked).sum())
            carried, losses = carried + used, losses + used
            proceeds = sold * (1.0 - COST)
            old[low] = 0.0
            basis[:month][low] = 0.0
            last_swap[sold > 0.0] = month
            swaps += int((sold > 0.0).sum())
        if month + 1 == months:
            break
        extra = monthly
        if month % 12 == APRIL:
            extra, refund = extra + refund, 0.0
        if month % 12 == 11:
            used = min(YEARLY_LIMIT, carried)
            carried, refund = carried - used, used * INCOME_TAX
        bought = new_money + proceeds + extra * weights[month + 1]
        worth[month + 1], basis[month + 1] = bought * (1.0 - COST), bought
    cash = float((new_money + proceeds).sum())
    kept = float(worth.sum()) + cash + INCOME_TAX * min(YEARLY_LIMIT, carried)
    held_for = np.repeat(np.arange(months, 0, -1.0)[:, None], funds, axis=1)
    net = worth * (1.0 - COST)
    tax = _final_tax((net - basis).ravel(), held_for.ravel(), carried)
    return Outcome(sold=float(net.sum()) + cash - tax, kept=kept, losses=losses, swaps=swaps)


def yearly_return(worth: float, months: int, start: float, monthly: float) -> float:
    """The constant yearly return that turns the money paid in into `worth`."""
    left = np.arange(months - 1, 0, -1)
    low, high = 0.9, 1.1
    for _ in range(100):
        middle = (low + high) / 2.0
        if start * middle**months + monthly * float((middle**left).sum()) > worth:
            high = middle
        else:
            low = middle
    return float(((low + high) / 2.0) ** 12 - 1.0)


def _ahead(mine: float, other: float, months: int, monthly: float) -> float:
    ours, theirs = (yearly_return(worth, months, START_MONEY, monthly) for worth in (mine, other))
    return ours - theirs


@dataclass(frozen=True)
class Fund:
    total: Array
    price: Array
    weights: Array
    fee: float

    def saver(self, *, swap: bool, monthly: float) -> Outcome:
        return account(self.total, self.price, self.weights, self.fee, swap, START_MONEY, monthly)


def _result(table: pd.DataFrame, years: int) -> LossSwapResult:
    gain, half = table["gain"], len(table) // 2
    p = hac_one_sided_t(gain.to_numpy(), years).p
    halves = float(gain.iloc[:half].mean()), float(gain.iloc[half:].mean())
    ahead = float((gain > 0.0).mean())
    supported = p <= LIMIT and min(halves) > 0.0 and ahead >= LEAST_AHEAD
    points = 100.0 * float(gain.mean())
    return LossSwapResult(
        starts=len(table),
        average_gain=float(gain.mean()),
        worst_gain=float(gain.min()),
        best_gain=float(gain.max()),
        share_ahead=ahead,
        p_vs_market=p,
        first_half=halves[0],
        second_half=halves[1],
        average_money=float(table["money"].mean()),
        without_swaps=float(table["still"].mean()),
        never_sold=float(table["kept"].mean()),
        no_monthly_money=float(table["lump"].mean()),
        average_losses=float(table["losses"].mean()),
        average_swaps=float(table["swaps"].mean()),
        supported=supported,
        lead=supported and p <= LIMIT / IDEAS_TRIED and points >= LEAST_POINTS,
    )


def look(
    total: pd.DataFrame,
    price: pd.DataFrame,
    size: pd.DataFrame,
    first: int = 1927,
    last: int = 2006,
    years: int = YEARS,
) -> LossSwapLook:
    """`size` holds each sector's market value at the start of each month, one month further."""
    months = years * 12
    rows: dict[str, list[dict[str, float]]] = {name: [] for name in REASONS}
    for year in range(first, last + 1):
        begin = pd.Period(f"{year}-01", "M")
        span = pd.period_range(begin, periods=months, freq="M")
        returns, prices = total.loc[span].to_numpy(), price.loc[span].to_numpy()
        value = size.loc[pd.period_range(begin, periods=months + 1, freq="M")].to_numpy()
        if not (np.isfinite(returns).all() and np.isfinite(prices).all() and (value > 0.0).all()):
            raise ValueError(f"a month is missing after {begin}")
        parts = value / value.sum(axis=1, keepdims=True)
        whole = np.ones((months + 1, 1))
        index = tuple((parts[:-1] * each).sum(axis=1, keepdims=True) for each in (returns, prices))
        funds = {
            "swap_index": Fund(index[0], index[1], whole, INDEX_FEE),
            "swap_sectors": Fund(returns, prices, parts, SECTOR_FEE),
        }
        plain = funds["swap_index"].saver(swap=False, monthly=MONTHLY)
        plain_lump = funds["swap_index"].saver(swap=False, monthly=0.0)
        for name, fund in funds.items():
            done = fund.saver(swap=True, monthly=MONTHLY)
            lump = fund.saver(swap=True, monthly=0.0)
            still = fund.saver(swap=False, monthly=MONTHLY)
            rows[name].append(
                {
                    "gain": _ahead(done.sold, plain.sold, months, MONTHLY),
                    "money": done.sold - plain.sold,
                    "still": _ahead(still.sold, plain.sold, months, MONTHLY),
                    "kept": _ahead(done.kept, plain.kept, months, MONTHLY),
                    "lump": _ahead(lump.sold, plain_lump.sold, months, 0.0),
                    "losses": done.losses,
                    "swaps": done.swaps,
                }
            )
    return LossSwapLook(
        start=f"{first}-01",
        end=f"{last + years - 1}-12",
        ideas={name: _result(pd.DataFrame(table), years) for name, table in rows.items()},
    )
