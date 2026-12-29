"""FINDING-435: do share counts in one index fund show the splits ADR-475 already confirmed?

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-435/check_share_counts.py <dir>``

<dir> holds the Vanguard Index Funds reports of ADR-474 from 2012-12 to 2018-12 and the SEC filing
indexes saved by measure_coverage.py. Every report is checked against the SHA-256 in ADR-474's
filings.json.gz. Uses share counts only: it reads no price. Writes share_counts.json beside this file.
"""

import gzip
import hashlib
import json
import pathlib
import re
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise
from statistics import median

from app.data.fund_schedules import normalise_issuer, parse_schedule
from app.data.fund_splits import SMALL_RATIOS, WHOLE_RATIOS

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from measure_coverage import company_numbers  # noqa: E402

FIRST, LAST = "2012-12", "2018-12"
FUND_START = re.compile(r"Common\s+Stocks?\s*(?:<[^>]*>\s*)*\(\s*\d")
MIN_LENGTH = 300_000
TOLERANCE, MOVED = 0.06, 0.2


def largest_fund(path: pathlib.Path) -> dict[str, float]:
    """Share count by name in the fund that holds the most names."""
    text = path.read_bytes().decode("utf-8", errors="replace")
    starts = [m.start() for m in FUND_START.finditer(text)] + [len(text)]
    best: dict[str, float] = {}
    for a, b in pairwise(starts):
        if b - a < MIN_LENGTH:
            continue
        fund: dict[str, float] = {}
        for holding in parse_schedule("<table><tr><td>" + text[a:b]):
            issuer, letter = normalise_issuer(holding.name)
            if issuer and holding.shares >= 1000:
                fund.setdefault(f"{issuer}|{letter}", holding.shares)
        best = max(best, fund, key=len)
    return best


def simple_ratio(factor: float) -> float | None:
    near = min((*WHOLE_RATIOS, *SMALL_RATIOS), key=lambda r: abs(factor / r - 1))
    moved = abs(factor - 1) > MOVED
    return near if moved and abs(factor / near - 1) < TOLERANCE else None


def main(folder: pathlib.Path) -> None:
    digests = json.loads(
        gzip.decompress((HERE.parent / "ADR-474/filings.json.gz").read_bytes())
    )
    paths = {}
    for path in sorted(folder.glob("[Vv]anguard_*.htm")):
        name = path.name[0].lower() + path.name[1:]
        if name in digests and FIRST <= name.split("_")[1][:7] <= LAST:
            if hashlib.sha256(path.read_bytes()).hexdigest() != digests[name]:
                raise ValueError(f"{name} is not the document ADR-474 read")
            paths[name.split("_")[1][:7]] = path
    with ProcessPoolExecutor(6) as pool:
        funds = dict(zip(paths, pool.map(largest_fund, paths.values()), strict=True))
    numbers = company_numbers(sorted(folder.glob("master-201[2-9]*.idx")))

    factors = {}
    for a, b in pairwise(sorted(funds)):
        changes = {k: funds[b][k] / n for k, n in funds[a].items() if k in funds[b]}
        typical = median(changes.values())
        factors[a, b] = {k: v / typical for k, v in changes.items()}
    flagged = sum(
        simple_ratio(f) is not None for v in factors.values() for f in v.values()
    )

    known = json.loads((HERE.parent / "ADR-475/splits.json").read_text())["accepted"]
    outcome: Counter[str] = Counter()
    missed = []
    for split in known:
        if not (split["after"] >= FIRST and split["by"] <= LAST):
            continue
        cik = int(split["class_key"].split(":")[0])
        found = [
            f
            for (a, b), v in factors.items()
            if a <= split["after"] and split["by"] <= b
            for k, f in v.items()
            if cik in numbers.get(k.split("|")[0], ())
        ]
        ratios = [r for f in found if (r := simple_ratio(f)) is not None]
        if not found:
            outcome["name not matched"] += 1
        elif any(abs(r / split["ratio"] - 1) < 0.01 for r in ratios):
            outcome["shown"] += 1
        else:
            outcome["not shown"] += 1
            missed.append([split["class_key"], split["by"]])
    body = {
        "finding": "FINDING-435",
        "reports": len(funds),
        "position_pairs": sum(len(v) for v in factors.values()),
        "pairs_near_a_split_ratio": flagged,
        "known_splits": dict(sorted(outcome.items())),
        "known_splits_not_shown": missed,
    }
    (HERE / "share_counts.json").write_text(json.dumps(body, indent=1) + "\n")
    print(json.dumps(body, indent=1))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
