"""FINDING-606: what would US shares have to do to earn the 8 % a year that every company page assumes?

``python3 -I docs/evidence/FINDING-606/index_return.py CSV``, where CSV holds the tables of the Federal Reserve's
Financial Accounts (release of 10 December 2026). Without CSV it reads the few columns saved beside this file.
No price, index or return is read, and no trading rule is tested.
"""

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SAVED = HERE / "accounts.csv"
SERIES = {
    "FU106121075.Q": "dividends",
    "FU103164105.Q": "shares_sold",
    "LM103164105.Q": "worth",
    "FA106060005.Q": "profit_before_tax",
    "FA106231005.Q": "tax",
    "FU086902005.Q": "gdp",
}
ASSUMED = 0.08
# Treasury, 29 December 2026: ten-year note, and ten-year inflation-protected note.
NOTE, REAL = 0.0507, 0.0289
REAL_GROWTH = (0.01, 0.02, 0.03)


def collect(folder: Path) -> None:
    found: dict[str, dict[str, str]] = {}
    for path in sorted(folder.glob("*.csv")):
        with path.open() as handle:
            rows = csv.reader(handle)
            names = [SERIES.get(c.strip()) for c in next(rows)]
            new = [(i, n) for i, n in enumerate(names) if n and n not in found]
            for _, name in new:
                found[name] = {}
            for row in rows if new else ():
                for i, name in new:
                    found[name][row[0]] = row[i]
    if missing := set(SERIES.values()) - set(found):
        raise SystemExit(f"not found: {missing}")
    quarters = [q for q in sorted(found["worth"]) if q >= "1952"]
    with SAVED.open("w", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(["quarter", *SERIES.values()])
        out.writerows([q, *(found[n][q] for n in SERIES.values())] for q in quarters)


def main() -> None:
    if len(sys.argv) > 1:
        collect(Path(sys.argv[1]))
    with SAVED.open() as handle:
        rows = [
            {k: v if k == "quarter" else float(v) for k, v in row.items()}
            for row in csv.DictReader(handle)
        ]

    def paid(i: int) -> tuple[float, float]:
        year = rows[i - 3 : i + 1]
        worth = rows[i]["worth"]
        return (
            sum(r["dividends"] for r in year) / worth,
            -sum(r["shares_sold"] for r in year) / worth,
        )

    last = len(rows) - 1
    dividends, buybacks = paid(last)
    # Buybacks jump about with large new listings, so the middle estimate uses five years.
    five = sum(paid(last - 4 * k)[1] for k in range(5)) / 5
    inflation = NOTE - REAL
    pay = dividends + five
    gdp = [sum(r["gdp"] for r in rows[max(i - 3, 0) : i + 1]) for i in range(last + 1)]
    grown = [(gdp[i] / gdp[i - 40]) ** 0.1 - 1 for i in range(43, last + 1)]
    ends = [rows[i]["quarter"] for i in range(43, last + 1)]
    needed = ASSUMED - pay
    long_ago = [q for q, g in zip(ends, grown, strict=True) if g >= needed]
    body = {
        "quarter": rows[last]["quarter"],
        "dividends": dividends,
        "net_buybacks": buybacks,
        "net_buybacks_five_years": five,
        "paid_out": pay,
        "profit_after_tax": (rows[last]["profit_before_tax"] - rows[last]["tax"])
        / rows[last]["worth"],
        "expected_inflation": inflation,
        "return_by_real_growth": {
            str(g): round(pay + inflation + g, 4) for g in REAL_GROWTH
        },
        "return_at_this_years_payout": dividends + buybacks + inflation + 0.02,
        "growth_needed_for_8": needed,
        "gdp_growth_last_10_years": grown[-1],
        "gdp_growth_last_20_years": (gdp[last] / gdp[last - 80]) ** 0.05 - 1,
        "ten_year_spans": len(grown),
        "spans_that_grew_enough": len(long_ago),
        "last_span_that_grew_enough": max(long_ago),
        "paid_out_by_decade": {
            rows[i]["quarter"]: round(sum(paid(i)), 4) for i in range(last, 3, -40)
        },
    }
    body = {k: round(v, 4) if isinstance(v, float) else v for k, v in body.items()}
    (HERE / "result.json").write_text(json.dumps(body, indent=1) + "\n")
    print(json.dumps(body, indent=1))


if __name__ == "__main__":
    main()
