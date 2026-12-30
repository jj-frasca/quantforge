"""A second check of open.csv with separate code (ADR-596): no sealed company number may be on it.

python3 -I check.py EVIDENCE_FOLDER TICKERS_JSON OPEN_CSV
"""

import csv
import gzip
import json
import re
import sys
from pathlib import Path

evidence, tickers, open_csv = (Path(a) for a in sys.argv[1:4])
with open(open_csv) as f:
    opened = {int(r["cik"]) for r in csv.DictReader(f)}

sealed = set()
for folder in ("ADR-454", "ADR-474", "ADR-478"):
    for path in (evidence / folder).glob("*.json"):
        found = re.finditer(r"(?<![\d-])0(\d{9})(?![\d-])", path.read_text())
        sealed |= {int(m[1]) for m in found}

today = {r["ticker"]: r["cik_str"] for r in json.loads(tickers.read_text()).values()}
roster = set()
for name in ("ADR-448/cohort-1", "ADR-442/cohort", "ADR-418/cohort"):
    with gzip.open(evidence / f"{name}.json.gz") as g:
        roster |= {s.replace(".", "-") for s in json.load(g)["full_roster"]}
listed = {today[s] for s in roster if s in today}

print(f"{len(sealed)} sealed numbers, {len(listed)} of {len(roster)} roster symbols")
print(f"on the open list: {len(opened & sealed)} and {len(opened & listed)}")
sys.exit(1 if opened & (sealed | listed) else 0)
