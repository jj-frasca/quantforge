from collections.abc import Callable
from typing import Any, NamedTuple

from app.data.fundamentals import (
    FundamentalsHistory,
    FundamentalSnapshot,
    parse_company_facts,
    parse_company_facts_history,
)


class SicClassification(NamedTuple):
    """SEC's SIC industry classification (ADR-095/146): the numeric code and its free-text
    description, both from the one submissions call -- either can be absent independently
    (some shell/ETF filers omit one or the other)."""

    code: str | None
    description: str | None


JsonFetcher = Callable[[str], dict[str, Any]]

_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
_COMPANY_FACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
_SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik:010d}.json"


class SecEdgarFundamentalsSource:
    """Fetches citation-backed fundamentals from SEC EDGAR (ADR-017).

    The HTTP glue is isolated in ``_http_get_json`` (injectable) so CIK resolution + fetch
    orchestration are unit-testable without the network. EDGAR requires a descriptive
    ``User-Agent`` and asks for <= 10 req/s. The ticker->CIK map is fetched once per instance.
    """

    source = "SEC EDGAR"

    def __init__(self, user_agent: str, fetcher: JsonFetcher | None = None) -> None:
        self._user_agent = user_agent
        self._fetch_json = fetcher or self._http_get_json
        self._ticker_to_cik: dict[str, int] | None = None
        self._primary_tickers: list[str] | None = None

    def fetch(self, symbol: str) -> FundamentalSnapshot:
        cik = self._cik_for(symbol)
        facts = self._fetch_json(_COMPANY_FACTS_URL.format(cik=cik))
        return parse_company_facts(facts, symbol.upper())

    def fetch_history(self, symbol: str) -> FundamentalsHistory:
        """Multi-year fundamentals for a symbol (ADR-022), for valuation-vs-own-history + DCF."""
        cik = self._cik_for(symbol)
        facts = self._fetch_json(_COMPANY_FACTS_URL.format(cik=cik))
        return parse_company_facts_history(facts, symbol.upper())

    def fetch_sic(self, symbol: str) -> SicClassification:
        """The company's SEC SIC industry classification -- numeric code and description (ADR-095/
        146) -- from one submissions call. Either field is None when that key is absent (some
        shell/ETF filers omit one or the other)."""
        cik = self._cik_for(symbol)
        submission = self._fetch_json(_SUBMISSIONS_URL.format(cik=cik))
        code = submission.get("sic")
        description = submission.get("sicDescription")
        return SicClassification(
            code=str(code) if code else None,
            description=str(description) if description else None,
        )

    def all_tickers(self) -> list[str]:
        """Every ticker in SEC's company_tickers map — the CIK universe the fundamental discovery
        sweep walks so it eventually gets through every US public filer (ADR-029)."""
        self._ensure_ticker_map()
        assert self._ticker_to_cik is not None  # populated by _ensure_ticker_map
        return sorted(self._ticker_to_cik)

    def current_ciks(self) -> set[int]:
        """Every CIK in SEC's current ticker map (ADR-435)."""
        self._ensure_ticker_map()
        assert self._ticker_to_cik is not None  # populated by _ensure_ticker_map
        return set(self._ticker_to_cik.values())

    def primary_tickers(self) -> list[str]:
        """First-listed ticker per CIK, sorted (ADR-434). SEC lists an issuer's primary common
        ticker before its preferreds, warrants, rights and notes."""
        self._ensure_ticker_map()
        assert self._primary_tickers is not None  # populated by _ensure_ticker_map
        return sorted(self._primary_tickers)

    def _ensure_ticker_map(self) -> None:
        if self._ticker_to_cik is None or self._primary_tickers is None:
            mapping = self._fetch_json(_TICKERS_URL)
            ordered = [mapping[key] for key in sorted(mapping, key=int)]
            self._ticker_to_cik = {
                str(entry["ticker"]).upper(): int(entry["cik_str"]) for entry in ordered
            }
            first: dict[int, str] = {}
            for entry in ordered:
                first.setdefault(int(entry["cik_str"]), str(entry["ticker"]).upper())
            self._primary_tickers = list(first.values())

    def cik_for(self, symbol: str) -> int:
        """The CIK SEC's ticker map assigns `symbol` -- the identity a response must echo (ADR-461)."""
        return self._cik_for(symbol)

    def _cik_for(self, symbol: str) -> int:
        self._ensure_ticker_map()
        assert self._ticker_to_cik is not None  # populated by _ensure_ticker_map
        cik = self._ticker_to_cik.get(symbol.upper())
        if cik is None:
            raise ValueError(f"no CIK found for ticker {symbol!r} in SEC ticker map")
        return cik

    def _http_get_json(
        self, url: str
    ) -> dict[str, Any]:  # pragma: no cover - network glue, live test
        import json
        import urllib.request

        request = urllib.request.Request(url, headers={"User-Agent": self._user_agent})
        with urllib.request.urlopen(request, timeout=30) as response:
            data: dict[str, Any] = json.load(response)
        return data
