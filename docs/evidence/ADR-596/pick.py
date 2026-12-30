"""The first 40 allowed companies, from filing headers only (ADR-596).

python3 -I pick.py OPEN_CSV HEADER_FOLDER OUT_CSV
HEADER_FOLDER holds ACCESSION.hdr files. The script names the next header it needs and stops.
"""

import csv
import re
import sys
from pathlib import Path

WANTED = 40
FIRST_END, LAST_END = "20151226", "20160103"


def verdict(header: str, cik: int) -> str:
    """Why a report is passed over, or "kept". Nothing in the report itself is looked at."""
    form = re.search(r"CONFORMED SUBMISSION TYPE:\s*(\S+)", header)
    period = re.search(r"CONFORMED PERIOD OF REPORT:\s*(\d{8})", header)
    filers = [int(c) for c in re.findall(r"CENTRAL INDEX KEY:\s*(\d+)", header)]
    industry = re.search(r"STANDARD INDUSTRIAL CLASSIFICATION:.*?\[(\d{4})\]", header)
    if not form or form[1] != "10-K":
        return "not an original 10-K"
    if set(filers) != {cik}:
        return "another filer in the header"
    if not period or not FIRST_END <= period[1] <= LAST_END:
        return "year does not end with 2015"
    if not industry:
        return "no industry code"
    if 6000 <= int(industry[1]) <= 6999:
        return "financial company"
    return "kept"


def main() -> None:
    source, headers, out = (Path(a) for a in sys.argv[1:4])
    rows, kept = [], 0
    with open(source) as f:
        for row in csv.DictReader(f):
            if kept == WANTED:
                break
            path = headers / f"{row['accession']}.hdr"
            if not path.exists():
                print(f"NEED {row['cik']} {row['accession']}")
                return
            result = verdict(path.read_text(encoding="latin-1"), int(row["cik"]))
            kept += result == "kept"
            rows.append((row["cik"], row["accession"], row["filed"], result))
    with open(out, "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["cik", "accession", "filed", "outcome"])
        writer.writerows(rows)
    print(f"{kept} kept of {len(rows)} headers read")


if __name__ == "__main__":
    main()
