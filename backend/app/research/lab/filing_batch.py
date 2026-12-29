"""One fixed batch of industry ideas from counts of SEC filings (ADR-503)."""

from collections.abc import Sequence
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab.industry_batch import (
    IndustryPanel,
    ScreenResult,
    can_lead,
    holm,
    net_returns,
    screen_nets,
    target_weights,
)

START = pd.Period("1998-07", "M")
END = pd.Period("2026-10", "M")
MIDDLE = pd.Period("2012-08", "M")
LEAD_ALPHA = 0.05


@dataclass(frozen=True)
class FilingPanel:
    """Industry returns, and monthly filing counts known before each month's last weekday."""

    industries: IndustryPanel
    counts: dict[str, pd.DataFrame]

    def until(self, last: pd.Period) -> "FilingPanel":
        return replace(
            self,
            industries=self.industries.until(last),
            counts={name: frame.loc[:last] for name, frame in self.counts.items()},
        )


def build_filing_panel(industries: IndustryPanel, table: pd.DataFrame) -> FilingPanel:
    """`table` has one row per month and industry, as `scripts/filing_counts.py` writes it."""
    names, months = industries.value.columns, industries.value.index
    counts = {str(name): table[name].unstack("industry") for name in table.columns}
    for frame in counts.values():
        if set(frame.columns) != set(names):
            raise ValueError("the filing table covers other industries")
    return FilingPanel(
        industries, {name: f.reindex(index=months, columns=names) for name, f in counts.items()}
    )


def level(panel: FilingPanel, *groups: str) -> pd.DataFrame:
    """Filings of these kinds over 12 months for each active company."""
    total = sum(panel.counts[group] for group in groups)
    return pd.DataFrame(total).rolling(12).sum() / panel.counts["active"].clip(lower=1.0)


def change(panel: FilingPanel, *groups: str) -> pd.DataFrame:
    now = level(panel, *groups)
    return now - now.shift(12)


def slower_reports(panel: FilingPanel) -> pd.DataFrame:
    """Days into the quarter at which quarterly reports arrive, against a year earlier."""
    days = panel.counts["days_late"].rolling(3).sum()
    average = days / panel.counts["quarterly"].rolling(3).sum().replace(0.0, np.nan)
    return average - average.shift(12)


def average_rank(*scores: pd.DataFrame) -> pd.DataFrame:
    ranks = [score.rank(axis=1, pct=True) for score in scores]
    return pd.DataFrame(sum(ranks)) / len(ranks)


FEW = {
    "listing": "Industries that sell many new shares attract too much money.",
    "shelf": "Companies prepare share sales when their shares are dear.",
    "plan": "Heavy use of share pay dilutes owners and signals high prices.",
    "merger": "Companies pay with shares when their shares are dear.",
    "late": "Late reports warn of trouble that is priced slowly.",
    "correction": "Corrected reports warn of weak accounts.",
}
MANY = {
    "target": "Buyers find the industry cheap, and more offers follow.",
    "leaving": "Fewer listed rivals remain, so profits recover.",
    "buyback": "Companies tender for their own shares when they are cheap.",
    "contest": "Active owners push managers to improve.",
    "withdrawn": "Cancelled share sales mark a low point for new money.",
}
OTHERS = {
    "few_newcomers": "Profits last where few companies enter.",
    "net_exit": "Profits recover where more companies leave than enter.",
    "more_news": "More events mean more news that is priced slowly.",
    "faster_reports": "Companies with good news report sooner.",
    "little_supply": "The four signs of share sales together are steadier.",
    "clean_books": "Late and corrected reports together are steadier.",
    "capital_cycle": "Little new money, few entrants and many exits together.",
    "improving": "Every sign that can improve, compared with a year ago.",
    "everything": "All the signs of level together.",
}
REASONS = (
    {f"few_{name}": reason for name, reason in FEW.items()}
    | {f"many_{name}": reason for name, reason in MANY.items()}
    | OTHERS
)
BOTH = (*FEW, "target", "leaving")


def scores(panel: FilingPanel) -> dict[str, tuple[str, pd.DataFrame]]:
    """Every setting's family and its score. The highest scores are held."""
    signs = dict.fromkeys(FEW, -1.0) | dict.fromkeys(MANY, 1.0)
    words = {name: "few" if sign < 0.0 else "many" for name, sign in signs.items()}
    levels = {name: sign * level(panel, name) for name, sign in signs.items()}
    changes = {name: signs[name] * change(panel, name) for name in BOTH}
    entrants, leavers = level(panel, "new"), level(panel, "quiet")
    faster = -slower_reports(panel)
    supply = [levels[name] for name in ("listing", "shelf", "plan", "merger")]
    out = {
        f"{words[name]}_{name}_level": (f"{words[name]}_{name}", s) for name, s in levels.items()
    }
    out |= {
        f"{words[name]}_{name}_change": (f"{words[name]}_{name}", s) for name, s in changes.items()
    }
    single = {
        "few_newcomers": -entrants,
        "net_exit": leavers - entrants,
        "more_news": change(panel, "news"),
        "faster_reports": faster,
        "little_supply": average_rank(*supply),
        "clean_books": average_rank(levels["late"], levels["correction"]),
        "capital_cycle": average_rank(levels["listing"], -entrants, leavers),
        "improving": average_rank(*changes.values(), faster),
        "everything": average_rank(*levels.values(), -entrants, leavers),
    }
    return out | {name: (name, score) for name, score in single.items()}


class HalfResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    first: float
    second: float


class FilingResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    screen: ScreenResult
    adjusted_p: dict[str, float]
    active_by_half: dict[str, HalfResult]
    leads: list[str]


def run_once(
    panel: FilingPanel, benchmark: pd.Series, only: Sequence[str] | None = None
) -> FilingResult:
    """The single look at the whole span, against the S&P 500 and all industries equally."""
    panel = panel.until(END)
    span = slice(START, END)
    industries = panel.industries
    nets = {
        name: (family, net_returns(industries, target_weights(industries, score)).loc[span])
        for name, (family, score) in scores(panel).items()
        if only is None or name in only
    }
    market = benchmark.reindex(industries.value.loc[span].index)
    equal = net_returns(industries, target_weights(industries, None)).loc[span]
    screened = screen_nets(nets, market, equal)
    names = [result.name for result in screened.results]
    adjusted = dict(zip(names, holm([r.p for r in screened.results]), strict=True))
    halves = {
        name: HalfResult(
            first=float((net - market).loc[:MIDDLE].mean() * 12.0),
            second=float((net - market).loc[MIDDLE + 1 :].mean() * 12.0),
        )
        for name, (_, net) in nets.items()
    }
    leads = [
        name
        for name in can_lead(screened.model_dump())
        if adjusted[name] <= LEAD_ALPHA and halves[name].first > 0.0 and halves[name].second > 0.0
    ]
    return FilingResult(screen=screened, adjusted_p=adjusted, active_by_half=halves, leads=leads)
