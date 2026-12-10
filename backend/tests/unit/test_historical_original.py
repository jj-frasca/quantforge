"""ADR452 original-source binder: constructed documents only, no HTTP or real issuers."""

import hashlib
import importlib
import re
from datetime import UTC, date, datetime
from fractions import Fraction
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from lxml import etree
from tests.unit.test_original_filing_bundle import COVERS, FACTS, _document


def api() -> Any:
    return importlib.import_module("app.data.historical_original")


def constructed_document(
    *,
    symbol: str = "QFSYN",
    cik: int = 1,
    latest: int = 2020,
    values: dict[str, str] | None = None,
    gross_derived: bool = False,
) -> bytes:
    raw = _document().decode()
    raw = raw.replace("2019", "OLDYEAR").replace("2020", "NEWYEAR")
    # Taxonomy namespaces use a fixed audited namespace year, not fiscal labels.
    raw = raw.replace("/NEWYEAR-01-31", "/2020-01-31")
    raw = raw.replace("OLDYEAR", str(latest - 1)).replace("NEWYEAR", str(latest))
    raw = raw.replace("QFSYN", symbol).replace(
        ">0000000001</xbrli:identifier>", f">{cik:010d}</xbrli:identifier>"
    )
    raw = raw.replace(">1</dei:EntityCentralIndexKey>", f">{cik}</dei:EntityCentralIndexKey>")
    raw = raw.replace(
        ">Common Stock</dei:Security12bTitle>",
        ">Common Stock, $0.01 par value</dei:Security12bTitle>",
    )
    for role, value in (values or {}).items():
        raw = re.sub(rf'(<g:[^>]+id="{role}_{latest}"[^>]*>)[^<]+', rf"\g<1>{value}", raw)
    if gross_derived:
        raw = re.sub(
            r'(<g:)GrossProfit( id="gross_profit_[^"]+"[^>]*>)40</g:GrossProfit>',
            r"\g<1>CostOfRevenue\g<2>60</g:CostOfRevenue>",
            raw,
        )
    # No fact/cover IDs: the only IDs remaining are ORIGINAL context/unit IDs.
    raw = re.sub(r' id="(?:' + "|".join(role for role, *_ in FACTS) + r')_[0-9]+"', "", raw)
    raw = re.sub(r' id="(?:' + "|".join(name for name, _ in COVERS) + r')"', "", raw)
    return raw.encode() + b"\n"


def constructed_submission(
    *,
    symbol: str = "QFSYN",
    cik: int = 1,
    latest: int = 2020,
    values: dict[str, str] | None = None,
    gross_derived: bool = False,
) -> tuple[bytes, Any, bytes]:
    module = api()
    filed = date(latest + 1, 3, 2)
    accession = f"0000999999-{(latest + 1) % 100:02d}-000001"
    identity = module.IndexIdentity(
        cik=cik,
        form="10-K",
        filed_date=filed,
        accession=accession,
        archive_path=f"edgar/data/{cik}/{accession}.txt",
    )
    primary = constructed_document(
        symbol=symbol, cik=cik, latest=latest, values=values, gross_derived=gross_derived
    )
    header = (
        f"<SEC-DOCUMENT>{accession}.txt\n<SEC-HEADER>\nACCESSION NUMBER: {accession}\n"
        f"CONFORMED SUBMISSION TYPE: 10-K\nFILED AS OF DATE: {filed:%Y%m%d}\n"
        f"FILER:\n COMPANY DATA:\n  COMPANY CONFORMED NAME: CONSTRUCTED {symbol}\n"
        f"  CENTRAL INDEX KEY: {cik:010d}\n  STANDARD INDUSTRIAL CLASSIFICATION: TEST [3571]\n</SEC-HEADER>\n"
    ).encode()
    complete = (
        header
        + b"<DOCUMENT>\n<TYPE>10-K\n<SEQUENCE>1\n<FILENAME>original.htm\n<TEXT>\n"
        + primary
        + b"</TEXT>\n</DOCUMENT>\n<DOCUMENT>\n<TYPE>EX-99\n<SEQUENCE>2\n<FILENAME>other.txt\n<TEXT>\nCONSTRUCTED EXHIBIT\n</TEXT>\n</DOCUMENT>\n</SEC-DOCUMENT>\n"
    )
    return complete, identity, primary


def _ref(module: Any, root: Any, node: Any) -> Any:
    path = []
    current = node
    while current is not root:
        parent = current.getparent()
        path.append(parent.index(current))
        current = parent
    return module.NodeRef(
        path=tuple(reversed(path)),
        qname=str(node.tag),
        context_ref=node.get("contextRef"),
        unit_ref=node.get("unitRef"),
        source_line=node.sourceline,
        subtree_sha256=hashlib.sha256(etree.tostring(node, with_tail=False)).hexdigest(),
    )


def _local(node: Any) -> str:
    name = node.get("name")
    return name.split(":")[-1] if name else etree.QName(node).localname


def constructed_claim(
    primary: bytes, identity: Any, *, symbol: str = "QFSYN", gross_derived: bool = False
) -> Any:
    module = api()
    root = etree.fromstring(primary)
    latest = int(next(n.text for n in root.iter() if _local(n) == "DocumentFiscalYearFocus"))
    periods = []
    for year in (latest - 1, latest):
        facts = []
        cogs = None
        for role, tag, *_ in FACTS:
            name = "CostOfRevenue" if gross_derived and role == "gross_profit" else tag
            node = next(
                n
                for n in root.iter()
                if _local(n) == name and n.get("contextRef", "").endswith(str(year))
            )
            if gross_derived and role == "gross_profit":
                cogs = _ref(module, root, node)
            else:
                facts.append((role, _ref(module, root, node)))
        periods.append(
            module.AnnualClaim(
                fiscal_year=year,
                start=date(year, 1, 1),
                end=date(year, 12, 31),
                fact_nodes=tuple(facts),
                gross_profit_cogs=cogs,
            )
        )
    covers = tuple(
        (name, _ref(module, root, next(n for n in root.iter() if _local(n) == name)))
        for name, _ in COVERS
    )
    return module.OriginalClaim(
        primary_sha256=hashlib.sha256(primary).hexdigest(),
        symbol=symbol,
        entity_name=f"CONSTRUCTED {symbol}",
        filed_date=identity.filed_date,
        retrieved_at=datetime(2026, 12, 8, tzinfo=UTC),
        source_url="https://www.sec.gov/Archives/" + identity.archive_path,
        source_reference="CONSTRUCTED HTTP observation manifest",
        periods=tuple(periods),
        cover_nodes=covers,
        raw_title="Common Stock, $0.01 par value",
        common_class_kind="ordinary_common",
        class_identity=f"{identity.cik}:ordinary-primary",
        exchange="NYSE",
        audit_reference="CONSTRUCTED dual blind source review",
    )


def test_complete_sgml_cover_packet_has_no_financial_amounts() -> None:
    raw, identity, primary = constructed_submission()
    packet = api().cover_admission_packet(raw, identity)
    assert packet.cik == 1 and packet.sic == "3571"
    assert packet.primary_sha256 == hashlib.sha256(primary).hexdigest()
    assert all(f.concept not in {tag for _, tag, *_ in FACTS} for f in packet.facts)
    assert not hasattr(packet, "history") and not hasattr(packet, "primary")


def _verify(primary: bytes, identity: Any, **kwargs: Any) -> Any:
    claim = constructed_claim(primary, identity, **kwargs)
    return api().verify_original_claim(primary, identity, claim)


def test_complete_original_dom_history_keeps_raw_common_class_and_provenance() -> None:
    raw, identity, primary = constructed_submission()
    bound = api().extract_primary(raw, identity)
    verified = _verify(primary, identity)
    assert raw[bound.primary_start : bound.primary_end] == primary == bound.primary
    assert len(bound.segments) == 2 and bound.segments[0].sequence == 1
    assert identity.accession.startswith("0000999999") and verified.cik == 1
    assert verified.raw_title == "Common Stock, $0.01 par value"
    assert (
        verified.common_class_kind == "ordinary_common"
        and verified.class_identity == "1:ordinary-primary"
    )
    assert verified.exchange == "NYSE" and verified.source_sha256 == bound.primary_sha256
    latest = verified.history.years[-1]
    assert latest.revenue == 100 and latest.net_income == 10 and latest.eps == 2
    assert latest.shares_diluted == 5 and latest.gross_profit == 40 and latest.free_cash_flow == 10
    assert latest.price is None and latest.flow_facts is None and latest.shares_scale_repair is None
    assert all(ref.path for _, ref in verified.claim.periods[-1].fact_nodes)
    assert b'id="revenue_' not in primary


def test_derived_gp_and_fcf_use_exact_original_operands() -> None:
    _, identity, primary = constructed_submission(gross_derived=True)
    verified = _verify(primary, identity, gross_derived=True)
    assert [year.gross_profit for year in verified.history.years] == [40, 40]
    assert len(verified.derivations) == 4
    assert dict(dict(verified.exact_values)[2020])["gross_profit"] == "40"


@pytest.mark.parametrize("kind", ["noninline", "wrong-registry"])
def test_cover_transform_requires_exact_inline_registry_binding(kind: str) -> None:
    _, identity, primary = constructed_submission()
    if kind == "noninline":
        primary = primary.replace(
            b"<dei:DocumentAnnualReport contextRef=",
            b'<dei:DocumentAnnualReport format="ixt:fixed-true" contextRef=',
        )
    else:
        primary = primary.replace(
            b'<dei:DocumentAnnualReport contextRef="d2020">true</dei:DocumentAnnualReport>',
            b'<ix:nonNumeric name="dei:DocumentAnnualReport" contextRef="d2020" format="ixt:fixed-true">checked</ix:nonNumeric>',
        )
        primary = primary.replace(b"transformation/2020-02-12", b"transformation/2015-02-26")
    with pytest.raises(ValueError, match=r"transform|inline|registry"):
        _verify(primary, identity)


def test_inert_external_doctype_is_allowed_without_resolution() -> None:
    _, identity, primary = constructed_submission()
    primary = b'<!DOCTYPE xbrli:xbrl SYSTEM "https://example.invalid/not-fetched.dtd">\n' + primary
    verified = _verify(primary, identity)
    assert verified.history.years[-1].revenue == 100


@pytest.mark.parametrize(
    "prefix",
    [
        b'<!DOCTYPE xbrli:xbrl [<!ENTITY x "999">]>\n',
        b'<!ENTITY external SYSTEM "https://example.invalid/not-fetched">\n',
    ],
)
def test_internal_subset_or_entity_refuses_before_dom_binding(prefix: bytes) -> None:
    _, identity, primary = constructed_submission()
    claim = constructed_claim(primary, identity)
    changed = prefix + primary
    claim = claim.model_copy(update={"primary_sha256": hashlib.sha256(changed).hexdigest()})
    with pytest.raises(ValueError, match=r"DTD|entities"):
        api().verify_original_claim(changed, identity, claim)


@pytest.mark.parametrize(
    "change", ["hash", "path", "subtree", "filed", "citation", "missing-role", "gap"]
)
def test_forged_incomplete_or_unbound_original_claim_refuses(change: str) -> None:
    _, identity, primary = constructed_submission()
    claim = constructed_claim(primary, identity)
    if change == "hash":
        claim = claim.model_copy(update={"primary_sha256": "0" * 64})
    elif change == "filed":
        claim = claim.model_copy(update={"filed_date": date(2021, 3, 3)})
    elif change == "citation":
        claim = claim.model_copy(update={"source_url": "https://example.invalid/other"})
    else:
        period = claim.periods[0]
        if change == "missing-role":
            period = period.model_copy(update={"fact_nodes": period.fact_nodes[:-1]})
        elif change == "gap":
            period = period.model_copy(update={"end": date(2019, 12, 30)})
        else:
            name, ref = period.fact_nodes[0]
            ref = ref.model_copy(
                update={"path": (99999,)} if change == "path" else {"subtree_sha256": "0" * 64}
            )
            period = period.model_copy(update={"fact_nodes": ((name, ref), *period.fact_nodes[1:])})
        claim = claim.model_copy(update={"periods": (period, claim.periods[1])})
    with pytest.raises(ValueError):
        api().verify_original_claim(primary, identity, claim)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        (b"FILED AS OF DATE: 20210302", b"FILED AS OF DATE: 20210303"),
        (b"CONFORMED SUBMISSION TYPE: 10-K", b"CONFORMED SUBMISSION TYPE: 10-K/A"),
        (b"CENTRAL INDEX KEY: 0000000001", b"CENTRAL INDEX KEY: 0000000002"),
        (b"<TYPE>10-K", b"<TYPE>10-Q"),
        (b"<SEQUENCE>1", b"<SEQUENCE>2"),
        (b"</SEC-DOCUMENT>", b""),
    ],
)
def test_original_submission_identity_and_completeness_refuse(old: bytes, new: bytes) -> None:
    raw, identity, _ = constructed_submission()
    assert old in raw
    with pytest.raises(ValueError):
        api().extract_primary(raw.replace(old, new, 1), identity)


def test_direct_gp_must_precede_revenue_minus_cogs() -> None:
    _, identity, primary = constructed_submission()
    additional = b"".join(
        f'<g:CostOfRevenue contextRef="d{year}" unitRef="usd">60</g:CostOfRevenue>'.encode()
        for year in (2019, 2020)
    )
    primary = primary.replace(b"</xbrli:xbrl>", additional + b"</xbrli:xbrl>")
    with pytest.raises(ValueError, match="GrossProfit precedes"):
        _verify(primary, identity, gross_derived=True)


def test_conflicting_same_period_fact_duplicates_refuse() -> None:
    _, identity, primary = constructed_submission()
    primary = primary.replace(
        b"</xbrli:xbrl>",
        b'<g:Revenues contextRef="d2020" unitRef="usd">101</g:Revenues></xbrli:xbrl>',
    )
    with pytest.raises(ValueError, match="ambiguous conflicting"):
        _verify(primary, identity)


def test_higher_priority_revenue_concept_cannot_be_bypassed() -> None:
    _, identity, primary = constructed_submission()
    primary = primary.replace(
        b"</xbrli:xbrl>",
        b'<g:RevenueFromContractWithCustomerExcludingAssessedTax contextRef="d2020" unitRef="usd">100</g:RevenueFromContractWithCustomerExcludingAssessedTax></xbrli:xbrl>',
    )
    with pytest.raises(ValueError, match="precedence"):
        _verify(primary, identity)


@given(ocf=st.integers(-1000, 1000), capex=st.integers(-1000, 1000))
@settings(max_examples=12, deadline=None)
def test_original_cash_flow_fraction_derivation_property(ocf: int, capex: int) -> None:
    _, identity, primary = constructed_submission(
        values={"operating_cash_flow": str(ocf), "capex": str(capex)}, gross_derived=True
    )
    verified = _verify(primary, identity, gross_derived=True)
    assert verified.history.years[-1].free_cash_flow == float(Fraction(ocf) - Fraction(capex))


def test_cover_packet_refuses_nested_financial_facts_in_cover_text() -> None:
    raw, identity, primary = constructed_submission()
    changed = primary.replace(
        b"Common Stock, $0.01 par value</dei:Security12bTitle>",
        b'Common Stock<ix:nonFraction name="g:Revenues" contextRef="d2020" unitRef="usd">100</ix:nonFraction></dei:Security12bTitle>',
    )
    with pytest.raises(ValueError, match=r"nested|cover"):
        api().cover_admission_packet(raw.replace(primary, changed, 1), identity)


@pytest.mark.parametrize("kind", ["date-modern", "date-2015", "bool-2015", "checkbox-sec"])
def test_supported_exact_cover_transform_registries(kind: str) -> None:
    _, identity, primary = constructed_submission()
    if kind.startswith("date-"):
        name = "date-monthname-day-year-en" if kind == "date-modern" else "datemonthdayyearen"
        primary = primary.replace(
            b'<dei:DocumentPeriodEndDate contextRef="d2020">2020-12-31</dei:DocumentPeriodEndDate>',
            f'<ix:nonNumeric name="dei:DocumentPeriodEndDate" contextRef="d2020" format="ixt:{name}">December 31, 2020</ix:nonNumeric>'.encode(),
        )
    elif kind == "bool-2015":
        primary = primary.replace(
            b'<dei:DocumentAnnualReport contextRef="d2020">true</dei:DocumentAnnualReport>',
            b'<ix:nonNumeric name="dei:DocumentAnnualReport" contextRef="d2020" format="ixt:booleantrue">checked</ix:nonNumeric>',
        )
    else:
        primary = primary.replace(
            b"xmlns:ix=",
            b'xmlns:ixtsec="http://www.sec.gov/inlineXBRL/transformation/2015-08-31" xmlns:ix=',
        )
        primary = primary.replace(
            b'<dei:DocumentTransitionReport contextRef="d2020">false</dei:DocumentTransitionReport>',
            '<ix:nonNumeric name="dei:DocumentTransitionReport" contextRef="d2020" format="ixtsec:boolballotbox">☐</ix:nonNumeric>'.encode(),
        )
    if kind in {"date-2015", "bool-2015"}:
        primary = primary.replace(b"transformation/2020-02-12", b"transformation/2015-02-26")
    verified = _verify(primary, identity)
    assert verified.history.years[-1].period_end == date(2020, 12, 31)


@pytest.mark.parametrize("days", [89, 729])
def test_first_annual_duration_refuses_nonannual_source(days):
    from datetime import timedelta

    mod = api()
    _, identity, raw = constructed_submission()
    claim = constructed_claim(raw, identity)
    period = claim.periods[0].model_dump()
    period["start"] = period["end"] - timedelta(days=days - 1)
    with pytest.raises(ValueError, match="annual duration"):
        mod.AnnualClaim.model_validate(period)
