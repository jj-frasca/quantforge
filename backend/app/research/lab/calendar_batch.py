"""One fixed batch of calendar and short-horizon rules on a century of daily returns (ADR-502)."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from functools import cached_property

import numpy as np
import numpy.typing as npt
import pandas as pd

from app.research.lab.industry_batch import (
    CONFIRM_START,
    SCREEN_END,
    SCREEN_START,
    ConfirmResult,
    ScreenResult,
    confirm_nets,
    eligible,
    screen_nets,
)

Mask = npt.NDArray[np.bool_]
Days = npt.NDArray[np.datetime64]
DAY = np.timedelta64(1, "D")
MONTH = np.timedelta64(1, "M")
Array = npt.NDArray[np.float64]

TRADING_COST = 0.0002
BORROWING_SPREAD = 0.005
DAYS_A_YEAR = 252.0
HIGH, FULL, LOW = 1.5, 1.0, 0.5


def _nth(year: int, month: int, weekday: int, nth: int) -> date:
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (nth - 1))


def _good_friday(year: int) -> date:
    easter: date = (pd.Timestamp(year, 1, 1) + pd.offsets.Easter()).date()
    return easter - timedelta(days=2)


def holidays(year: int) -> list[date]:
    """Holidays an investor could look up in advance. Unplanned closures are left out."""
    last_monday_of_may = _nth(year, 6, 0, 1) - timedelta(days=7)
    newer = [_nth(year, 1, 0, 3)] if year >= 1998 else []
    if year >= 2022:
        newer.append(date(year, 6, 19))
    return [
        *newer,
        date(year, 1, 1),
        date(year, 2, 22) if year < 1971 else _nth(year, 2, 0, 3),
        _good_friday(year),
        date(year, 5, 30) if year < 1971 else last_monday_of_may,
        date(year, 7, 4),
        _nth(year, 9, 0, 1),
        _nth(year, 11, 3, 4),
        date(year, 12, 25),
    ]


def closed_on(day: date) -> date:
    """The day the exchange closes for a holiday. It does not close early for a Saturday New Year."""
    if day.month == 1 and day.day == 1 and day.weekday() == 5:
        return day
    return day + timedelta(days={5: -1, 6: 1}.get(day.weekday(), 0))


@dataclass(frozen=True)
class DayPanel:
    """Daily total returns of the market and of bills."""

    market: pd.Series
    bills: pd.Series

    @cached_property
    def index(self) -> pd.DatetimeIndex:
        return pd.DatetimeIndex(self.market.index)

    @cached_property
    def _holidays(self) -> Days:
        years = range(self.index[0].year - 1, self.index[-1].year + 2)
        return np.array([closed_on(d) for y in years for d in holidays(y)], dtype="datetime64[D]")

    def sessions(self, start: Days, end: Days) -> npt.NDArray[np.int64]:
        """Planned sessions from `start` up to but not including `end`."""
        return np.asarray(np.busday_count(start, end, holidays=self._holidays), dtype=np.int64)

    @cached_property
    def days(self) -> Days:
        return np.asarray(self.index.to_numpy(), dtype="datetime64[D]")

    @cached_property
    def from_start(self) -> npt.NDArray[np.int64]:
        """Planned sessions from the start of the month to this day, counting it."""
        return self.sessions(
            self.days.astype("datetime64[M]").astype("datetime64[D]"), self.days + DAY
        )

    @cached_property
    def to_end(self) -> npt.NDArray[np.int64]:
        """Planned sessions from this day to the month's end, counting it."""
        return self.sessions(
            self.days,
            (self.days.astype("datetime64[M]") + MONTH).astype("datetime64[D]"),
        )

    @cached_property
    def before_holiday(self) -> Mask:
        """The planned session right before a holiday."""
        following = np.busday_offset(self.days + DAY, 0, roll="forward")
        return np.isin(following, self._holidays)

    @cached_property
    def after_holiday(self) -> Mask:
        previous = np.busday_offset(self.days - DAY, 0, roll="backward")
        return np.isin(previous, self._holidays)

    @cached_property
    def known(self) -> pd.Series:
        """Yesterday's market return: the newest one a choice for today may use."""
        return self.market.shift(1)

    def until(self, last: pd.Period) -> "DayPanel":
        return DayPanel(self.market.loc[: last.end_time], self.bills.loc[: last.end_time])


def _shares(on: Mask, yes: float, no: float) -> Array:
    return np.where(on, yes, no)


def turn(panel: DayPanel, before: int, after: int) -> Mask:
    return (panel.to_end <= before) | (panel.from_start <= after)


def turn_of_month(panel: DayPanel, before: int, after: int) -> Array:
    return _shares(turn(panel, before, after), HIGH, FULL)


def first_half(panel: DayPanel) -> Array:
    return _shares(turn(panel, 1, 9), HIGH, LOW)


def pre_holiday(panel: DayPanel) -> Array:
    return _shares(panel.before_holiday, HIGH, FULL)


def post_holiday(panel: DayPanel) -> Array:
    return _shares(panel.after_holiday, LOW, FULL)


def monday(panel: DayPanel) -> Array:
    return _shares(panel.index.weekday == 0, LOW, FULL)


def friday(panel: DayPanel) -> Array:
    return _shares(panel.index.weekday == 4, HIGH, FULL)


def weak_monday(panel: DayPanel) -> Array:
    fell = panel.known.to_numpy() < 0.0
    return _shares((panel.index.weekday == 0) & fell, LOW, FULL)


def year_turn(panel: DayPanel) -> Array:
    month = panel.index.month
    on = ((month == 12) & (panel.to_end <= 5)) | ((month == 1) & (panel.from_start <= 2))
    return _shares(on, HIGH, FULL)


def _weeks_from_expiry(panel: DayPanel) -> npt.NDArray[np.int64]:
    """0 in the week of the month's third Friday, 1 in the week after it."""
    friday_day = panel.index.day + 4 - panel.index.weekday
    return np.asarray((friday_day - 15) // 7, dtype=np.int64)


def expiry_week(panel: DayPanel) -> Array:
    return _shares(_weeks_from_expiry(panel) == 0, HIGH, FULL)


def after_expiry(panel: DayPanel) -> Array:
    return _shares(_weeks_from_expiry(panel) == 1, LOW, FULL)


def quarter_end(panel: DayPanel) -> Array:
    return _shares((panel.index.month % 3 == 0) & (panel.to_end <= 3), HIGH, FULL)


def quarter_start(panel: DayPanel) -> Array:
    return _shares((panel.index.month % 3 == 1) & (panel.from_start <= 5), HIGH, FULL)


def report_weeks(panel: DayPanel) -> Array:
    return _shares((panel.index.month % 3 == 1) & (panel.index.day >= 10), HIGH, FULL)


def pay_day(panel: DayPanel) -> Array:
    return _shares((panel.index.day >= 15) & (panel.index.day <= 18), HIGH, FULL)


def tax_bills(panel: DayPanel) -> Array:
    return _shares((panel.index.month == 4) & (panel.index.day <= 15), LOW, FULL)


def tax_losses(panel: DayPanel) -> Array:
    return _shares((panel.index.month == 12) & (panel.index.day <= 15), LOW, FULL)


def after_election(panel: DayPanel) -> Array:
    """The five sessions after a US general election, held on the Tuesday after a Monday."""
    years = panel.index.year.to_numpy()
    votes = {y: np.datetime64(_nth(y, 11, 0, 1) + timedelta(days=1)) for y in set(years.tolist())}
    vote = np.array([votes[y] for y in years.tolist()], dtype="datetime64[D]")
    since = panel.sessions(vote, panel.days)
    return _shares((years % 2 == 0) & (since >= 1) & (since <= 5), HIGH, FULL)


def rebalancing(panel: DayPanel) -> Array:
    """In the last four sessions, hold more if the month has fallen so far and less if it rose."""
    logs = np.log1p(panel.market)
    month = panel.index.to_period("M")
    so_far = (logs.groupby(month).cumsum() - logs).to_numpy()
    late = panel.to_end <= 4
    return np.select([late & (so_far < 0.0), late & (so_far > 0.0)], [HIGH, LOW], FULL)


def month_opening(panel: DayPanel) -> Array:
    """After the first three sessions of a month, follow their direction until the month ends."""
    logs = np.log1p(panel.market)
    month = panel.index.to_period("M")
    early = logs.where(panel.from_start <= 3, 0.0).groupby(month).cumsum().to_numpy()
    later = panel.from_start > 3
    return np.select([later & (early > 0.0), later & (early < 0.0)], [HIGH, LOW], FULL)


def week_reversal(panel: DayPanel) -> Array:
    past = np.log1p(panel.known).rolling(5).sum().to_numpy()
    return np.select([past < 0.0, past > 0.0], [HIGH, LOW], FULL)


def big_fall(panel: DayPanel) -> Array:
    """For five sessions after a fall of more than 2.5 usual daily moves, hold more."""
    usual = panel.market.rolling(60).std().shift(1)
    shock = (panel.market < -2.5 * usual).astype(float)
    recent = shock.rolling(5, min_periods=1).max().shift(1).fillna(0.0)
    return _shares(recent.to_numpy() > 0.0, HIGH, FULL)


def _past_average(panel: DayPanel, slot: npt.NDArray[np.int64], count: int) -> pd.Series:
    """Average excess return on the last `count` days with the same slot, not counting today."""
    excess = panel.market - panel.bills
    return excess.groupby(slot).transform(lambda x: x.shift(1).rolling(count).mean())


def weekday_memory(panel: DayPanel) -> Array:
    """Compare this weekday's last 100 returns with the market's last 500."""
    own = _past_average(panel, panel.index.weekday.to_numpy(), 100)
    usual = (panel.market - panel.bills).shift(1).rolling(500).mean()
    return np.select([own > usual, own < usual], [HIGH, LOW], FULL)


def session_memory(panel: DayPanel) -> Array:
    """Compare this session of the month over ten years with the market's ten years."""
    own = _past_average(panel, np.minimum(panel.from_start, 22), 120)
    usual = (panel.market - panel.bills).shift(1).rolling(2520).mean()
    return np.select([own > usual, own < usual], [HIGH, LOW], FULL)


def month_memory(panel: DayPanel) -> Array:
    """Compare this calendar month over the past 20 years with all months of those years."""
    month = panel.index.to_period("M")
    logs = (np.log1p(panel.market) - np.log1p(panel.bills)).groupby(month).sum()
    own = logs.groupby(pd.PeriodIndex(logs.index).month).transform(
        lambda x: x.shift(1).rolling(20).mean()
    )
    usual = logs.shift(1).rolling(240).mean()
    share = pd.Series(np.select([own > usual, own < usual], [HIGH, LOW], FULL), index=logs.index)
    return np.asarray(share.reindex(month), dtype=np.float64)


def good_days(panel: DayPanel) -> Array:
    on = turn(panel, 1, 3) | panel.before_holiday | (year_turn(panel) > FULL)
    return _shares(on, HIGH, FULL)


def calendar_vote(panel: DayPanel) -> Array:
    """A quarter more or less for each calendar rule that favours or opposes the day."""
    rules = (
        turn_of_month(panel, 1, 3),
        first_half(panel),
        pre_holiday(panel),
        friday(panel),
    )
    against = (monday(panel), after_expiry(panel), post_holiday(panel))
    votes = sum(np.sign(shares - FULL) for shares in (*rules, *against))
    return np.clip(FULL + 0.25 * np.asarray(votes, dtype=np.float64), 0.0, HIGH)


@dataclass(frozen=True)
class Rule:
    family: str
    choose: Callable[..., Array]
    args: tuple[int, ...] = ()

    @property
    def name(self) -> str:
        return "_".join([self.family, *(str(arg) for arg in self.args)])

    def shares(self, panel: DayPanel) -> pd.Series:
        """The share of money in the market on each day, chosen at the close before it."""
        return pd.Series(self.choose(panel, *self.args), index=panel.index, dtype=np.float64)


REASONS = {
    "turn_of_month": "Wages and pension money are invested around the month's end.",
    "first_half": "The same money is mostly invested by mid-month.",
    "pre_holiday": "Sellers and short sellers leave early before a holiday.",
    "post_holiday": "Bad news that was held back arrives after a holiday.",
    "monday": "Bad news arrives over the weekend.",
    "friday": "Buyers are cheerful before a weekend.",
    "weak_monday": "A falling Friday worries investors over the weekend.",
    "year_turn": "Tax selling ends and new money arrives around New Year.",
    "expiry_week": "Dealers buy back hedges as options run out.",
    "after_expiry": "The support from expiring options is gone.",
    "quarter_end": "Fund managers push up prices before they report.",
    "quarter_start": "New money is allocated at the start of a quarter.",
    "report_weeks": "Investors are paid for holding shares through company reports.",
    "pay_day": "Mid-month wages are invested.",
    "tax_bills": "Investors sell to pay tax by April 15.",
    "tax_losses": "Investors sell losers in early December for tax.",
    "after_election": "Uncertainty ends after a vote.",
    "rebalancing": "Balanced funds must buy shares at month's end if shares fell.",
    "month_opening": "The month's first money shows where the rest will go.",
    "week_reversal": "Moves within a week overshoot.",
    "big_fall": "Forced selling is undone within days.",
    "weekday_memory": "Weekday patterns last for a while, whatever their cause.",
    "session_memory": "Patterns within the month last for years.",
    "month_memory": "Good and bad calendar months repeat.",
    "good_days": "Several known good days together trade more often.",
    "calendar_vote": "Several weak patterns together are steadier.",
}
_ONCE: tuple[Callable[..., Array], ...] = (
    first_half,
    pre_holiday,
    post_holiday,
    monday,
    friday,
    weak_monday,
    year_turn,
    expiry_week,
    after_expiry,
    quarter_end,
    quarter_start,
    report_weeks,
    pay_day,
    tax_bills,
    tax_losses,
    after_election,
    rebalancing,
    month_opening,
    week_reversal,
    big_fall,
    weekday_memory,
    session_memory,
    month_memory,
    good_days,
    calendar_vote,
)
RULES: tuple[Rule, ...] = (
    Rule("turn_of_month", turn_of_month, (1, 3)),
    Rule("turn_of_month", turn_of_month, (4, 4)),
    *(Rule(rule.__name__, rule) for rule in _ONCE),
)


def monthly_net(panel: DayPanel, shares: pd.Series, asset: pd.Series) -> pd.Series:
    """Monthly total return after costs. The share for a day is traded at the close before it."""
    chosen = shares.to_numpy(dtype=np.float64)
    traded = np.abs(np.diff(chosen, prepend=0.0))
    daily = (
        chosen * asset.to_numpy()
        + (1.0 - chosen) * panel.bills.to_numpy()
        - np.maximum(chosen - 1.0, 0.0) * BORROWING_SPREAD / DAYS_A_YEAR
        - TRADING_COST * traded
    )
    return monthly(pd.Series(daily, index=panel.index))


def monthly(daily: pd.Series) -> pd.Series:
    month = pd.DatetimeIndex(daily.index).to_period("M")
    return (1.0 + daily).groupby(month).prod() - 1.0


def _stage(
    panel: DayPanel, asset: pd.Series, rules: Sequence[Rule], span: slice
) -> tuple[dict[str, tuple[str, pd.Series]], pd.Series, dict[str, pd.Series]]:
    """Net returns, the index, and the index held at each rule's own average share."""
    days = slice(span.start.start_time, span.stop.end_time)
    nets, matched = {}, {}
    for rule in rules:
        shares = rule.shares(panel)
        average = float(shares.loc[days].mean())
        nets[rule.name] = (rule.family, monthly_net(panel, shares, asset).loc[span])
        matched[rule.name] = monthly(average * asset + (1.0 - average) * panel.bills).loc[span]
    return nets, monthly(asset).loc[span], matched


def screen(panel: DayPanel, rules: Sequence[Rule] = RULES) -> ScreenResult:
    """Stage 1. Later days are cut off before anything is computed."""
    panel = panel.until(SCREEN_END)
    return screen_nets(*_stage(panel, panel.market, rules, slice(SCREEN_START, SCREEN_END)))


def confirm(
    panel: DayPanel,
    index: pd.Series,
    screened: ScreenResult,
    rules: Sequence[Rule] = RULES,
) -> ConfirmResult:
    """Stage 2, for the survivors that can still be leads. `index` is the S&P 500's daily total return."""
    screened = eligible(screened)
    chosen = [rule for rule in rules if rule.name in screened.survivors]
    first = CONFIRM_START.start_time
    asset = panel.market.where(panel.index < first, index.reindex(panel.index))
    if asset.isna().any():
        raise ValueError("the index has missing days")
    last = panel.index[-1].to_period("M")
    return confirm_nets(*_stage(panel, asset, chosen, slice(CONFIRM_START, last)), screened)
