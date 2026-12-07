"""ADR431: original-node extraction before complete offline panel evaluation."""

import hashlib
import importlib
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

XBRLI = "http://www.xbrl.org/2003/instance"
GAAP = "http://fasb.org/us-gaap/2020-01-31"
DEI = "http://xbrl.sec.gov/dei/2020-01-31"
IX = "http://www.xbrl.org/2013/inlineXBRL"

FACTS = (
    ("revenue", "Revenues", "100", "usd", False),
    ("net_income", "NetIncomeLoss", "10", "usd", False),
    ("eps", "EarningsPerShareDiluted", "2", "per_share", False),
    ("shares_diluted", "WeightedAverageNumberOfDilutedSharesOutstanding", "5", "shares", False),
    ("total_assets", "Assets", "200", "usd", True),
    ("total_current_assets", "AssetsCurrent", "80", "usd", True),
    ("total_current_liabilities", "LiabilitiesCurrent", "40", "usd", True),
    ("long_term_debt", "LongTermDebtNoncurrent", "30", "usd", True),
    ("gross_profit", "GrossProfit", "40", "usd", False),
    ("operating_cash_flow", "NetCashProvidedByUsedInOperatingActivities", "15", "usd", False),
    ("retained_earnings", "RetainedEarningsAccumulatedDeficit", "40", "usd", True),
    ("total_equity", "StockholdersEquity", "100", "usd", True),
    ("capex", "PaymentsToAcquirePropertyPlantAndEquipment", "5", "usd", False),
)
COVERS = (
    ("EntityCentralIndexKey", "1"),
    ("DocumentType", "10-K"),
    ("DocumentFiscalPeriodFocus", "FY"),
    ("DocumentFiscalYearFocus", "2020"),
    ("DocumentPeriodEndDate", "2020-12-31"),
    ("DocumentAnnualReport", "true"),
    ("DocumentTransitionReport", "false"),
    ("TradingSymbol", "QFSYN"),
    ("Security12bTitle", "Common Stock"),
    ("SecurityExchangeName", "NYSE"),
)


def _api() -> Any:
    return importlib.import_module("app.data.original_filing_bundle")


def _document() -> bytes:
    contexts = []
    facts = []
    for year in (2019, 2020):
        for instant in (False, True):
            identity = f"i{year}" if instant else f"d{year}"
            period = (
                f"<xbrli:instant>{year}-12-31</xbrli:instant>"
                if instant
                else f"<xbrli:startDate>{year}-01-01</xbrli:startDate>"
                f"<xbrli:endDate>{year}-12-31</xbrli:endDate>"
            )
            contexts.append(
                f'<xbrli:context id="{identity}"><xbrli:entity>'
                '<xbrli:identifier scheme="http://www.sec.gov/CIK">0000000001'
                "</xbrli:identifier></xbrli:entity>"
                f"<xbrli:period>{period}</xbrli:period></xbrli:context>"
            )
        for field, tag, value, unit, instant in FACTS:
            context = f"i{year}" if instant else f"d{year}"
            facts.append(
                f'<g:{tag} id="{field}_{year}" contextRef="{context}" unitRef="{unit}">'
                f"{value}</g:{tag}>"
            )
    cover = [
        f'<dei:{name} id="{name}" contextRef="d2020">{value}</dei:{name}>' for name, value in COVERS
    ]
    return (
        f'<xbrli:xbrl xmlns:xbrli="{XBRLI}" xmlns:g="{GAAP}" xmlns:dei="{DEI}" '
        f'xmlns:iso4217="http://www.xbrl.org/2003/iso4217" xmlns:ix="{IX}" '
        'xmlns:ixt="http://www.xbrl.org/inlineXBRL/transformation/2020-02-12" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
        + "".join(contexts)
        + '<xbrli:unit id="usd"><xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unit>'
        + '<xbrli:unit id="shares"><xbrli:measure>xbrli:shares</xbrli:measure></xbrli:unit>'
        + '<xbrli:unit id="per_share"><xbrli:divide><xbrli:unitNumerator>'
        "<xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unitNumerator>"
        "<xbrli:unitDenominator><xbrli:measure>xbrli:shares</xbrli:measure>"
        "</xbrli:unitDenominator></xbrli:divide></xbrli:unit>"
        + "".join(facts + cover)
        + "</xbrli:xbrl>"
    ).encode()


def _claim(raw: bytes | None = None, **updates: Any) -> Any:
    api = _api()
    raw = raw if raw is not None else _document()
    values: dict[str, Any] = {
        "document": raw,
        "sha256": hashlib.sha256(raw).hexdigest(),
        "source_url": "https://example.invalid/constructed-original.xml",
        "retrieved_at": datetime(2026, 12, 7, tzinfo=UTC),
        "filed_date": date(2021, 3, 1),
        "accession": "0000000001-21-000001",
        "symbol": "QFSYN",
        "cik": 1,
        "entity_name": "Constructed issuer",
        "periods": tuple(
            api.OriginalPeriod(
                fiscal_year=year,
                start=date(year, 1, 1),
                end=date(year, 12, 31),
                fact_ids=tuple((field, f"{field}_{year}") for field, *_ in FACTS),
            )
            for year in (2019, 2020)
        ),
        "cover_ids": tuple((name, name) for name, _ in COVERS),
        "audit_reference": "constructed-independent-audit-v1",
    }
    values.update(updates)
    return api.OriginalFiling(**values)


def _replace(old: str, new: str) -> bytes:
    raw = _document()
    assert old.encode() in raw
    return raw.replace(old.encode(), new.encode(), 1)


def test_original_nodes_produce_complete_attributed_history() -> None:
    claim = _claim()
    verified = _api().verify_original_filing(claim)
    assert verified.claim == claim
    assert verified.history.symbol == verified.symbol == "QFSYN"
    assert verified.cik == verified.history.cik == 1
    assert verified.filed_date == claim.filed_date
    assert verified.source_sha256 == claim.sha256
    assert verified.security_title == "Common Stock" and verified.exchange == "NYSE"
    assert verified.audit_reference == claim.audit_reference
    assert verified.history.accession_number == claim.accession
    assert len(verified.history.years) == 2
    latest = verified.history.years[-1]
    assert latest.revenue == 100 and latest.eps == 2 and latest.shares_diluted == 5
    assert latest.free_cash_flow == 10 and latest.price is None
    assert latest.total_assets == 200 and latest.gross_profit == 40
    with pytest.raises((ValueError, TypeError)):
        verified.claim.symbol = "CHANGED"


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('unitRef="usd">100</g:Revenues>', 'unitRef="shares">100</g:Revenues>'),
        (
            '<g:Revenues id="revenue_2019" contextRef="d2019" unitRef="usd">100</g:Revenues>',
            '<g:Assets id="revenue_2019" contextRef="d2019" unitRef="usd">100</g:Assets>',
        ),
        (">100</g:Revenues>", ">NaN</g:Revenues>"),
        ('contextRef="d2019" unitRef="usd">100', 'contextRef="i2019" unitRef="usd">100'),
        ("<xbrli:endDate>2019-12-31", "<xbrli:endDate>2019-12-30"),
        ('scheme="http://www.sec.gov/CIK">0000000001', 'scheme="http://www.sec.gov/CIK">2'),
        ('scheme="http://www.sec.gov/CIK"', 'scheme="https://example.invalid/CIK"'),
        (">10-K</dei:DocumentType>", ">10-K/A</dei:DocumentType>"),
        (">false</dei:DocumentTransitionReport>", ">true</dei:DocumentTransitionReport>"),
        (">QFSYN</dei:TradingSymbol>", ">OTHER</dei:TradingSymbol>"),
        (
            ">Common Stock</dei:Security12bTitle>",
            ">Preferred convertible into Common Stock</dei:Security12bTitle>",
        ),
        (">NYSE</dei:SecurityExchangeName>", ">OTC</dei:SecurityExchangeName>"),
        (
            'id="SecurityExchangeName" contextRef="d2020"',
            'id="SecurityExchangeName" contextRef="i2020"',
        ),
        (
            'xmlns:g="http://fasb.org/us-gaap/2020-01-31"',
            'xmlns:g="https://evil.invalid/us-gaap/2020-01-31"',
        ),
        ('iso4217="http://www.xbrl.org/2003/iso4217"', 'iso4217="https://evil.invalid/iso4217"'),
        ('id="revenue_2019"', 'id="revenue_2020"'),
        ('id="revenue_2019" contextRef=', 'id="revenue_2019" xsi:nil="true" contextRef='),
    ],
)
def test_contradictory_source_refuses(old: str, new: str) -> None:
    with pytest.raises(ValueError):
        _api().verify_original_filing(_claim(_replace(old, new)))


@pytest.mark.parametrize(
    "raw",
    [
        b'<!DOCTYPE x [<!ENTITY attack "100">]><x/>',
        b"<not-closed>",
        b'<?xml version="1.0" encoding="ISO-8859-1"?><x/>',
        b"\xff<x/>",
    ],
)
def test_unsafe_or_unsupported_source_refuses(raw: bytes) -> None:
    with pytest.raises(ValueError):
        _api().verify_original_filing(_claim(raw))


def test_digest_chronology_and_incomplete_claims_refuse() -> None:
    api = _api()
    claim = _claim()
    cases = [
        {"sha256": "0" * 64},
        {"filed_date": date(2020, 12, 30)},
        {"retrieved_at": datetime(2020, 12, 31, tzinfo=UTC)},
        {"periods": claim.periods[:1]},
        {"audit_reference": ""},
        {"cik": True},
        {"cover_ids": claim.cover_ids[:-1]},
    ]
    for updates in cases:
        with pytest.raises(ValueError):
            api.verify_original_filing(claim.model_copy(update=updates))
    gap = claim.periods[-1].model_copy(update={"start": date(2020, 1, 2)})
    with pytest.raises(ValueError):
        api.verify_original_filing(claim.model_copy(update={"periods": (claim.periods[0], gap)}))
    missing = claim.periods[-1].model_copy(update={"fact_ids": claim.periods[-1].fact_ids[:-1]})
    with pytest.raises(ValueError):
        api.verify_original_filing(
            claim.model_copy(update={"periods": (claim.periods[0], missing)})
        )


def test_financial_context_dimensions_refuse() -> None:
    raw = _replace("</xbrli:entity>", "<xbrli:segment/></xbrli:entity>")
    with pytest.raises(ValueError):
        _api().verify_original_filing(_claim(raw))


def test_inline_grouping_scale_and_sign_are_derived_from_original_node() -> None:
    raw = _replace(
        '<g:Revenues id="revenue_2019" contextRef="d2019" unitRef="usd">100</g:Revenues>',
        '<ix:nonFraction id="revenue_2019" name="g:Revenues" contextRef="d2019" '
        'unitRef="usd" format="ixt:num-dot-decimal" scale="2" sign="-">1,234.50</ix:nonFraction>',
    )
    result = _api().verify_original_filing(_claim(raw))
    assert result.history.years[0].revenue == -123450.0
    for old, new in [
        ('format="ixt:num-dot-decimal"', 'format="ixt:unknown"'),
        ('scale="2"', 'scale="0.5"'),
        ('sign="-"', 'sign="+"'),
        ('unitRef="usd" format=', 'continuedAt="other" unitRef="usd" format='),
    ]:
        with pytest.raises(ValueError):
            _api().verify_original_filing(_claim(raw.replace(old.encode(), new.encode())))


@given(value=st.integers(-1000000, 1000000), scale=st.integers(-6, 6))
@settings(max_examples=30)
def test_original_numeric_scale_projection_property(value: int, scale: int) -> None:
    text = str(abs(value))
    sign = ' sign="-"' if value < 0 else ""
    raw = _replace(
        '<g:Revenues id="revenue_2019" contextRef="d2019" unitRef="usd">100</g:Revenues>',
        '<ix:nonFraction id="revenue_2019" name="g:Revenues" contextRef="d2019" '
        f'unitRef="usd" scale="{scale}"{sign}>{text}</ix:nonFraction>',
    )
    result = _api().verify_original_filing(_claim(raw))
    assert result.history.years[0].revenue == float(Decimal(value).scaleb(scale))


def test_exact_extraction_is_independent_of_decimal_context_precision() -> None:
    from decimal import localcontext
    from fractions import Fraction

    original = Decimal("12345678901234567890.125")
    raw = _replace(
        '<g:Revenues id="revenue_2019" contextRef="d2019" unitRef="usd">100</g:Revenues>',
        '<ix:nonFraction id="revenue_2019" name="g:Revenues" contextRef="d2019" '
        f'unitRef="usd" scale="-2">{original}</ix:nonFraction>',
    )
    with localcontext() as context:
        context.prec = 6
        result = _api().verify_original_filing(_claim(raw))
    exact = dict(dict(result.exact_values)[2019])["revenue"]
    assert Decimal(exact) == Decimal("123456789012345678.90125")
    assert result.history.years[0].revenue == float(Fraction(original) / 100)


@pytest.mark.parametrize("text", ["9" * 400, "0." + "0" * 400 + "1"])
def test_unrepresentable_model_operand_refuses(text: str) -> None:
    raw = _replace(
        '<g:Revenues id="revenue_2019" contextRef="d2019" unitRef="usd">100</g:Revenues>',
        f'<g:Revenues id="revenue_2019" contextRef="d2019" unitRef="usd">{text}</g:Revenues>',
    )
    with pytest.raises(ValueError, match="representable"):
        _api().verify_original_filing(_claim(raw))


def test_wrong_concept_with_valid_xml_and_basic_eps_substitution_refuse() -> None:
    raw = _replace(
        '<g:Revenues id="revenue_2019" contextRef="d2019" unitRef="usd">100</g:Revenues>',
        '<g:Assets id="revenue_2019" contextRef="d2019" unitRef="usd">100</g:Assets>',
    )
    with pytest.raises(ValueError, match="concept"):
        _api().verify_original_filing(_claim(raw))
    raw = _document().replace(b"EarningsPerShareDiluted", b"EarningsPerShareBasic")
    with pytest.raises(ValueError, match="concept"):
        _api().verify_original_filing(_claim(raw))


def test_class_title_and_exchange_literal_supported_domain() -> None:
    raw = _replace(
        ">Common Stock</dei:Security12bTitle>",
        ">Class B Common Stock</dei:Security12bTitle>",
    ).replace(b">NYSE</dei:SecurityExchangeName>", b">nasdaq</dei:SecurityExchangeName>")
    result = _api().verify_original_filing(_claim(raw))
    assert result.security_title == "Class B Common Stock" and result.exchange == "NASDAQ"
