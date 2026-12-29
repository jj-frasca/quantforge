"""List new company offers that mention holders of fewer than 100 shares.

SEC text search only: no price, order or signal. From backend/:
    PYTHONPATH=. uv run python scripts/small_holder_offers.py 2026-12-01

It shows offers by listed companies for their own shares, for cash or for another company's
shares. Read each document before acting: a mention is not yet a promise to take small holders in
full. ADR-574 tested the cash offers. ADR-581 tested the exchanges, and ADR-582 follows new ones.

A parent's own offer document may leave out the words, as Medtronic's did in September 2026. So it
also shows registrations of the shares to be handed out, which come weeks or months earlier.
"""

import argparse
import json
import re
import time
import urllib.parse
import urllib.request
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any
from urllib.error import HTTPError

from app.research.equity.sec_frames import HEADERS

SEARCH = "https://efts.sec.gov/LATEST/search-index?"
WORDS = ('"odd lots"', '"odd lot"')
SWAP_WORDS = '"exchange offer" "odd lots" "subject to proration"'
PAGE = 100
WAITS = (1, 2, 4, 8)
NAME = re.compile(r"^(?P<company>.+?)\s+\((?P<tickers>[A-Z][A-Z0-9 ,.\-]*)\)\s+\(CIK \d+\)$")


@dataclass(frozen=True, order=True)
class Offer:
    day: str
    tickers: str
    company: str
    link: str


def _complete(answer: dict[str, Any]) -> list[dict[str, Any]]:
    hits = answer["hits"]
    if hits["total"]["value"] > PAGE:
        raise ValueError("the answer is incomplete; ask for a later start date")
    found: list[dict[str, Any]] = hits["hits"]
    return found


def _link(hit: dict[str, Any]) -> str:
    number, document = hit["_id"].split(":")
    path = f"{int(hit['_source']['ciks'][0])}/{number.replace('-', '')}/{document}"
    return f"https://www.sec.gov/Archives/edgar/data/{path}"


def listed_offers(answers: Iterable[dict[str, Any]]) -> list[Offer]:
    """New offers of companies with a ticker, oldest first; amendments are left out."""
    found: dict[str, Offer] = {}
    for hit in (hit for answer in answers for hit in _complete(answer)):
        source = hit["_source"]
        name = NAME.match(source["display_names"][0])
        if name is None or source["form"] != "SC TO-I" or source["adsh"] in found:
            continue
        offer = Offer(source["file_date"], name["tickers"], name["company"], _link(hit))
        found[source["adsh"]] = offer
    return sorted(found.values())


def coming_swaps(answer: dict[str, Any]) -> list[Offer]:
    """The latest registration of each company whose shares a parent may hand out."""
    latest: dict[str, Offer] = {}
    for hit in sorted(_complete(answer), key=lambda hit: str(hit["_source"]["file_date"])):
        company = hit["_source"]["display_names"][0].split("  (CIK")[0]
        latest[company] = Offer(hit["_source"]["file_date"], "", company, _link(hit))
    return sorted(latest.values())


def _fetch(url: str) -> dict[str, Any]:
    request = urllib.request.Request(url, headers=HEADERS)
    for wait in WAITS:
        time.sleep(wait)
        try:
            with urllib.request.urlopen(request, timeout=60) as answer:
                body: dict[str, Any] = json.loads(answer.read())
        except HTTPError:
            continue
        if "hits" in body:
            return body
    raise SystemExit("the SEC's text search gave no list; try again later")


def _show(offers: list[Offer]) -> None:
    for offer in offers:
        print(f"{offer.day}  {offer.tickers:<12} {offer.company}\n    {offer.link}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start", help="first filing day, such as 2026-12-01")
    start = parser.parse_args(argv).start
    today = datetime.now(UTC).date().isoformat()
    span = {"dateRange": "custom", "startdt": start, "enddt": today}
    urls = [
        SEARCH + urllib.parse.urlencode({"q": words, **span, "forms": "SC TO-I"}) for words in WORDS
    ]
    offers = listed_offers([_fetch(url) for url in urls])
    _show(offers)
    print(f"{len(offers)} offers since {start}\n")
    query = {"q": SWAP_WORDS, **span, "forms": "S-4,S-1,F-4"}
    swaps = coming_swaps(_fetch(SEARCH + urllib.parse.urlencode(query)))
    _show(swaps)
    print(f"{len(swaps)} coming exchanges registered since {start}")


if __name__ == "__main__":
    main()
