"""Audit outstanding order principal only. Run directly with Python 3.12."""

import csv
import hashlib
from collections import Counter
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "ADR-577/offerings.csv"
PIN = "3cd37ab943c7ba2bf7bf79651f095392d6a0aee8b4e0c24e1cfd3cdff9c23a81"
CASH = 100_000
DAY = timedelta(days=1)


def commitments(orders: list[tuple[date, Fraction]], *, weekdays: bool) -> Counter:
    totals = Counter()
    for first, wanted in orders:
        totals[first.strftime("%Y-%m")] += wanted
    outstanding = Counter()
    for first, wanted in orders:
        total = totals[first.strftime("%Y-%m")]
        assigned = wanted * min(1, Fraction(CASH, total))
        day, remaining = first, 25
        while remaining:
            day -= DAY
            outstanding[day] += assigned
            if not weekdays or day.weekday() < 5:
                remaining -= 1
    return outstanding


def audit() -> None:
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == PIN
    orders = []
    with SOURCE.open(newline="") as source:
        for row in csv.DictReader(source):
            first = date.fromisoformat(row["first_day"])
            if not "2007-01" <= first.strftime("%Y-%m") <= "2026-10":
                continue
            if row["outcome"] == "closed" or (
                row["outcome"] == "open" and row["close"].strip()
            ):
                orders.append((first, Fraction(row["most"])))
    assert len(orders) == 116
    for weekdays in (False, True):
        ledger = commitments(orders, weekdays=weekdays)
        peak = max(ledger.values())
        when = min(day for day, value in ledger.items() if value == peak)
        components = Counter()
        for first, amount in orders:
            if commitments([(first, amount)], weekdays=weekdays)[when]:
                components[first.strftime("%Y-%m")] += 1
        print("weekdays" if weekdays else "calendar", when, peak, dict(components))
        print("calendar days above account", sum(x > CASH for x in ledger.values()))


def controls() -> None:
    jan, feb = date(2025, 1, 31), date(2025, 2, 3)
    orders = [(jan, 25000)] * 4 + [(jan, 12500), (feb, 25000)]
    calendar = commitments(orders, weekdays=False)
    assert calendar[jan - 25 * DAY] == CASH
    assert calendar[jan - 26 * DAY] == 0
    assert calendar[jan - DAY] == 125000
    assert calendar[jan] == 25000 and calendar[feb] == 0
    business = commitments(orders, weekdays=True)
    assert business[jan - 35 * DAY] == CASH
    assert business[jan - 36 * DAY] == 0
    assert business[feb - DAY] == 25000
    assert business == commitments(list(reversed(orders)), weekdays=True)


if __name__ == "__main__":
    controls()
    audit()
