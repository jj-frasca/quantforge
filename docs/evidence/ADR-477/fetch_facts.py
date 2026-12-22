"""Save the dividend and share-count facts of every ADR-467 registrant from EDGAR.

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/ADR-477/fetch_facts.py <dir>``

Only the tags below are kept. No earnings, sales, assets or other fundamental is saved or printed.
"""

import json
import pathlib
import sys
import time
import urllib.request

from app.research.cross_sectional.adr454_classes import class_keys, load_class_links

ADR454 = pathlib.Path(__file__).resolve().parent.parent / "ADR-454"
TAGS = (
    "CommonStockDividendsPerShareDeclared",
    "CommonStockDividendsPerShareCashPaid",
    "PaymentsOfDividendsCommonStock",
    "PaymentsOfOrdinaryDividends",
    "PaymentsOfDividends",
    "WeightedAverageNumberOfSharesOutstandingBasic",
    "WeightedAverageNumberOfShareOutstandingBasicAndDiluted",
)


def main(out: pathlib.Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    years = json.loads((ADR454 / "membership-2011-2026.json").read_text())["years"]
    membership = {int(y): [(r[0], r[1]) for r in v["rows"]] for y, v in years.items()}
    keys = class_keys(membership, load_class_links(ADR454 / "class-links.json"))
    failed = []
    for cik in sorted({str(c) for found in keys.ciks.values() for c in found}):
        path = out / f"{int(cik):010d}.json"
        if path.exists():
            continue
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{int(cik):010d}.json"
        request = urllib.request.Request(
            url, headers={"User-Agent": "QuantForge-research-bot"}
        )
        time.sleep(0.3)
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                facts = json.load(response)["facts"].get("us-gaap", {})
        except OSError as error:
            failed.append((cik, str(error)))
            continue
        path.write_text(json.dumps({t: facts[t]["units"] for t in TAGS if t in facts}))
    print(f"{len(list(out.iterdir()))} registrants, failed: {failed}")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
