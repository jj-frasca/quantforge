"""Download the ADR-474 fund filings from EDGAR into one directory.

    python3 fetch_filings.py <dir>

Lists every holdings report of the ADR-474 trusts with a report date from 2011-06 to 2026-06 and saves
it as <family>_<report date>_<form>_<accession>.<ext>. Files already present are kept. About 2,700
documents and several GB, at under three requests a second (the SEC limit is ten).
"""

import json
import pathlib
import sys
import time
import urllib.request

USER_AGENT = {"User-Agent": "QuantForge-research-bot"}
TRUSTS = {
    "dws": 888568,
    "vanguard": 36405,
    "dreyfus": 857114,
    "schwab": 904333,
    "federated": 861469,
    "ssga": 826686,
    "shelton": 778206,
    "fidelity": 819118,
    "trowe": 858581,
    "tiaa": 777535,
}
TEXT_FORMS = {"N-Q", "N-CSR", "N-CSRS", "NPORT-EX"}
FIRST, LAST = "2011-06-01", "2026-06-30"


def get(url: str) -> bytes:
    time.sleep(0.35)
    request = urllib.request.Request(url, headers=USER_AGENT)
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def filings(cik: int) -> list[dict[str, str]]:
    head = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
    pages = [head["filings"]["recent"]]
    for page in head["filings"]["files"]:
        pages.append(
            json.loads(get(f"https://data.sec.gov/submissions/{page['name']}"))
        )
    fields = ("form", "reportDate", "accessionNumber", "primaryDocument")
    return [
        dict(zip(fields, row, strict=True))
        for page in pages
        for row in zip(*(page[f] for f in fields), strict=True)
    ]


def main(out: pathlib.Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    failed = []
    for family, cik in TRUSTS.items():
        for f in filings(cik):
            form, reported, accession = f["form"], f["reportDate"], f["accessionNumber"]
            if not FIRST <= reported <= LAST:
                continue
            # Schwab Capital Trust files over 50 N-PORT series a quarter, mostly bond and foreign funds.
            if form == "NPORT-P" and family != "schwab":
                document = "primary_doc.xml"
            elif form in TEXT_FORMS:
                document = f["primaryDocument"]
            else:
                continue
            path = (
                out
                / f"{family}_{reported}_{form}_{accession}{pathlib.Path(document).suffix}"
            )
            if path.exists():
                continue
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{document}"
            try:
                path.write_bytes(get(url))
            except OSError as error:
                failed.append((path.name, str(error)))
    print(f"{len(list(out.iterdir()))} files, {len(failed)} failed: {failed}")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
