"""Audit which registrant each ADR-454 member-year points to (ADR-466).

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/ADR-454/audit_registrants.py <dir>``
where <dir> holds ``CIK<cik>.json`` from ``https://data.sec.gov/submissions/`` for every CIK in the
membership table, plus each older page that file lists ending on or after 2009-06-01. A missing
file stops the audit. Only form types, filing dates and period dates are read.
"""

import json
import pathlib
import sys
from datetime import date
from itertools import pairwise

import pandas as pd

from app.research.cross_sectional.adr454_calendar import (
    formation_dates_for,
    load_pinned_calendar,
)
from app.research.cross_sectional.preregistered_formation import (
    AnnualFiling,
    _eligible_filing,
)

EVIDENCE = pathlib.Path(__file__).resolve().parent


def _originals(
    submissions: pathlib.Path, cik: str
) -> tuple[str, list[AnnualFiling], list[date]]:
    issuer = json.loads((submissions / f"CIK{cik}.json").read_text())
    blocks = [issuer["filings"]["recent"]] + [
        json.loads((submissions / page["name"]).read_text())
        for page in issuer["filings"]["files"]
        if page["filingTo"] >= "2009-06-01"
    ]
    rows = [
        (date.fromisoformat(filed), date.fromisoformat(period))
        for block in blocks
        for form, filed, period in zip(
            block["form"], block["filingDate"], block["reportDate"], strict=True
        )
        if form == "10-K" and period
    ]
    filings = [
        AnnualFiling(cik, "10-K", filed, period, None, None, None, None)
        for filed, period in rows
    ]
    return issuer["name"], filings, sorted(filed for filed, _ in rows)


def main(submissions: pathlib.Path) -> None:
    years = json.loads((EVIDENCE / "membership-2011-2026.json").read_text())["years"]
    calendar = load_pinned_calendar(EVIDENCE.parents[2])
    formations = {f.year: f for f in formation_dates_for(calendar)}
    ciks = {cik for y in years.values() for _, cik, _ in y["rows"] if cik}
    issuers = {cik: _originals(submissions, cik) for cik in sorted(ciks)}
    missing: dict[str, list[dict[str, str | None]]] = {}
    for year in sorted(years):
        formation: pd.Timestamp = formations[int(year)]
        for ticker, cik, _ in years[year]["rows"]:
            if not cik:
                continue
            name, filings, filed = issuers[cik]
            if _eligible_filing(filings, formation, calendar.sessions) is None:
                later = [str(d) for d in filed if d > formation.date()]
                missing.setdefault(year, []).append(
                    {
                        "ticker": ticker,
                        "cik": cik,
                        "edgar_name": name,
                        "next_10k": later[0] if later else None,
                    }
                )
    changes = []
    ordered = sorted(years)
    for year, following in pairwise(ordered):
        later_cik = {ticker: cik for ticker, cik, _ in years[following]["rows"]}
        changes += [
            {"from": year, "to": following, "ticker": ticker, "ciks": [cik, after]}
            for ticker, cik, _ in years[year]["rows"]
            if cik and (after := later_cik.get(ticker)) and after != cik
        ]
    out = {
        "adr": "ADR-466",
        "issuers": len(ciks),
        "no_eligible_10k": missing,
        "same_ticker_cik_changes": changes,
    }
    (EVIDENCE / "registrant-audit.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
