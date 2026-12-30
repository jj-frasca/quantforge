"""Build the price table of ADR-586 from offers.csv and Yahoo daily closes.

Usage: python3 -I docs/evidence/ADR-586/build.py OFFERS_CSV OUT_CSV

The table holds vendor prices, so it stays outside the repository. Only counts are printed.
"""

import csv
import datetime as dt
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

WAIT, HOLD = 15, 60  # trading days
LAST = dt.date(2026, 12, 24)
NEW_YORK = ZoneInfo("America/New_York")


def closes(symbol: str) -> tuple[dict[dt.date, float], list[dt.date]]:
    """Closes without dividends added back, and the days of splits."""
    address = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
        "?period1=1104537600&period2=1798000000&interval=1d&events=split"
    )
    request = urllib.request.Request(
        address, headers={"User-Agent": "research-bot/1.0"}
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=20) as reply:
                found = json.load(reply)["chart"]["result"][0]
            break
        except urllib.error.HTTPError as error:
            if error.code == 404:
                return {}, []
            time.sleep(3)
    else:
        raise SystemExit(f"no answer for {symbol} after {attempt + 1} tries")
    prices = found["indicators"]["quote"][0].get("close") or []
    days = [
        dt.datetime.fromtimestamp(t, NEW_YORK).date()
        for t in found.get("timestamp") or []
    ]
    splits = (found.get("events") or {}).get("splits") or {}
    return (
        {day: price for day, price in zip(days, prices) if price and day <= LAST},
        [
            dt.datetime.fromtimestamp(s["date"], NEW_YORK).date()
            for s in splits.values()
        ],
    )


def main() -> None:
    with open(sys.argv[1], newline="") as file:
        offers = list(csv.DictReader(file))
    market = sorted(closes("SPY")[0])
    series = {
        symbol: (closes(symbol), closes(f"X{symbol}X"))
        for symbol in sorted({o["symbol"] for o in offers if o["symbol"]})
    }
    table, why = [], {}
    for offer in offers:
        ended = dt.date.fromisoformat(offer["ended"])
        after = [day for day in market if day > ended]
        reason = None
        if not offer["symbol"]:
            reason = "no symbol today"
        elif len(after) < WAIT + HOLD:
            reason = "not over yet"
        else:
            bought, sold = after[WAIT - 1], after[WAIT + HOLD - 1]
            (price, splits), (value, other) = series[offer["symbol"]]
            if not all(
                day in part for day in (bought, sold) for part in (price, value)
            ):
                reason = "price or asset value missing"
            elif any(bought < day <= sold for day in splits + other):
                reason = "split while held"
        if reason:
            why[reason] = why.get(reason, 0) + 1
            continue
        table.append(
            [bought, sold, offer["symbol"]]
            + [f"{part[day]:.6f}" for day in (bought, sold) for part in (price, value)]
        )
    table.sort()
    with open(sys.argv[2], "w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            [
                "bought",
                "sold",
                "symbol",
                "paid",
                "value_bought",
                "received",
                "value_sold",
            ]
        )
        writer.writerows(table)
    with open(sys.argv[2], "rb") as file:
        print(len(offers), why, len(table), hashlib.sha256(file.read()).hexdigest())


if __name__ == "__main__":
    main()
