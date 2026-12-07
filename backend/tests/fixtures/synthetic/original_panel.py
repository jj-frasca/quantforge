"""Fixed constructed ADR431 source fixture; no issuer, vendor or exchange evidence."""

import hashlib
from datetime import UTC, date, datetime
from decimal import Decimal

import pandas as pd

from app.data.models import PriceBar
from app.data.original_filing_bundle import OriginalFiling, OriginalPeriod
from app.research.cross_sectional.original_filing_panel import (
    EventAudit,
    OriginalPanelBundle,
    PanelSecurity,
    PriceEvidence,
    SecurityAudit,
)

# Independent fixture specification, not derived from the source verifier's whitelist.
_TAGS = {
    "revenue": "RevenueFromContractWithCustomerExcludingAssessedTax",
    "net_income": "NetIncomeLoss",
    "eps": "EarningsPerShareDiluted",
    "shares_diluted": "WeightedAverageNumberOfDilutedSharesOutstanding",
    "total_assets": "Assets",
    "total_current_assets": "AssetsCurrent",
    "total_current_liabilities": "LiabilitiesCurrent",
    "long_term_debt": "LongTermDebtNoncurrent",
    "gross_profit": "GrossProfit",
    "operating_cash_flow": "NetCashProvidedByUsedInOperatingActivities",
    "retained_earnings": "RetainedEarningsAccumulatedDeficit",
    "total_equity": "StockholdersEquity",
    "capex": "PaymentsToAcquirePropertyPlantAndEquipment",
}
_VALUES = {
    "revenue": 1000,
    "net_income": 100,
    "eps": 10,
    "shares_diluted": 10,
    "total_assets": 2000,
    "total_current_assets": 800,
    "total_current_liabilities": 400,
    "long_term_debt": 500,
    "gross_profit": 400,
    "operating_cash_flow": 150,
    "retained_earnings": 300,
    "total_equity": 1200,
    "capex": 50,
}
_INSTANT = {
    "total_assets",
    "total_current_assets",
    "total_current_liabilities",
    "long_term_debt",
    "retained_earnings",
    "total_equity",
}
_IMPROVED = {
    "net_income": 150,
    "eps": 15,
    "total_current_assets": 1000,
    "long_term_debt": 400,
    "gross_profit": 800,
    "operating_cash_flow": 200,
}


def constructed_filing(
    symbol: str,
    cik: int,
    *,
    updated: bool,
    filed_date: date,
    improved: bool = False,
) -> OriginalFiling:
    """Create the fixed source bytes and explicit original-node audit claims."""
    years = (2018, 2019, 2020) if updated else (2017, 2018, 2019)
    parts = [
        '<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance" '
        'xmlns:us-gaap="http://fasb.org/us-gaap/2020-01-31" '
        'xmlns:dei="http://xbrl.sec.gov/dei/2020-01-31" '
        'xmlns:iso4217="http://www.xbrl.org/2003/iso4217">'
    ]
    for year in years:
        entity = (
            '<xbrli:entity><xbrli:identifier scheme="http://www.sec.gov/CIK">'
            f"{cik:010d}</xbrli:identifier></xbrli:entity>"
        )
        parts.extend(
            [
                f'<xbrli:context id="D{year}">{entity}<xbrli:period>'
                f"<xbrli:startDate>{year}-01-01</xbrli:startDate>"
                f"<xbrli:endDate>{year}-12-31</xbrli:endDate>"
                "</xbrli:period></xbrli:context>",
                f'<xbrli:context id="I{year}">{entity}<xbrli:period>'
                f"<xbrli:instant>{year}-12-31</xbrli:instant>"
                "</xbrli:period></xbrli:context>",
            ]
        )
    parts.extend(
        [
            '<xbrli:unit id="USD"><xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unit>',
            '<xbrli:unit id="shares"><xbrli:measure>xbrli:shares</xbrli:measure></xbrli:unit>',
            '<xbrli:unit id="USDpershare"><xbrli:divide><xbrli:unitNumerator>'
            "<xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unitNumerator>"
            "<xbrli:unitDenominator><xbrli:measure>xbrli:shares</xbrli:measure>"
            "</xbrli:unitDenominator></xbrli:divide></xbrli:unit>",
        ]
    )
    periods = []
    for year in years:
        values = {**_VALUES, **(_IMPROVED if improved and year == 2020 else {})}
        for role, value in values.items():
            tag = _TAGS[role]
            context = f"{'I' if role in _INSTANT else 'D'}{year}"
            unit = (
                "USDpershare" if role == "eps" else "shares" if role == "shares_diluted" else "USD"
            )
            parts.append(
                f'<us-gaap:{tag} id="{role}_{year}" contextRef="{context}" '
                f'unitRef="{unit}" decimals="0">{value}</us-gaap:{tag}>'
            )
        periods.append(
            OriginalPeriod(
                fiscal_year=year,
                start=date(year, 1, 1),
                end=date(year, 12, 31),
                fact_ids=tuple((role, f"{role}_{year}") for role in _VALUES),
            )
        )
    covers = {
        "EntityCentralIndexKey": f"{cik:010d}",
        "DocumentType": "10-K",
        "DocumentFiscalPeriodFocus": "FY",
        "DocumentFiscalYearFocus": str(years[-1]),
        "DocumentPeriodEndDate": f"{years[-1]}-12-31",
        "DocumentAnnualReport": "true",
        "DocumentTransitionReport": "false",
        "TradingSymbol": symbol,
        "Security12bTitle": "Common Stock",
        "SecurityExchangeName": "NYSE",
    }
    for tag, value in covers.items():
        parts.append(f'<dei:{tag} id="cover_{tag}" contextRef="D{years[-1]}">{value}</dei:{tag}>')
    parts.append("</xbrli:xbrl>")
    document = "\n".join(parts).encode()
    return OriginalFiling(
        document=document,
        sha256=hashlib.sha256(document).hexdigest(),
        source_url=f"https://example.invalid/constructed/{symbol}/{years[-1]}.xml",
        retrieved_at=datetime(2025, 1, 2, tzinfo=UTC),
        filed_date=filed_date,
        accession=f"{cik:010d}-{filed_date.year % 100:02d}-{2 if updated else 1:06d}",
        symbol=symbol,
        cik=cik,
        entity_name=f"CONSTRUCTED {symbol}",
        periods=tuple(periods),
        cover_ids=tuple((tag, f"cover_{tag}") for tag in covers),
        audit_reference="CONSTRUCTED complete original-node audit; not issuer evidence",
    )


def constructed_panel_bundle() -> OriginalPanelBundle:
    """Return the full fixed source/price/audit fixture specified before execution."""
    calendar = tuple(
        t.to_pydatetime()
        for t in pd.bdate_range("2017-01-02 21:00", "2025-01-01 21:00", tz="UTC", normalize=False)
    )
    evaluation = tuple(t for t in calendar if t.date() >= date(2021, 1, 4))[:504]
    vintage = date(2025, 1, 1)

    def prices(symbol: str) -> PriceEvidence:
        return PriceEvidence(
            symbol=symbol,
            bars=tuple(
                PriceBar(
                    symbol=symbol,
                    timestamp_utc=stamp,
                    open=Decimal(100),
                    high=Decimal(100),
                    low=Decimal(100),
                    close=Decimal(100),
                    volume=1000,
                    adj_factor=Decimal(1),
                    source="yfinance",
                )
                for stamp in calendar
            ),
            expected_sessions=calendar,
            adjustment_basis_vintage=vintage,
            source_reference="CONSTRUCTED flat canonical bars; no vendor acquisition",
        )

    securities = []
    for cik, symbol in enumerate(("QFA", "QFB", "QFC", "QFD", "QFE"), 1):
        event = f"CONSTRUCTED {symbol} complete no-change audit; not historical evidence".encode()
        securities.append(
            PanelSecurity(
                filings=(
                    constructed_filing(symbol, cik, updated=False, filed_date=date(2020, 1, 10)),
                    constructed_filing(
                        symbol,
                        cik,
                        updated=True,
                        filed_date=evaluation[230].date(),
                        improved=symbol == "QFE",
                    ),
                ),
                prices=prices(symbol),
                audit=SecurityAudit(
                    span_start=date(2017, 1, 1),
                    span_end=vintage,
                    adjustment_basis_vintage=vintage,
                    inventory_complete=True,
                    same_share_basis=True,
                    continuity_assumption="CONSTRUCTED same common class and no capital changes",
                    inventory_reference="CONSTRUCTED complete synthetic inventory",
                    events=(
                        EventAudit(
                            document=event,
                            sha256=hashlib.sha256(event).hexdigest(),
                            event_date=date(2020, 1, 1),
                            audit_reference="CONSTRUCTED independent audit assertion",
                            disposition="NO_CHANGE",
                        ),
                    ),
                ),
            )
        )
    return OriginalPanelBundle(
        calendar=calendar,
        evaluation_sessions=evaluation,
        securities=tuple(securities),
        benchmark=prices("SPY"),
        calendar_complete_assertion="CONSTRUCTED weekday calendar, not actual exchange sessions",
        synthetic_calendar=True,
    )
