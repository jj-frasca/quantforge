"""Restricted original-node claims for the complete offline panel (ADR-431).

This checks retained-byte/node agreement, not SEC authenticity, first publication,
external fiscal interpretation or the completeness of a security-event audit.
"""

import hashlib
import math
import re
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from typing import Any

from lxml import etree  # type: ignore[import-untyped]
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory

_XBRLI = "http://www.xbrl.org/2003/instance"
_ISO = "http://www.xbrl.org/2003/iso4217"
_XSI = "http://www.w3.org/2001/XMLSchema-instance"
_IX = {"http://www.xbrl.org/2013/inlineXBRL", "http://www.xbrl.org/2008/inlineXBRL"}
_SEC_SCHEME = "http://www.sec.gov/CIK"
_TITLE = {"Common Stock", "Common Shares", "Class A Common Stock", "Class B Common Stock"}
_EXCHANGES = {name.casefold(): name for name in ("NYSE", "NASDAQ", "NYSE American", "NYSE Arca")}
_COVER = (
    "EntityCentralIndexKey",
    "DocumentType",
    "DocumentFiscalPeriodFocus",
    "DocumentFiscalYearFocus",
    "DocumentPeriodEndDate",
    "DocumentAnnualReport",
    "DocumentTransitionReport",
    "TradingSymbol",
    "Security12bTitle",
    "SecurityExchangeName",
)
# Exact role -> (supported concepts, required unit, instant). No tag selection occurs.
_FIELDS: dict[str, tuple[tuple[str, ...], str, bool]] = {
    "revenue": (
        ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet"),
        "USD",
        False,
    ),
    "net_income": (("NetIncomeLoss",), "USD", False),
    "eps": (("EarningsPerShareDiluted",), "USD/shares", False),
    "shares_diluted": (("WeightedAverageNumberOfDilutedSharesOutstanding",), "shares", False),
    "total_assets": (("Assets",), "USD", True),
    "total_current_assets": (("AssetsCurrent",), "USD", True),
    "total_current_liabilities": (("LiabilitiesCurrent",), "USD", True),
    "long_term_debt": (("LongTermDebtNoncurrent", "LongTermDebt"), "USD", True),
    "gross_profit": (("GrossProfit",), "USD", False),
    "operating_cash_flow": (
        (
            "NetCashProvidedByUsedInOperatingActivities",
            "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
        ),
        "USD",
        False,
    ),
    "retained_earnings": (("RetainedEarningsAccumulatedDeficit",), "USD", True),
    "total_equity": (
        (
            "StockholdersEquity",
            "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
        ),
        "USD",
        True,
    ),
    "capex": (("PaymentsToAcquirePropertyPlantAndEquipment",), "USD", False),
}
_GROUP_FORMATS = {
    ("http://www.xbrl.org/inlineXBRL/transformation/2011-07-31", "numdotdecimal"),
    ("http://www.xbrl.org/inlineXBRL/transformation/2015-02-26", "numdotdecimal"),
    ("http://www.xbrl.org/inlineXBRL/transformation/2020-02-12", "num-dot-decimal"),
    ("http://www.xbrl.org/inlineXBRL/transformation/2022-02-16", "num-dot-decimal"),
}


class _Claim(BaseModel):
    model_config = ConfigDict(
        frozen=True, extra="forbid", strict=True, revalidate_instances="always"
    )


def _roles(pairs: tuple[tuple[str, str], ...], expected: set[str]) -> dict[str, str]:
    result = dict(pairs)
    if len(result) != len(pairs) or set(result) != expected:
        raise ValueError("missing, duplicate or unsupported source role")
    if any(not value or value != value.strip() for value in result.values()):
        raise ValueError("source node IDs must be nonempty literal IDs")
    return result


class OriginalPeriod(_Claim):
    fiscal_year: int = Field(gt=0)
    start: date
    end: date
    fact_ids: tuple[tuple[str, str], ...]

    @model_validator(mode="after")
    def validate_period(self) -> "OriginalPeriod":
        if self.start >= self.end:
            raise ValueError("annual period start must precede end")
        _roles(self.fact_ids, set(_FIELDS))
        return self


class OriginalFiling(_Claim):
    document: bytes
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    source_url: str = Field(min_length=1)
    retrieved_at: AwareDatetime
    filed_date: date
    accession: str = Field(pattern=r"^\d{10}-\d{2}-\d{6}$")
    symbol: str = Field(min_length=1)
    cik: int = Field(gt=0)
    entity_name: str = Field(min_length=1)
    periods: tuple[OriginalPeriod, ...]
    cover_ids: tuple[tuple[str, str], ...]
    audit_reference: str = Field(min_length=1)

    @field_validator("retrieved_at")
    @classmethod
    def utc_observation(cls, value: datetime) -> datetime:
        return value.astimezone(UTC)

    @field_validator("source_url", "entity_name", "audit_reference")
    @classmethod
    def nonblank_claim(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("external metadata claim must not be blank")
        return value

    @field_validator("symbol")
    @classmethod
    def normalized_symbol(cls, value: str) -> str:
        if re.fullmatch(r"[A-Z0-9]+(?:[.\-][A-Z0-9]+)*", value) is None:
            raise ValueError("symbol must be a normalized literal security symbol")
        return value

    @model_validator(mode="after")
    def validate_filing(self) -> "OriginalFiling":
        if len(self.periods) < 2:
            raise ValueError("at least two original annual periods are required")
        for prior, later in zip(self.periods, self.periods[1:], strict=False):
            if later.fiscal_year != prior.fiscal_year + 1 or later.start - prior.end != timedelta(
                days=1
            ):
                raise ValueError("annual periods and fiscal labels must be consecutive")
        if self.filed_date < self.periods[-1].end or self.retrieved_at.date() < self.filed_date:
            raise ValueError("filing/report/observation chronology is contradictory")
        _roles(self.cover_ids, set(_COVER))
        return self


class VerifiedOriginalFiling(_Claim):
    """Retains original claims; consumers reverify .claim rather than trust this label."""

    claim: OriginalFiling
    history: FundamentalsHistory
    security_title: str
    exchange: str
    exact_values: tuple[tuple[int, tuple[tuple[str, str], ...]], ...]

    @property
    def filed_date(self) -> date:
        return self.claim.filed_date

    @property
    def symbol(self) -> str:
        return self.claim.symbol

    @property
    def cik(self) -> int:
        return self.claim.cik

    @property
    def source_sha256(self) -> str:
        return self.claim.sha256

    @property
    def audit_reference(self) -> str:
        return self.claim.audit_reference


def _tag(node: Any) -> tuple[str, str]:
    if not isinstance(node.tag, str):
        raise ValueError("source node is not an XML element")
    name = etree.QName(node)
    return str(name.namespace or ""), str(name.localname)


def _qname(node: Any, text: str) -> tuple[str, str]:
    parts = text.split(":")
    if len(parts) == 1:
        prefix, local = None, parts[0]
    elif len(parts) == 2:
        prefix, local = parts
    else:
        raise ValueError("invalid source QName")
    namespace = node.nsmap.get(prefix)
    if (
        not isinstance(namespace, str)
        or not local
        or re.fullmatch(r"[A-Za-z_][\w.\-]*", local) is None
    ):
        raise ValueError("unbound or invalid source QName")
    return namespace, local


def _one(node: Any, path: str) -> Any:
    values = node.findall(path)
    if len(values) != 1:
        raise ValueError("missing or ambiguous source structure")
    return values[0]


def _text(node: Any) -> str:
    if len(node) or node.get("continuedAt") is not None:
        raise ValueError("nested/continued source facts are outside the literal domain")
    if node.get(f"{{{_XSI}}}nil") not in (None, "false", "0"):
        raise ValueError("nil source fact")
    return str(node.text or "").strip()


def _date(text: str) -> date:
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) is None:
        raise ValueError("source period must be an ISO date-only literal")
    return date.fromisoformat(text)


def _context(
    ids: dict[str, Any], fact: Any, cik: int, *, dimensions: bool
) -> tuple[str, date | None, date]:
    key = fact.get("contextRef")
    if not isinstance(key, str) or key not in ids:
        raise ValueError("source fact lacks a retained context")
    context = ids[key]
    if _tag(context) != (_XBRLI, "context"):
        raise ValueError("contextRef is not an XBRL context")
    entity = _one(context, f"{{{_XBRLI}}}entity")
    identifier = _one(entity, f"{{{_XBRLI}}}identifier")
    value = _text(identifier)
    if (
        identifier.get("scheme") != _SEC_SCHEME
        or re.fullmatch(r"[0-9]+", value) is None
        or int(value) != cik
    ):
        raise ValueError("context issuer/scheme does not match original claim")
    if not dimensions and (
        len(entity) != 1
        or len(context) != 2
        or any(_tag(child)[1] in {"segment", "scenario"} for child in context.iter())
    ):
        raise ValueError("financial contexts must be dimensionless")
    period = _one(context, f"{{{_XBRLI}}}period")
    instants = period.findall(f"{{{_XBRLI}}}instant")
    if instants:
        if len(period) != 1 or len(instants) != 1:
            raise ValueError("ambiguous instant period")
        return key, None, _date(_text(instants[0]))
    if len(period) != 2:
        raise ValueError("unsupported annual period")
    start = _date(_text(_one(period, f"{{{_XBRLI}}}startDate")))
    end = _date(_text(_one(period, f"{{{_XBRLI}}}endDate")))
    if start >= end:
        raise ValueError("source duration start must precede end")
    return key, start, end


def _concept(node: Any, *, numeric: bool) -> tuple[str, str]:
    namespace, name = _tag(node)
    if namespace in _IX:
        if name != ("nonFraction" if numeric else "nonNumeric"):
            raise ValueError("unsupported inline fact kind")
        value = node.get("name")
        if not isinstance(value, str):
            raise ValueError("inline source fact lacks name")
        return _qname(node, value)
    return namespace, name


def _taxonomy(namespace: str, taxonomy: str) -> bool:
    prefix = "http://fasb.org/us-gaap/" if taxonomy == "us-gaap" else "http://xbrl.sec.gov/dei/"
    if not namespace.startswith(prefix):
        return False
    try:
        _date(namespace[len(prefix) :])
    except ValueError:
        return False
    return True


def _measure(node: Any) -> tuple[str, str]:
    if len(node) != 1:
        raise ValueError("unit requires exactly one measure")
    return _qname(_one(node, f"{{{_XBRLI}}}measure"), _text(node[0]))


def _unit(ids: dict[str, Any], node: Any, expected: str) -> None:
    reference = node.get("unitRef")
    if not isinstance(reference, str) or reference not in ids:
        raise ValueError("source numeric fact lacks unit")
    unit = ids[reference]
    if _tag(unit) != (_XBRLI, "unit"):
        raise ValueError("unitRef is not an XBRL unit")
    if expected != "USD/shares":
        actual = _measure(unit)
        want = (_ISO, "USD") if expected == "USD" else (_XBRLI, "shares")
        if actual != want:
            raise ValueError("source fact unit does not match its financial role")
        return
    if len(unit) != 1:
        raise ValueError("per-share unit requires one divide")
    divide = _one(unit, f"{{{_XBRLI}}}divide")
    if len(divide) != 2:
        raise ValueError("per-share unit requires numerator and denominator")
    numerator = _one(divide, f"{{{_XBRLI}}}unitNumerator")
    denominator = _one(divide, f"{{{_XBRLI}}}unitDenominator")
    if _measure(numerator) != (_ISO, "USD") or _measure(denominator) != (_XBRLI, "shares"):
        raise ValueError("EPS unit must be USD divided by shares")


def _number(node: Any) -> Decimal:
    text = _text(node)
    namespace, _ = _tag(node)
    is_inline = namespace in _IX
    format_name = node.get("format")
    if format_name is not None:
        if not is_inline or _qname(node, str(format_name)) not in _GROUP_FORMATS:
            raise ValueError("unsupported numeric transform")
        pattern = r"[+\-]?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?"
    else:
        pattern = r"[+\-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)"
    if re.fullmatch(pattern, text) is None:
        raise ValueError("source number is not a supported finite decimal literal")
    if not is_inline and any(node.get(key) is not None for key in ("scale", "sign")):
        raise ValueError("scale/sign require an inline numeric fact")
    scale = node.get("scale", "0")
    if not isinstance(scale, str) or re.fullmatch(r"[+\-]?[0-9]+", scale) is None:
        raise ValueError("inline scale must be an integral literal")
    sign = node.get("sign")
    if sign not in (None, "-"):
        raise ValueError("unsupported inline sign")
    try:
        value = Decimal(text.replace(",", ""))
        parts = value.as_tuple()
        assert isinstance(parts.exponent, int)
        # Tuple construction changes the exponent exactly, independent of ambient Decimal precision.
        value = Decimal((parts.sign, parts.digits, parts.exponent + int(scale)))
    except (InvalidOperation, ValueError, OverflowError) as exc:
        raise ValueError("unrepresentable original decimal") from exc
    if sign == "-":
        value = value.copy_negate()
    if not value.is_finite():
        raise ValueError("original numeric fact is not finite")
    return value


def _projection(value: Decimal | Fraction, field: str) -> float:
    try:
        result = float(value)
    except (OverflowError, ValueError) as exc:
        raise ValueError(f"{field} cannot be projected to a model float") from exc
    if not math.isfinite(result) or (result == 0 and value != 0):
        raise ValueError(f"{field} is not representable as a model float")
    return result


def _read_document(claim: OriginalFiling) -> dict[str, Any]:
    if hashlib.sha256(claim.document).hexdigest() != claim.sha256:
        raise ValueError("original document SHA256 mismatch")
    try:
        claim.document.decode("utf-8")
        if re.search(rb"<!\s*(?:DOCTYPE|ENTITY)\b", claim.document, re.I):
            raise ValueError("DTD/entities are unsupported")
        root = etree.fromstring(
            claim.document,
            etree.XMLParser(
                resolve_entities=False,
                load_dtd=False,
                no_network=True,
                recover=False,
                huge_tree=False,
                collect_ids=False,
            ),
        )
        if root.getroottree().docinfo.encoding.replace("-", "").casefold() != "utf8":
            raise ValueError("original document must declare UTF-8")
    except (UnicodeError, etree.XMLSyntaxError) as exc:
        raise ValueError("original document must be well-formed UTF-8 XML/XHTML") from exc
    ids: dict[str, Any] = {}
    for node in root.iter():
        if not isinstance(node.tag, str):
            continue
        keys = [node.get(name) for name in ("id", "{http://www.w3.org/XML/1998/namespace}id")]
        present = [key for key in keys if key is not None]
        if len(present) > 1:
            raise ValueError("ambiguous original node ID")
        if present:
            key = present[0]
            if not isinstance(key, str) or not key or key in ids:
                raise ValueError("duplicate or empty original node ID")
            ids[key] = node
    return ids


def _source_node(ids: dict[str, Any], key: str) -> Any:
    if key not in ids:
        raise ValueError("claimed original node is absent")
    return ids[key]


def _cover(claim: OriginalFiling, ids: dict[str, Any]) -> tuple[str, str]:
    values: dict[str, str] = {}
    contexts: dict[str, str] = {}
    latest = claim.periods[-1]
    for role, key in claim.cover_ids:
        node = _source_node(ids, key)
        namespace, concept = _concept(node, numeric=False)
        if not _taxonomy(namespace, "dei") or concept != role or node.get("format") is not None:
            raise ValueError("cover node does not match its literal DEI role")
        context_id, start, end = _context(ids, node, claim.cik, dimensions=True)
        if end != latest.end or start not in (None, latest.start):
            raise ValueError("cover context does not match latest annual identity")
        values[role] = " ".join(_text(node).split())
        contexts[role] = context_id
    expected = {
        "DocumentType": "10-K",
        "DocumentFiscalPeriodFocus": "FY",
        "DocumentFiscalYearFocus": str(latest.fiscal_year),
        "DocumentPeriodEndDate": latest.end.isoformat(),
        "TradingSymbol": claim.symbol,
    }
    if any(values[role] != value for role, value in expected.items()):
        raise ValueError("DEI/cover facts contradict original filing claims")
    cik = values["EntityCentralIndexKey"]
    if re.fullmatch(r"[0-9]+", cik) is None or int(cik) != claim.cik:
        raise ValueError("DEI issuer does not match original filing claim")
    if values["DocumentAnnualReport"] not in {"true", "1"} or values[
        "DocumentTransitionReport"
    ] not in {"false", "0"}:
        raise ValueError("original filing must explicitly be annual and nontransition")
    securities = ("TradingSymbol", "Security12bTitle", "SecurityExchangeName")
    if len({contexts[role] for role in securities}) != 1:
        raise ValueError("security cover nodes must share one class context")
    title = values["Security12bTitle"]
    exchange = values["SecurityExchangeName"].casefold()
    if title not in _TITLE or exchange not in _EXCHANGES:
        raise ValueError("unsupported common-equity title or US exchange")
    return title, _EXCHANGES[exchange]


def verify_original_filing(claim: OriginalFiling) -> VerifiedOriginalFiling:
    """Revalidate a complete original claim and derive all annual model operands.

    Notes:
        Explicit source-node selection and external audit references are retained.
        No network, source fallback, inferred availability or source authentication occurs.
    """
    claim = OriginalFiling.model_validate(claim)
    ids = _read_document(claim)
    title, exchange = _cover(claim, ids)
    years = []
    exact_values = []
    for period in claim.periods:
        exact: dict[str, Decimal] = {}
        for field, key in period.fact_ids:
            node = _source_node(ids, key)
            names, unit, instant = _FIELDS[field]
            namespace, concept = _concept(node, numeric=True)
            if not _taxonomy(namespace, "us-gaap") or concept not in names:
                raise ValueError("original numeric concept does not match financial role")
            _, start, end = _context(ids, node, claim.cik, dimensions=False)
            if end != period.end or start != (None if instant else period.start):
                raise ValueError("original financial context does not match exact period")
            _unit(ids, node, unit)
            exact[field] = _number(node)
        values = {field: _projection(value, field) for field, value in exact.items()}
        del values["capex"]
        # Derive before float projection, without ambient Decimal precision rounding.
        fcf = Fraction(exact["operating_cash_flow"]) - Fraction(exact["capex"])
        years.append(
            AnnualFundamentals.model_validate(
                {
                    "fiscal_year": period.fiscal_year,
                    "period_end": period.end,
                    **values,
                    "free_cash_flow": _projection(fcf, "free_cash_flow"),
                }
            )
        )
        exact_values.append(
            (period.fiscal_year, tuple((field, str(exact[field])) for field in _FIELDS))
        )
    history = FundamentalsHistory(
        symbol=claim.symbol,
        cik=claim.cik,
        entity_name=claim.entity_name,
        form="10-K",
        accession_number=claim.accession,
        source_url=claim.source_url,
        source="audited-original-node-bundle-v1",
        years=tuple(years),
    )
    return VerifiedOriginalFiling(
        claim=claim,
        history=history,
        security_title=title,
        exchange=exchange,
        exact_values=tuple(exact_values),
    )
