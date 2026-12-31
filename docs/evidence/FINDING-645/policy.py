"""Historical endpoint decision. No network or access to later outcomes."""

import csv
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
from statistics import mean, median


@dataclass(frozen=True)
class Pair:
    low: F
    high: F
    actual: F

    def __post_init__(self):
        if self.low > self.high or self.mid <= 0:
            raise ValueError("Invalid guidance range")

    @property
    def mid(self):
        return F(self.low + self.high, 2)


@dataclass(frozen=True)
class Score:
    name: str
    warn: bool
    control: F
    policy: F
    outcome: str


def decide(history, year):
    past = [p for y, p in history.items() if 2019 <= y < year]
    if len(past) < 5:
        return None
    miss = median(p.actual / p.mid - 1 for p in past)
    return miss < F(-5, 100) or 2 * sum(p.actual < p.low for p in past) > len(past)


def evaluate(panel, year):
    scores, missing = [], {}
    for name, history in sorted(panel.items()):
        warn = decide(history, year)
        if year not in history or warn is None:
            missing[name] = (
                "no target" if year not in history else "fewer than five prior pairs"
            )
            continue
        p = history[year]
        selected = p.low if warn else p.mid
        control = abs(p.actual - p.mid) / p.mid
        policy = abs(p.actual - selected) / p.mid
        if selected == p.mid:
            outcome = "unchanged"
        elif policy == control:
            outcome = "tie"
        else:
            outcome = "win" if policy < control else "loss"
        scores.append(Score(name, warn, control, policy, outcome))
    return scores, missing


def observation(row, finding):
    actual = row["result_without_tax"] if finding == 626 else row["result"]
    tax = row["tax_in_forecast"] if finding == 626 else "0"
    if not all((actual, row["low"], row["high"], tax)):
        return None
    low, high = F(row["low"]) - F(tax), F(row["high"]) - F(tax)
    if low > high:
        raise ValueError("Inverted bounds")
    return Pair(low, high, F(actual)) if low + high > 0 else None


def published_panel():
    seen = set()
    panel, metrics = {}, {}
    for finding in (626, 627, 628):
        path = (
            Path(__file__).resolve().parents[1] / f"FINDING-{finding}" / "forecasts.csv"
        )
        with path.open(encoding="utf-8") as stream:
            for row in csv.DictReader(stream):
                year = int(row["year"])
                name = "Pool" if finding == 626 else row["company"]
                if name == "Deluxe" or not 2019 <= year <= 2025:
                    continue
                history = panel.setdefault(name, {})
                metric = row.get("measure", "EPS excluding tax effect")
                if (name, year) in seen:
                    raise ValueError("Duplicate issuer-year")
                seen.add((name, year))
                if not metric or metrics.setdefault(name, metric) != metric:
                    print(name, year, "incompatible measure")
                    continue
                pair = observation(row, finding)
                if pair is None:
                    print(name, year, "missing input or nonpositive midpoint")
                    continue
                history[year] = pair
    if len(panel) != 17 or len(seen) != 113:
        raise ValueError("Different from the published panel")
    return panel


def display(panel, year):
    scores, missing = evaluate(panel, year)
    baseline = mean(r.control for r in scores)
    selected = mean(r.policy for r in scores)
    print(year, len(scores), "excluded", missing)
    print(
        "warnings",
        sum(r.warn for r in scores),
        dict(Counter(r.outcome for r in scores)),
    )
    print(
        "midpoint %, policy %, gain pp",
        *(round(float(x * 100), 6) for x in (baseline, selected, baseline - selected)),
    )
    for r in scores:
        if r.warn:
            print(r.name, r.outcome, round(float(100 * (r.control - r.policy)), 6))
    return selected < baseline


if __name__ == "__main__":
    panel = published_panel()
    results = [display(panel, year) for year in (2024, 2025)]
    print("Improved both years:", all(results))
