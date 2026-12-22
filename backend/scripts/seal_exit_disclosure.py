"""List sealed-cohort eligible names whose common stock may have left before the seal.

Usage: PYTHONPATH=. uv run python scripts/seal_exit_disclosure.py ../docs/evidence/ADR-448/cohort-<i>.json.gz

ADR-448 RUNBOOK seal step 4 (FINDING-393). Disclosure only: it never changes a seal. It reads the
sealed eligible list, the CIKs of the pool the seal used, and SEC filing metadata; no prices or
scores. Prints every name not classified ``none``, then counts per category.
"""

import gzip
import json
import re
import subprocess
import sys
import time
import urllib.request
from collections import Counter
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path

from app.research.cross_sectional.seal_exit_disclosure import (
    REMOVAL_FORMS,
    Disclosure,
    classify,
    exit_filings,
)

USER_AGENT = "QuantForge-research-bot"
TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"
DOC_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{folder}/primary_doc.xml"
LOOKBACK = timedelta(days=365)
_CLASS = re.compile(rb"<descriptionClassSecurity>(.*?)</descriptionClassSecurity>", re.DOTALL)

Fetch = Callable[[str], bytes]
ReadPool = Callable[[str], list[dict[str, object]]]


def sec_get(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        body: bytes = response.read()
    return body


def pool_at(revision: str) -> list[dict[str, object]]:
    raw = subprocess.run(
        ["git", "show", f"{revision}:data/fundamentals_pool.json"],
        check=True,
        capture_output=True,
    ).stdout
    rows: list[dict[str, object]] = json.loads(raw)
    return rows


def _disclose(
    cik: int, map_cik: int | None, seal: datetime, fetch: Fetch, pause: float
) -> Disclosure:
    subs = json.loads(fetch(SUBMISSIONS_URL.format(cik=cik)))
    filings = exit_filings(subs, seal, lookback=LOOKBACK)
    class_text: dict[str, str] = {}
    for filing in filings:
        if filing.form not in REMOVAL_FORMS:
            continue
        time.sleep(pause)
        folder = filing.accession.replace("-", "")
        try:
            match = _CLASS.search(fetch(DOC_URL.format(cik=cik, folder=folder)))
        except OSError:
            continue
        if match:
            class_text[filing.accession] = match.group(1).decode().strip()
    return classify(cik, map_cik, filings, class_text)


def main(
    argv: list[str],
    fetch: Fetch = sec_get,
    read_pool: ReadPool = pool_at,
    pause: float = 0.15,
) -> int:
    cohort = json.loads(gzip.decompress(Path(argv[0]).read_bytes()))
    seal = datetime.fromisoformat(str(cohort["sealed_at"]).replace("Z", "+00:00"))
    pool_ciks = {str(r["symbol"]): int(str(r["cik"])) for r in read_pool(cohort["input_revision"])}
    ticker_map = {
        str(v["ticker"]).replace(".", "-"): int(v["cik_str"])
        for v in json.loads(fetch(TICKERS_URL)).values()
    }
    counts: Counter[str] = Counter()
    print("symbol\tpool_cik\tcategory\tfilings accepted before the seal (or reason)")
    for symbol in cohort["selection"]["eligible"]:
        cik = pool_ciks.get(symbol)
        if cik is None:
            counts["unknown"] += 1
            print(f"{symbol}\t-\tunknown\tno pool CIK")
            continue
        time.sleep(pause)
        try:
            found = _disclose(cik, ticker_map.get(symbol), seal, fetch, pause)
        except (OSError, ValueError) as exc:
            counts["unknown"] += 1
            print(f"{symbol}\t{cik}\tunknown\tfetch failed: {exc}")
            continue
        counts[found.category] += 1
        if found.category != "none":
            print(f"{symbol}\t{cik}\t{found.category}\t{'; '.join(found.filings)}")
    print("counts: " + " ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
