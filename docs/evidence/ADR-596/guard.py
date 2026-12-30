"""Which 10-K filers of early 2016 may be read: every company tied to a sealed study is left out first (ADR-596).

python3 -I guard.py RAW_FOLDER EVIDENCE_FOLDER OUT_FOLDER
RAW_FOLDER holds the SEC's form indexes, cik-lookup-data.txt and company_tickers.json. No filing is opened.
"""

import csv
import gzip
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

SEED = "ADR-596 pilot 2016Q1"
SUFFIX = set(
    "INC INCORPORATED CORP CORPORATION CO COMPANY COMPANIES LTD LIMITED LLC LP PLC NV SA AG HOLDINGS "
    "HOLDING GROUP THE OF AND NEW DE MD NY NJ PA VA OH MN TX CA NEVADA DELAWARE TRUST".split()
)
COMMON = 60
CLOSED_WORDS = ("BANCORP", "BANCSHARES", "BANKSHARES")


STATE = re.compile(r"/[A-Z ]{2,}/?|\\[A-Z]+\\?")
MARKS = str.maketrans("", "", ".'’")
OTHER = re.compile(r"[^A-Z0-9]+")


def words(name: str) -> tuple[str, ...]:
    text = STATE.sub(" ", name.upper()).translate(MARKS)
    return tuple(w for w in OTHER.sub(" ", text).split() if w not in SUFFIX)


def index_rows(path: Path, form: str):
    with gzip.open(path, "rt", encoding="latin-1") as f:
        for line in f:
            if line.startswith(form + " "):
                left, cik, day, file = line.rstrip().rsplit(None, 3)
                if line[len(form) :].startswith("  "):
                    yield left[len(form) :].strip(), int(cik), day, file


def sealed_ciks(evidence: Path, tickers: dict[str, int]) -> set[int]:
    def load(name: str):
        path = evidence / name
        opener = gzip.open if name.endswith("gz") else open
        with opener(path, "rt") as f:
            return json.load(f)

    ciks: set[int] = set()
    by_symbol: dict[str, int] = {}
    for year in load("ADR-454/membership-2011-2026.json")["years"].values():
        if year["unresolved"]:
            raise SystemExit("a member has no company number")
        for symbol, cik, *_ in year["rows"]:
            ciks.add(int(cik))
            by_symbol[symbol.replace("-", ".")] = int(cik)
    for name in (
        "ADR-454/cik-map-2011-2013.json",
        "ADR-454/membership-overrides.json",
        "ADR-454/class-links.json",
        "ADR-454/registrant-audit.json",
        "ADR-474/aliases.json",
        "ADR-478/terminals.json",
    ):
        ciks |= {
            int(c) for c in re.findall(r"\b0\d{9}\b(?!-\d\d-)", json.dumps(load(name)))
        }
    missing = []
    for name in ("ADR-418", "ADR-442", "ADR-448"):
        file = "cohort-1.json.gz" if name == "ADR-448" else "cohort.json.gz"
        for entry in load(f"{name}/{file}")["full_roster"]:
            symbol = entry if isinstance(entry, str) else entry["symbol"]
            symbol = symbol.replace("-", ".")
            found = [c for c in (by_symbol.get(symbol), tickers.get(symbol)) if c]
            ciks |= set(found)
            if not found:
                missing.append(symbol)
    if missing:
        raise SystemExit(f"{len(missing)} roster symbols have no company number")
    return ciks


def main() -> None:
    raw, evidence, out = (Path(a) for a in sys.argv[1:4])
    with open(raw / "tickers.json") as f:
        tickers = {
            r["ticker"].replace("-", "."): int(r["cik_str"])
            for r in json.load(f).values()
        }
    names: dict[int, set[tuple[str, ...]]] = defaultdict(set)
    owners: dict[tuple[str, ...], set[int]] = defaultdict(set)
    with open(raw / "ciknames.txt", encoding="latin-1") as f:
        for line in f:
            name, _, cik = line.rstrip().rstrip(":").rpartition(":")
            key = words(name)
            if cik.isdigit() and key:
                names[int(cik)].add(key)
                owners[key].add(int(cik))

    direct = sealed_ciks(evidence, tickers)
    nameless = sorted(c for c in direct if not names.get(c))
    if nameless:
        raise SystemExit(
            f"{len(nameless)} sealed companies have no name in the SEC's list"
        )
    same_name = {c for d in direct for n in names[d] for c in owners[n]}
    firsts = Counter(n[0] for n in owners)

    def stem(name: tuple[str, ...]) -> tuple[str, ...]:
        return name[:1] if firsts[name[0]] <= COMMON else name[:2]

    stems = {stem(n) for c in direct for n in names[c]}
    rare = {s[0] for s in stems if len(s) == 1 and len(s[0]) > 3}

    proxies = {
        cik
        for quarter in ("2015-QTR1", "2015-QTR2", "2015-QTR3", "2015-QTR4")
        for _, cik, _, _ in index_rows(raw / f"form-{quarter}.gz", "DEF 14A")
    }
    reports: dict[str, dict] = {}
    for name, cik, day, path in index_rows(raw / "form-2016-QTR1.gz", "10-K"):
        accession = path.rsplit("/", 1)[1].removesuffix(".txt")
        reports.setdefault(accession, {"filed": day, "filers": {}})["filers"][cik] = (
            name
        )
    per_filer = Counter(c for r in reports.values() for c in r["filers"])

    counts: Counter[str] = Counter()
    open_list = []
    for accession, row in sorted(reports.items()):
        filers = row["filers"]
        known = {
            n
            for c, name in filers.items()
            for n in names.get(c, set()) | {words(name)}
            if n
        }
        if set(filers) & direct:
            reason = "sealed company number"
        elif set(filers) & same_name:
            reason = "same name as a sealed company"
        elif any(stem(n) in stems for n in known):
            reason = "name begins like a sealed company"
        elif any(w in rare for n in known for w in n):
            reason = "name contains a rare word of a sealed company"
        elif len(filers) > 1:
            reason = "several filers in one report"
        elif per_filer[next(iter(filers))] > 1:
            reason = "two reports in the quarter"
        elif next(iter(filers)) not in proxies:
            reason = "no proxy statement in 2015"
        else:
            cik, name = next(iter(filers.items()))
            if any(w in CLOSED_WORDS for w in words(name)):
                reason = "bank by name"
            else:
                reason = "open"
                order = hashlib.sha256(f"{SEED}|{cik:010d}".encode()).hexdigest()
                open_list.append((order, cik, accession, row["filed"], name))
        counts[reason] += 1

    open_list.sort()
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "open.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["order", "cik", "accession", "filed", "name"])
        writer.writerows((o[:16], c, a, d, n) for o, c, a, d, n in open_list)
    receipt = {
        "sealed_company_numbers": len(direct),
        "with_same_name": len(same_name | direct),
        "name_beginnings": len(stems),
        "reports": len(reports),
        "outcome": dict(counts.most_common()),
        "inputs_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(raw.iterdir())
        },
        "open_csv_sha256": hashlib.sha256((out / "open.csv").read_bytes()).hexdigest(),
    }
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
