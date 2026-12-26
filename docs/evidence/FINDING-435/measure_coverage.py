"""FINDING-435: how many US companies do two fund families price at one quarter end?

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/FINDING-435/measure_coverage.py <dir>``

Downloads the Vanguard Index Funds and CREF shareholder reports for nine dates, and the SEC filing
index of the same time, into <dir>. Writes coverage.json beside this file: counts only. It compares
prices across families on one date and never across dates, so it computes no return.
"""

import hashlib
import json
import pathlib
import sys
import time
import urllib.request
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import pairwise

from app.data.fund_schedules import implied_prices, normalise_issuer, parse_schedule

HERE = pathlib.Path(__file__).resolve().parent
USER_AGENT = {"User-Agent": "QuantForge-research-bot"}
TRUSTS = {"vanguard": 36405, "cref": 777535}
DATES = {
    "2004-12-31": ("2004/QTR4", "2005/QTR1"),
    "2006-06-30": ("2006/QTR2", "2006/QTR3"),
    "2008-12-31": ("2008/QTR4", "2009/QTR1"),
    "2010-12-31": ("2010/QTR4", "2011/QTR1"),
    "2012-12-31": ("2012/QTR4", "2013/QTR1"),
    "2014-06-30": ("2014/QTR2", "2014/QTR3"),
    "2016-06-30": ("2016/QTR2", "2016/QTR3"),
    "2019-12-31": ("2019/QTR4", "2020/QTR1"),
    "2022-06-30": ("2022/QTR2", "2022/QTR3"),
}
REPORTS = ("10-K", "10-Q", "10-K405", "20-F", "40-F")
Band = tuple[float, float]


def get(url: str) -> bytes:
    time.sleep(0.2)
    request = urllib.request.Request(url, headers=USER_AGENT)
    with urllib.request.urlopen(request, timeout=120) as response:
        return bytes(response.read())


def save(path: pathlib.Path, url: str) -> pathlib.Path:
    if not path.exists():
        path.write_bytes(get(url))
    return path


def fund_reports(out: pathlib.Path) -> list[tuple[str, str, pathlib.Path]]:
    found = []
    for family, cik in TRUSTS.items():
        head = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
        pages = [head["filings"]["recent"]]
        for page in head["filings"]["files"]:
            pages.append(
                json.loads(get(f"https://data.sec.gov/submissions/{page['name']}"))
            )
        fields = ("form", "reportDate", "accessionNumber", "primaryDocument")
        for page in pages:
            for form, date, accession, document in zip(
                *(page[f] for f in fields), strict=True
            ):
                if form in ("N-CSR", "N-CSRS") and date in DATES:
                    url = (
                        f"https://www.sec.gov/Archives/edgar/data/{cik}/"
                        f"{accession.replace('-', '')}/{document}"
                    )
                    path = out / f"{family}_{date}_{accession}.htm"
                    found.append((family, date, save(path, url)))
    return found


def read_report(path: pathlib.Path) -> dict[str, list[Band]]:
    holdings = parse_schedule(path.read_bytes().decode("utf-8", errors="replace"))
    rows: dict[str, list[Band]] = defaultdict(list)
    for holding, implied in zip(holdings, implied_prices(holdings), strict=True):
        if implied is not None and implied.band < 0.05 * implied.price:
            issuer, letter = normalise_issuer(holding.name)
            rows[f"{issuer}|{letter}"].append((implied.price, implied.band))
    return dict(rows)


def company_numbers(paths: list[pathlib.Path]) -> dict[str, set[int]]:
    """Company numbers by normalised name, for filers of company reports in the quarters given."""
    numbers: dict[str, set[int]] = defaultdict(set)
    for path in paths:
        for line in path.read_text(encoding="latin-1").splitlines():
            cells = line.split("|")
            if len(cells) == 5 and cells[2].removesuffix("/A") in REPORTS:
                numbers[normalise_issuer(cells[1])[0]].add(int(cells[0]))
    return numbers


def agree(a: list[Band], b: list[Band]) -> bool:
    return any(abs(p - q) <= u + v + 0.01 for p, u in a for q, v in b)


def main(out: pathlib.Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    reports = fund_reports(out)
    with ProcessPoolExecutor(6) as pool:
        read = list(pool.map(read_report, [path for _, _, path in reports]))
    priced: dict[str, dict[str, dict[str, list[Band]]]] = defaultdict(dict)
    for (family, date, _), rows in zip(reports, read, strict=True):
        priced[date].setdefault(family, {}).update(rows)

    result: dict[str, dict[str, int]] = {}
    seen: dict[str, set[int]] = {}
    either: dict[str, set[str]] = {}
    held: dict[str, dict[str, int]] = {}
    for date, quarters in DATES.items():
        numbers = company_numbers(
            [
                save(
                    out / f"master-{q.replace('/', '-')}.idx",
                    f"https://www.sec.gov/Archives/edgar/full-index/{q}/master.idx",
                )
                for q in quarters
            ]
        )
        a, b = priced[date]["vanguard"], priced[date]["cref"]
        one = {
            key: next(iter(numbers[name]))
            for key in a.keys() | b.keys()
            if len(numbers.get(name := key.split("|")[0], ())) == 1
        }
        both = [k for k in one if k in a and k in b]
        good = {k: one[k] for k in both if agree(a[k], b[k])}
        seen[date] = set(one.values())
        either[date] = {k.split("|")[0] for k in a.keys() | b.keys()}
        held[date] = {k.split("|")[0]: n for k, n in good.items()}
        result[date] = {
            "companies_priced_by_either_family": len(seen[date]),
            "classes_priced_by_both": len(both),
            "classes_agreed": len(good),
            "companies_agreed": len(set(good.values())),
        }
    dates = list(DATES)
    for first, second in pairwise(dates):
        result[first]["agreed_companies_gone_by_next_date"] = sum(
            n not in seen[second] and name not in either[second]
            for name, n in held[first].items()
        )
    files = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(out.iterdir())
    }
    body = {"finding": "FINDING-435", "dates": result, "files": files}
    (HERE / "coverage.json").write_text(json.dumps(body, indent=1) + "\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
