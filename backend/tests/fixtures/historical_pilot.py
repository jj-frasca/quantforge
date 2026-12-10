"""Reusable ADR452 constructed captures; no HTTP, real issuers or evidence claims.

Twenty distinct initial complete submissions plus five fixed update submissions
exercise the source geometry. Vendor frames contain a conspicuous future-price
sentinel; only their predeclared historical slice enters the canonical kernel.
"""

import csv
import gzip
import io
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from tests.unit.test_historical_original import constructed_claim, constructed_submission

from app.data.historical_original import IndexIdentity, OriginalClaim, extract_primary
from app.data.normalizers.ohlcv import OHLCVNormalizer, RawBar
from app.research.cross_sectional.historical_capture import (
    IDENTITY_URL,
    INDEX_URL,
    SECOND_INDEX_URL,
)
from app.research.cross_sectional.historical_pilot import (
    PROCESSING_END,
    PilotBundle,
    PilotPrice,
    PilotSecurity,
    PilotSnapshot,
)


@dataclass(frozen=True)
class ConstructedSubmission:
    symbol: str
    raw: bytes
    identity: IndexIdentity
    primary: bytes
    claim: OriginalClaim


@dataclass(frozen=True)
class ConstructedPilot:
    original_submissions: tuple[ConstructedSubmission, ...]
    update_submissions: tuple[ConstructedSubmission, ...]
    daily_index: bytes
    quarterly_index: bytes
    current_identity: bytes
    calendar_csv: bytes
    vendor_tables: dict[str, pd.DataFrame]
    sec_payloads: dict[str, bytes]
    bundle: PilotBundle


def _submission(symbol: str, cik: int, latest: int) -> ConstructedSubmission:
    raw, original_identity, primary = constructed_submission(
        symbol=symbol,
        cik=cik,
        latest=latest,
        gross_derived=True,
    )
    accession = f"0000999999-{latest + 1 - 2000:02d}-{cik - 9900000:06d}"
    raw = raw.replace(original_identity.accession.encode(), accession.encode())
    identity = IndexIdentity(
        cik=cik,
        form="10-K",
        filed_date=original_identity.filed_date,
        accession=accession,
        archive_path=f"edgar/data/{cik}/{accession}.txt",
    )
    extracted = extract_primary(raw, identity)
    assert extracted.primary == primary
    claim = constructed_claim(primary, identity, symbol=symbol, gross_derived=True)
    return ConstructedSubmission(symbol, raw, identity, primary, claim)


def _index(submissions: tuple[ConstructedSubmission, ...]) -> bytes:
    header = "CIK|Company Name|Form Type|Date Filed|Filename\n"
    rows = (
        f"{s.identity.cik}|CONSTRUCTED {s.symbol}|10-K|{s.identity.filed_date}|{s.identity.archive_path}\n"
        for s in reversed(submissions)  # Ordering must come from policy, not fixture order.
    )
    return (header + "".join(rows)).encode()


def _table(calendar: tuple[datetime, ...], *, benchmark: bool) -> pd.DataFrame:
    dates = [t.date() for t in calendar if not benchmark or t.year >= 2021]
    index = pd.DatetimeIndex(dates, tz="America/New_York", name="Date")
    frame = pd.DataFrame(
        {
            "Open": 100.0,
            "High": 100.0,
            "Low": 100.0,
            "Close": 100.0,
            "Adj Close": 100.0,
            "Volume": 1000,
            "Dividends": 0.0,
            "Stock Splits": 0.0,
        },
        index=index,
    )
    if not benchmark:
        frame.loc[pd.Timestamp("2026-12-08", tz="America/New_York")] = [
            999999.0,
            999999.0,
            999999.0,
            999999.0,
            999999.0,
            1000,
            0.0,
            0.0,
        ]
        frame["Volume"] = frame["Volume"].astype("int64")
    frame.attrs["fixture"] = "constructed source conformance only"
    return frame


def constructed_historical_pilot() -> ConstructedPilot:
    path = Path(__file__).resolve().parents[3] / "docs/evidence/ADR-453/calendar/sessions.csv.gz"
    calendar_csv = gzip.decompress(path.read_bytes())
    rows = csv.DictReader(io.StringIO(calendar_csv.decode()))
    calendar = tuple(datetime.fromisoformat(r["close_utc"]) for r in rows)
    originals = tuple(_submission(f"QFS{i:03d}", 9900000 + i, 2019) for i in range(1, 21))
    updates = tuple(_submission(s.symbol, s.identity.cik, 2020) for s in originals[:5])
    tables = {s.symbol: _table(calendar, benchmark=False) for s in originals[:5]}
    tables["SPY"] = _table(calendar, benchmark=True)

    def prices(symbol: str) -> PilotPrice:
        table = tables[symbol]
        used = table.loc[table.index.date < PROCESSING_END.date()]
        raw = [
            RawBar(
                timestamp=t.to_pydatetime(),
                open=float(r["Open"]),
                high=float(r["High"]),
                low=float(r["Low"]),
                close=float(r["Close"]),
                adj_close=float(r["Adj Close"]),
                volume=int(r["Volume"]),
            )
            for t, r in used.iterrows()
        ]
        bars = tuple(OHLCVNormalizer().normalize(raw, symbol, "yfinance"))
        benchmark = symbol == "SPY"
        return PilotPrice(
            symbol=symbol,
            bars=bars,
            splits=tuple((t.date(), float(r["Stock Splits"])) for t, r in table.iterrows()),
            basis_vintage=datetime(2026, 12, 8).date(),
            source_reference="CONSTRUCTED preserved full table; historical-only canonical slice",
            request_start=datetime(2021, 1, 4, tzinfo=UTC)
            if benchmark
            else datetime(2017, 1, 1, tzinfo=UTC),
            request_end=PROCESSING_END if benchmark else datetime(2026, 12, 9, tzinfo=UTC),
            adapter_version="constructed-yfinance-original-normalizer",
            git_revision="a" * 40,
            historical_processing_end=PROCESSING_END,
        )

    securities = tuple(
        PilotSecurity(
            symbol=first.symbol,
            cik=first.identity.cik,
            sic_code="3571",
            snapshots=tuple(PilotSnapshot(s.primary, s.identity, s.claim) for s in (first, second)),
            prices=prices(first.symbol),
            class_continuity_assumption="CONSTRUCTED: conditional stable original/current ordinary class",
            vendor_continuity_assumption="CONSTRUCTED: vendor identity, complete actions and price truth assumed",
        )
        for first, second in zip(originals[:5], updates, strict=True)
    )
    daily = _index(originals)
    quarterly = _index(updates)
    identity = json.dumps(
        {
            "fields": ["cik", "name", "ticker", "exchange"],
            "data": [
                [s.identity.cik, f"CONSTRUCTED {s.symbol}", s.symbol, "NYSE"] for s in originals
            ],
        },
        separators=(",", ":"),
    ).encode()
    payloads = {
        "https://www.sec.gov/Archives/" + s.identity.archive_path: s.raw
        for s in (*originals, *updates)
    }
    payloads.update({INDEX_URL: daily, SECOND_INDEX_URL: quarterly, IDENTITY_URL: identity})
    bundle = PilotBundle(
        calendar,
        securities,
        prices("SPY"),
        "Actual sealed XNYS calendar; wholly constructed financial/source observations",
    )
    return ConstructedPilot(
        originals, updates, daily, quarterly, identity, calendar_csv, tables, payloads, bundle
    )
