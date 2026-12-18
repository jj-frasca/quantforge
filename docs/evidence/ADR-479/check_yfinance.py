"""Compare ADR-479's one-month steps with yfinance adjusted closes, for classes in the 2026 snapshot.

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/ADR-479/check_yfinance.py <prices.pkl>``.
If ``<prices.pkl>`` does not exist, it is downloaded first (network; a local check, never CI).
yfinance is a check, not an input. Prints differences only, never a return statistic.
"""

import csv
import gzip
import json
import pathlib
import sys

import pandas as pd

from app.research.cross_sectional.adr454_calendar import load_pinned_calendar
from app.research.cross_sectional.adr454_classes import class_keys, load_class_links

EVIDENCE = pathlib.Path(__file__).resolve().parent.parent


def tickers() -> dict[str, str]:
    years = json.loads((EVIDENCE / "ADR-454/membership-2011-2026.json").read_text())[
        "years"
    ]
    rows = {int(y): [(r[0], r[1]) for r in v["rows"]] for y, v in years.items()}
    keys = class_keys(rows, load_class_links(EVIDENCE / "ADR-454/class-links.json"))
    return {
        keys.by_row[2026, t]: t.replace(".", "-")
        for t, _ in rows[2026]
        if (2026, t) in keys.by_row
    }


def main(path: pathlib.Path) -> None:
    names = tickers()
    if not path.exists():
        import yfinance as yf

        yf.download(
            sorted(set(names.values())),
            start="2011-06-01",
            end="2026-07-01",
            auto_adjust=False,
            actions=True,
            progress=False,
        ).to_pickle(path)
    adjusted = pd.read_pickle(path)["Adj Close"]
    # Each month is valued at its last XNYS session (ADR-480 choice 7). A vendor close missing on
    # that exact session is counted as unavailable, never replaced by an earlier one (Dot's review).
    sessions = load_pinned_calendar(EVIDENCE.parent.parent).sessions
    last_session = (
        pd.Series(sessions, index=sessions.strftime("%Y-%m")).groupby(level=0).last()
    )
    found = []
    counts = {"candidate": 0, "no vendor ticker": 0, "unavailable": 0}
    for part in sorted((EVIDENCE / "ADR-479").glob("returns-*.csv.gz")):
        with gzip.open(part, "rt") as handle:
            for r in csv.DictReader(handle):
                ticker = names.get(r["class_key"])
                if (
                    ticker is None
                    or r["ending"] == "1"
                    or r["months"] != "1"
                    or not r["gross"]
                ):
                    continue
                counts["candidate"] += 1
                if ticker not in adjusted:
                    counts["no vendor ticker"] += 1
                    continue
                closes = []
                for month in (r["after"], r["by"]):
                    day = last_session.get(month)
                    value = adjusted[ticker].get(day) if day is not None else None
                    closes.append(
                        value if value is not None and pd.notna(value) else None
                    )
                if None in closes:
                    counts["unavailable"] += 1
                    continue
                theirs = closes[1] / closes[0] - 1
                found.append(
                    (ticker, r["by"], float(r["gross"]) - theirs, bool(r["dividends"]))
                )
    print(counts)
    diff = pd.DataFrame(found, columns=["ticker", "by", "diff", "dividend"])
    gap = diff["diff"].abs()
    print("steps", len(diff), "tickers", diff.ticker.nunique())
    print(
        "median abs bp",
        round(gap.median() * 1e4, 1),
        "mean bp",
        round(diff["diff"].mean() * 1e4, 2),
    )
    for limit in (0.001, 0.005, 0.01, 0.05):
        print(f"within {limit:.1%}", round((gap <= limit).mean() * 100, 2))
    quiet = gap[~diff.dividend]
    print(
        "months without a dividend:",
        len(quiet),
        "within 0.1%",
        round((quiet <= 0.001).mean() * 100, 2),
    )
    print("over 5%:", diff[gap > 0.05].ticker.value_counts().to_dict())


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
