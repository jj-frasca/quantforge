"""ADR-517, historical operating margins only. Run from the repository root."""

import gzip
import hashlib
import json
import subprocess
from decimal import Decimal

ARCHIVE = "4487c1129:docs/evidence/ADR-496/margins-dossier-tags.json.gz"
PIN = "0d677dea57939eaca436c104aa923c218150230a6a29386f322d1630b86a00d8"
YEARS = range(2013, 2023)


def decode(raw):
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError("archive digest mismatch")
    return json.loads(gzip.decompress(raw), parse_float=Decimal, parse_int=Decimal)


def starts(history):
    if not set(history).issubset(range(2009, 2026)):
        raise ValueError("outside historical archive")
    for year in YEARS:
        if not all(year - i in history for i in range(5)):
            continue
        latest = history[year]
        if Decimal(".02") <= latest < Decimal(".40"):
            average = sum(history[year - i] for i in range(5)) / 5
            yield year, (latest, average, history.get(year + 3))


def measure(rows, baseline):
    """Mean observed advantage and marginal extrema, in percentage points."""
    score = radius = Decimal(0)
    known = 0
    for row in rows:
        latest, average, end = row
        half = (latest + average) / 2
        if end is None:
            radius += abs(row[baseline] - half)
        else:
            score += abs(row[baseline] - end) - abs(half - end)
            known += 1
    return (
        100 * score / known if known else None,
        100 * (score - radius) / len(rows),
        100 * (score + radius) / len(rows),
    )


def report(archive):
    groups = {str(year): [] for year in YEARS}
    eligible, observed = set(), set()
    for issuer, history in archive.items():
        for year, row in starts({int(k): v for k, v in history.items()}):
            groups[str(year)].append(row)
            eligible.add(issuer)
            if row[2] is not None:
                observed.add(issuer)
    pooled = [row for group in groups.values() for row in group]
    known = sum(row[2] is not None for row in pooled)
    counts = len(pooled), len(eligible), known, len(observed), len(pooled) - known
    if counts != (9642, 2163, 7943, 1678, 1699):
        raise ValueError(f"unexpected archive coverage {counts}")
    groups["All"] = pooled
    passed = True
    print(
        "Start | Total | Missing | vs latest (observed, low, high) | vs mean (observed, low, high)"
    )
    for year, rows in groups.items():
        fields = [year, str(len(rows)), str(sum(r[2] is None for r in rows))]
        for index in (0, 1):
            scores = measure(rows, index)
            passed = passed and scores[1] > 0
            fields.append(
                ", ".join(f"{s:+.4f}" if s is not None else "NA" for s in scores)
            )
        print(" | ".join(fields))
    print("Robust superiority:", passed)


if __name__ == "__main__":
    report(decode(subprocess.check_output(["git", "show", ARCHIVE])))
