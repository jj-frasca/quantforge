"""ADR452 original-byte/DOM binding, not source authenticity or semantic class proof.

No acquisition/storage occurs. Context/unit/number checks reuse unchanged ADR431
primitives against ACTUAL original elements; no fact IDs are invented. The fixed
concept/transform/GP precedence below is part of the pre-target supported domain.
"""

import hashlib
import re
from dataclasses import dataclass
from datetime import UTC, date, timedelta
from decimal import Decimal
from fractions import Fraction
from typing import Any, Literal

from lxml import etree  # type: ignore[import-untyped]
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from app.data import original_filing_bundle as original
from app.data.fundamentals import AnnualFundamentals, FundamentalsHistory

# Ordered concepts: first present admissible concept wins; conflicting same-period
# duplicates refuse. Direct GrossProfit ALWAYS precedes revenue-minus-COGS.
FIELD_POLICY = dict(original._FIELDS)
FIELD_POLICY["revenue"] = (
    (*FIELD_POLICY["revenue"][0], "RevenueFromContractWithCustomerIncludingAssessedTax"),
    "USD",
    False,
)
COGS_CONCEPTS = ("CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsSold")
COVER_ROLES = frozenset(original._COVER)
TRANSFORM_REFERENCES = (
    "https://www.xbrl.org/Specification/inlineXBRL-transformationRegistry/REC-2015-02-26/inlineXBRL-transformationRegistry-REC-2015-02-26.html",
    "https://www.xbrl.org/Specification/inlineXBRL-transformationRegistry/REC-2020-02-12/inlineXBRL-transformationRegistry-REC-2020-02-12.html",
    "https://www.sec.gov/files/edgar/filermanual/archive/efmvol2-v53.pdf",
)
_OLD_REGISTRY = "http://www.xbrl.org/inlineXBRL/transformation/2015-02-26"
_NEW_REGISTRIES = {
    f"http://www.xbrl.org/inlineXBRL/transformation/{v}" for v in ("2020-02-12", "2022-02-16")
}
_DATE_FORMATS = {
    "datemonthdayyearen": "mdy-en",
    "datedaymonthyearen": "dmy-en",
    "datemonthdayyear": "mdy",
    "datedaymonthyear": "dmy",
    "date-monthname-day-year-en": "mdy-en",
    "date-day-monthname-year-en": "dmy-en",
    "date-month-day-year": "mdy",
    "date-day-month-year": "dmy",
    "date-year-month-day": "ymd",
}
_DATE_TRANSFORMS = {
    (namespace, name): kind
    for name, kind in _DATE_FORMATS.items()
    for namespace in ({_OLD_REGISTRY} if not name.startswith("date-") else _NEW_REGISTRIES)
}
_BOOLEAN_TRANSFORMS = {
    (_OLD_REGISTRY, "booleantrue"): "true",
    (_OLD_REGISTRY, "booleanfalse"): "false",
    **{(namespace, "fixed-true"): "true" for namespace in _NEW_REGISTRIES},
    **{(namespace, "fixed-false"): "false" for namespace in _NEW_REGISTRIES},
}
_MONTHS = {
    name.lower(): i
    for i, name in enumerate(
        (
            "January",
            "February",
            "March",
            "April",
            "May",
            "June",
            "July",
            "August",
            "September",
            "October",
            "November",
            "December",
        ),
        1,
    )
}
_MONTHS.update({name[:3]: value for name, value in tuple(_MONTHS.items())})


class _Bound(BaseModel):
    model_config = ConfigDict(
        frozen=True, extra="forbid", strict=True, revalidate_instances="always"
    )


class IndexIdentity(_Bound):
    cik: int = Field(gt=0)
    form: Literal["10-K"]
    filed_date: date
    accession: str = Field(pattern=r"^\d{10}-\d{2}-\d{6}$")
    archive_path: str

    @model_validator(mode="after")
    def bind_path(self) -> "IndexIdentity":
        match = re.fullmatch(
            r"edgar/data/([0-9]+)/([0-9]{10}-[0-9]{2}-[0-9]{6})\.txt", self.archive_path
        )
        if match is None or int(match[1]) != self.cik or match[2] != self.accession:
            raise ValueError("index CIK/accession/archive path disagree")
        return self


class NodeRef(_Bound):
    path: tuple[int, ...]
    qname: str
    context_ref: str | None = None
    unit_ref: str | None = None
    subtree_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    source_line: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def path_domain(self) -> "NodeRef":
        if any(i < 0 for i in self.path):
            raise ValueError("original DOM paths require nonnegative child indices")
        return self


class AnnualClaim(_Bound):
    fiscal_year: int = Field(gt=0)
    start: date
    end: date
    fact_nodes: tuple[tuple[str, NodeRef], ...]
    gross_profit_cogs: NodeRef | None = None

    @model_validator(mode="after")
    def complete_roles(self) -> "AnnualClaim":
        if not 350 <= (self.end - self.start).days + 1 <= 380:
            raise ValueError("unsupported original annual duration")
        roles = [name for name, _ in self.fact_nodes]
        expected = set(FIELD_POLICY)
        if self.gross_profit_cogs is not None:
            expected.remove("gross_profit")
        if self.start >= self.end or len(set(roles)) != len(roles) or set(roles) != expected:
            raise ValueError("complete exact annual role/context claim required")
        return self


class OriginalClaim(_Bound):
    primary_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    symbol: str = Field(pattern=r"^[A-Z0-9]+(?:[.\-][A-Z0-9]+)*$")
    entity_name: str = Field(min_length=1)
    filed_date: date
    retrieved_at: AwareDatetime
    source_url: str
    source_reference: str = Field(min_length=1)
    periods: tuple[AnnualClaim, ...]
    cover_nodes: tuple[tuple[str, NodeRef], ...]
    raw_title: str = Field(min_length=1)
    common_class_kind: Literal["ordinary_common"]
    class_identity: str = Field(min_length=1)
    exchange: str
    audit_reference: str = Field(min_length=1)

    @model_validator(mode="after")
    def annual_and_cover(self) -> "OriginalClaim":
        if len(self.periods) != 2:
            raise ValueError("exactly two original annual periods required")
        first, last = self.periods
        if last.fiscal_year != first.fiscal_year + 1 or last.start - first.end != timedelta(days=1):
            raise ValueError("physically consecutive annual intervals and fiscal labels required")
        names = [name for name, _ in self.cover_nodes]
        if len(names) != len(set(names)) or set(names) != COVER_ROLES:
            raise ValueError("complete unique cover roles required")
        if self.filed_date < last.end or self.retrieved_at.astimezone(UTC).date() < self.filed_date:
            raise ValueError("original filed/report/retrieval chronology contradicts")
        if any(
            not s.strip()
            for s in (
                self.entity_name,
                self.source_reference,
                self.raw_title,
                self.class_identity,
                self.audit_reference,
            )
        ):
            raise ValueError("source and semantic audit references must not be blank")
        return self


@dataclass(frozen=True)
class DocumentSegment:
    document_type: str
    sequence: int
    filename: str
    start: int
    end: int
    text_start: int
    text_end: int
    sha256: str


@dataclass(frozen=True)
class PrimaryDocument:
    identity: IndexIdentity
    primary: bytes
    primary_sha256: str
    submission_sha256: str
    primary_start: int
    primary_end: int
    segments: tuple[DocumentSegment, ...]
    entity_name: str
    sic: str | None


@dataclass(frozen=True)
class CoverFact:
    concept: str
    raw_text: str
    value: str
    reference: NodeRef
    context_start: date | None
    context_end: date


@dataclass(frozen=True)
class CoverAdmissionPacket:
    cik: int
    form: str
    filed_date: date
    accession: str
    archive_path: str
    entity_name: str
    sic: str | None
    submission_sha256: str
    primary_sha256: str
    primary_start: int
    primary_end: int
    facts: tuple[CoverFact, ...]


@dataclass(frozen=True)
class VerifiedOriginal:
    history: FundamentalsHistory
    identity: IndexIdentity
    claim: OriginalClaim
    exact_values: tuple[tuple[int, tuple[tuple[str, str], ...]], ...]
    derivations: tuple[tuple[int, str, str], ...]

    @property
    def symbol(self) -> str:
        return self.claim.symbol

    @property
    def cik(self) -> int:
        return self.identity.cik

    @property
    def filed_date(self) -> date:
        return self.identity.filed_date

    @property
    def source_sha256(self) -> str:
        return self.claim.primary_sha256

    @property
    def audit_reference(self) -> str:
        return self.claim.audit_reference

    @property
    def raw_title(self) -> str:
        return self.claim.raw_title

    @property
    def common_class_kind(self) -> str:
        return self.claim.common_class_kind

    @property
    def class_identity(self) -> str:
        return self.claim.class_identity

    @property
    def exchange(self) -> str:
        return self.claim.exchange


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _field(raw: bytes, name: str, *, optional: bool = False) -> str | None:
    matches = list(
        re.finditer(rb"(?im)^[ \t]*" + re.escape(name.encode()) + rb":[ \t]*([^\r\n]*)", raw)
    )
    if optional and not matches:
        return None
    if len(matches) != 1:
        raise ValueError(f"missing or ambiguous original header {name}")
    try:
        value = matches[0][1].decode("utf-8").strip()
    except UnicodeError as exc:
        raise ValueError("unsupported original header encoding") from exc
    if not value:
        raise ValueError(f"empty original header {name}")
    return value


def extract_primary(raw_complete: bytes, identity: IndexIdentity) -> PrimaryDocument:
    """Bind complete SGML/header/index metadata and retain exact original byte slices."""
    identity = IndexIdentity.model_validate(identity)
    if not raw_complete.lstrip().startswith(
        b"<SEC-DOCUMENT>"
    ) or not raw_complete.rstrip().endswith(b"</SEC-DOCUMENT>"):
        raise ValueError("complete original SEC-DOCUMENT envelope required")
    headers = list(re.finditer(rb"(?is)<SEC-HEADER>[^\n]*\n(.*?)</SEC-HEADER>", raw_complete))
    if len(headers) != 1:
        raise ValueError("one original SEC header required")
    header = headers[0][1]
    if (
        _field(header, "ACCESSION NUMBER") != identity.accession
        or _field(header, "CONFORMED SUBMISSION TYPE") != identity.form
        or _field(header, "FILED AS OF DATE") != identity.filed_date.strftime("%Y%m%d")
    ):
        raise ValueError("original header/index form/date/accession mismatch")
    cik = _field(header, "CENTRAL INDEX KEY")
    if cik is None or not cik.isascii() or not cik.isdigit() or int(cik) != identity.cik:
        raise ValueError("original header/index issuer mismatch")
    name = _field(header, "COMPANY CONFORMED NAME")
    assert name is not None
    sic_raw = _field(header, "STANDARD INDUSTRIAL CLASSIFICATION", optional=True)
    sic = None
    if sic_raw is not None:
        sic_match = re.fullmatch(r"(?:[^\r\n]*\[([0-9]{1,4})\]|([0-9]{1,4}))", sic_raw)
        if sic_match is None:
            raise ValueError("unsupported original SIC syntax")
        sic = (sic_match[1] or sic_match[2]).zfill(4)
    segments = []
    for match in re.finditer(
        rb"(?ims)^<DOCUMENT>[ \t]*\r?\n(.*?)^</DOCUMENT>[ \t]*(?:\r?\n|$)", raw_complete
    ):
        body: bytes = match[1]
        text_starts = list(re.finditer(rb"(?im)^<TEXT>[ \t]*(?:\r?\n)?", body))
        text_ends = list(re.finditer(rb"(?im)^</TEXT>[ \t]*(?:\r?\n|$)", body))
        if (
            len(text_starts) != 1
            or len(text_ends) != 1
            or text_starts[0].end() > text_ends[0].start()
        ):
            raise ValueError("one complete original TEXT segment required")
        metadata: bytes = body[: text_starts[0].start()]

        def tag(label: str, source_metadata: bytes = metadata) -> str:
            values: list[bytes] = re.findall(
                rb"(?im)^<" + label.encode() + rb">[ \t]*([^\r\n]+)", source_metadata
            )
            if len(values) != 1:
                raise ValueError("ambiguous SGML document metadata")
            try:
                return values[0].decode("utf-8").strip()
            except UnicodeError as exc:
                raise ValueError("unsupported SGML metadata encoding") from exc

        typ, seq, filename = tag("TYPE"), tag("SEQUENCE"), tag("FILENAME")
        if re.fullmatch(r"[0-9]+", seq) is None or not filename:
            raise ValueError("invalid document sequence/filename")
        start = match.start(1) + text_starts[0].end()
        end = match.start(1) + text_ends[0].start()
        segments.append(
            DocumentSegment(
                typ,
                int(seq),
                filename,
                match.start(),
                match.end(),
                start,
                end,
                _sha(raw_complete[start:end]),
            )
        )
    if not segments or len(re.findall(rb"(?im)^<DOCUMENT>[ \t]*\r?$", raw_complete)) != len(
        segments
    ):
        raise ValueError("incomplete original document inventory")
    count = _field(header, "PUBLIC DOCUMENT COUNT", optional=True)
    if count is not None and (not count.isdigit() or int(count) != len(segments)):
        raise ValueError("original document count mismatch")
    primary = [segment for segment in segments if segment.document_type == identity.form]
    if len(primary) != 1 or primary[0].sequence != 1:
        raise ValueError("one sequence1 primary original10-K required")
    selected = primary[0]
    return PrimaryDocument(
        identity,
        raw_complete[selected.text_start : selected.text_end],
        selected.sha256,
        _sha(raw_complete),
        selected.text_start,
        selected.text_end,
        tuple(segments),
        name,
        sic,
    )


def _tree(raw: bytes) -> tuple[Any, dict[str, Any]]:
    try:
        raw.decode("utf-8")
        if re.search(rb"<!\s*ENTITY\b", raw, re.I) or re.search(
            rb"<!\s*DOCTYPE\b[^>]*\[", raw, re.I | re.S
        ):
            raise ValueError("internal DTD subsets/entities are unsupported")
        root = etree.fromstring(
            raw,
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
            raise ValueError("UTF8 original document required")
    except (UnicodeError, etree.XMLSyntaxError) as exc:
        raise ValueError("well-formed original UTF8 XML/XHTML required") from exc
    ids = {}
    for node in root.iter():
        if isinstance(node, etree._Entity):
            raise ValueError("unresolved entity is unsupported")
        if not isinstance(node.tag, str):
            continue
        keys = [node.get("id"), node.get("{http://www.w3.org/XML/1998/namespace}id")]
        present = [key for key in keys if key is not None]
        if len(present) > 1:
            raise ValueError("ambiguous original ID")
        if present:
            key = present[0]
            if not key or key in ids:
                raise ValueError("duplicate or empty original ID")
            ids[key] = node
    return root, ids


def node_reference(raw_primary: bytes, path: tuple[int, ...]) -> NodeRef:
    """Describe an existing DOM node; this does not choose financial/class roles."""
    root, _ = _tree(raw_primary)
    node = root
    for index in path:
        if isinstance(index, bool) or not isinstance(index, int) or index < 0 or index >= len(node):
            raise ValueError("original DOM path absent")
        node = node[index]
    if not isinstance(node.tag, str):
        raise ValueError("DOM claim must select an element")
    return NodeRef(
        path=path,
        qname=str(node.tag),
        context_ref=node.get("contextRef"),
        unit_ref=node.get("unitRef"),
        source_line=node.sourceline,
        subtree_sha256=_sha(etree.tostring(node, with_tail=False)),
    )


def _resolve(root: Any, ref: NodeRef) -> Any:
    ref = NodeRef.model_validate(ref)
    node = root
    for index in ref.path:
        if index >= len(node):
            raise ValueError("original DOM path absent")
        node = node[index]
    if (
        not isinstance(node.tag, str)
        or str(node.tag) != ref.qname
        or node.get("contextRef") != ref.context_ref
        or node.get("unitRef") != ref.unit_ref
        or (ref.source_line is not None and node.sourceline != ref.source_line)
        or _sha(etree.tostring(node, with_tail=False)) != ref.subtree_sha256
    ):
        raise ValueError("original DOM path/QName/context/unit/subtree binding mismatch")
    return node


def _cover_text(node: Any) -> str:
    if node.get("continuedAt") is not None or node.get(
        "{http://www.w3.org/2001/XMLSchema-instance}nil"
    ) not in (None, "false", "0"):
        raise ValueError("continued/nil cover fact unsupported")
    for child in node.iterdescendants():
        if not isinstance(child.tag, str):
            continue
        namespace, name = original._tag(child)
        if namespace != "http://www.w3.org/1999/xhtml" or name not in {
            "span",
            "b",
            "i",
            "u",
            "strong",
            "em",
            "font",
            "sub",
            "sup",
            "br",
        }:
            raise ValueError("nested source facts or non-phrasing cover content unsupported")
    # Retain exact visible text, including par-value wording; never rewrite a
    # preferred title to a431 literal common-stock title.
    return "".join(node.itertext()).strip()


def _cover_value(node: Any, role: str) -> str:
    text = _cover_text(node)
    fmt = node.get("format")
    if fmt is None:
        return text
    if original._tag(node) not in {(namespace, "nonNumeric") for namespace in original._IX}:
        raise ValueError("cover transforms require an inline nonNumeric fact")
    namespace, name = original._qname(node, str(fmt))
    if role in {"DocumentAnnualReport", "DocumentTransitionReport"}:
        if (namespace, name) in _BOOLEAN_TRANSFORMS:
            return _BOOLEAN_TRANSFORMS[(namespace, name)]
        if (
            namespace == "http://www.sec.gov/inlineXBRL/transformation/2015-08-31"
            and name == "boolballotbox"
            and text in {"☐", "☒"}
        ):
            return "false" if text == "☐" else "true"
    if role == "DocumentPeriodEndDate" and (namespace, name) in _DATE_TRANSFORMS:
        kind = _DATE_TRANSFORMS[(namespace, name)]
        parts = re.split(r"[\s,./-]+", text)
        if len(parts) != 3:
            raise ValueError("unsupported original cover date literal")
        month: int | str
        if kind == "mdy-en":
            month, day, year = _MONTHS.get(parts[0].casefold(), 0), parts[1], parts[2]
        elif kind == "dmy-en":
            day, month, year = parts[0], _MONTHS.get(parts[1].casefold(), 0), parts[2]
        elif kind == "mdy":
            month, day, year = parts
        elif kind == "dmy":
            day, month, year = parts
        else:
            year, month, day = parts
        try:
            yr = int(year)
            return date(
                yr + 2000 if len(str(year)) <= 2 else yr,
                int(month),
                int(re.sub(r"(?:st|nd|rd|th)$", "", str(day), flags=re.I)),
            ).isoformat()
        except (ValueError, TypeError) as exc:
            raise ValueError("invalid original cover date") from exc
    raise ValueError("unsupported cover transform for its role")


def _cover_facts(root: Any, ids: dict[str, Any], cik: int) -> list[tuple[Any, str]]:
    facts = []
    for node in root.iter():
        if not isinstance(node.tag, str):
            continue
        namespace, local = original._tag(node)
        if namespace in original._IX and local != "nonNumeric":
            continue
        if namespace not in original._IX and not original._taxonomy(namespace, "dei"):
            continue
        namespace, name = original._concept(node, numeric=False)
        if original._taxonomy(namespace, "dei") and name in COVER_ROLES:
            original._context(ids, node, cik, dimensions=True)
            facts.append((node, name))
    return facts


def cover_admission_packet(raw_complete: bytes, identity: IndexIdentity) -> CoverAdmissionPacket:
    """Whitelist identity metadata only; never expose numeric financial/share facts."""
    doc = extract_primary(raw_complete, identity)
    root, ids = _tree(doc.primary)
    facts = []
    for node, role in _cover_facts(root, ids, doc.identity.cik):
        path = []
        current = node
        while current is not root:
            parent = current.getparent()
            path.append(parent.index(current))
            current = parent
        ref = node_reference(doc.primary, tuple(reversed(path)))
        _, start, end = original._context(ids, node, identity.cik, dimensions=True)
        facts.append(CoverFact(role, _cover_text(node), _cover_value(node, role), ref, start, end))
    if not facts:
        raise ValueError("no supported original identity cover facts")
    return CoverAdmissionPacket(
        identity.cik,
        identity.form,
        identity.filed_date,
        identity.accession,
        identity.archive_path,
        doc.entity_name,
        doc.sic,
        doc.submission_sha256,
        doc.primary_sha256,
        doc.primary_start,
        doc.primary_end,
        tuple(facts),
    )


def _financial_candidates(
    root: Any,
    ids: dict[str, Any],
    cik: int,
    period: AnnualClaim,
    names: tuple[str, ...],
    unit: str,
    instant: bool,
) -> tuple[str, list[Any]] | None:
    for name in names:
        found = []
        for node in root.iter():
            if not isinstance(node.tag, str):
                continue
            ns, local = original._tag(node)
            if ns in original._IX and local != "nonFraction":
                continue
            if ns not in original._IX and not original._taxonomy(ns, "us-gaap"):
                continue
            namespace, concept = original._concept(node, numeric=True)
            if not original._taxonomy(namespace, "us-gaap") or concept != name:
                continue
            try:
                _, start, end = original._context(ids, node, cik, dimensions=False)
            except ValueError:
                continue  # other dimensional/unsupported contexts are not consolidated candidates
            if end != period.end or start != (None if instant else period.start):
                continue
            original._unit(ids, node, unit)
            found.append(node)
        if found:
            if len({original._number(node) for node in found}) != 1:
                raise ValueError("ambiguous conflicting same-period original facts")
            return name, found
    return None


def _financial_value(
    root: Any,
    ids: dict[str, Any],
    identity: IndexIdentity,
    period: AnnualClaim,
    ref: NodeRef,
    names: tuple[str, ...],
    unit: str,
    instant: bool,
) -> Decimal:
    node = _resolve(root, ref)
    ns, concept = original._concept(node, numeric=True)
    if not original._taxonomy(ns, "us-gaap") or concept not in names:
        raise ValueError("original financial concept does not match role")
    _, start, end = original._context(ids, node, identity.cik, dimensions=False)
    if end != period.end or start != (None if instant else period.start):
        raise ValueError("original context does not match exact annual period")
    original._unit(ids, node, unit)
    candidate = _financial_candidates(root, ids, identity.cik, period, names, unit, instant)
    if candidate is None or candidate[0] != concept:
        raise ValueError("fixed original concept precedence mismatch")
    return original._number(node)


def verify_original_claim(
    raw_primary: bytes, identity: IndexIdentity, claim: OriginalClaim
) -> VerifiedOriginal:
    """Revalidate actual original nodes and derive complete source-bound model inputs."""
    identity = IndexIdentity.model_validate(identity)
    claim = OriginalClaim.model_validate(claim)
    if _sha(raw_primary) != claim.primary_sha256:
        raise ValueError("whole primary document hash mismatch")
    if (
        claim.filed_date != identity.filed_date
        or claim.source_url != "https://www.sec.gov/Archives/" + identity.archive_path
    ):
        raise ValueError("original index/filed/source citation mismatch")
    root, ids = _tree(raw_primary)
    latest = claim.periods[-1]
    values = {}
    contexts = {}
    for role, ref in claim.cover_nodes:
        node = _resolve(root, ref)
        namespace, concept = original._concept(node, numeric=False)
        if not original._taxonomy(namespace, "dei") or concept != role:
            raise ValueError("original cover concept does not match role")
        context, start, end = original._context(ids, node, identity.cik, dimensions=True)
        if role in {"TradingSymbol", "Security12bTitle", "SecurityExchangeName"}:
            if not latest.end <= end <= identity.filed_date or start not in (None, latest.start):
                raise ValueError("original class cover period outside report/filing interval")
        elif end != latest.end or start not in (None, latest.start):
            raise ValueError("original cover annual identity mismatch")
        values[role] = _cover_value(node, role)
        contexts[role] = context
    required = {
        "DocumentType": "10-K",
        "DocumentFiscalPeriodFocus": "FY",
        "DocumentFiscalYearFocus": str(latest.fiscal_year),
        "DocumentPeriodEndDate": latest.end.isoformat(),
        "TradingSymbol": claim.symbol,
        "Security12bTitle": claim.raw_title,
    }
    if any(values[k] != v for k, v in required.items()):
        raise ValueError("original cover/claim identity contradiction")
    cik = values["EntityCentralIndexKey"]
    if not cik.isascii() or not cik.isdigit() or int(cik) != identity.cik:
        raise ValueError("original DEI issuer mismatch")
    if values["DocumentAnnualReport"] not in {"true", "1"} or values[
        "DocumentTransitionReport"
    ] not in {"false", "0"}:
        raise ValueError("annual nontransition original required")
    if (
        len(
            {
                contexts[role]
                for role in ("TradingSymbol", "Security12bTitle", "SecurityExchangeName")
            }
        )
        != 1
    ):
        raise ValueError("original class cover fields must share context")
    exchange = original._EXCHANGES.get(values["SecurityExchangeName"].casefold())
    if exchange is None or exchange != claim.exchange:
        raise ValueError("unsupported or contradictory original US exchange")
    years = []
    exact_values = []
    derivations = []
    for period in claim.periods:
        exact = {
            field: Fraction(
                _financial_value(root, ids, identity, period, ref, *FIELD_POLICY[field])
            )
            for field, ref in period.fact_nodes
        }
        if period.gross_profit_cogs is not None:
            if (
                _financial_candidates(
                    root, ids, identity.cik, period, ("GrossProfit",), "USD", False
                )
                is not None
            ):
                raise ValueError("direct GrossProfit precedes derived gross profit")
            cogs = _financial_value(
                root, ids, identity, period, period.gross_profit_cogs, COGS_CONCEPTS, "USD", False
            )
            exact["gross_profit"] = exact["revenue"] - Fraction(cogs)
            derivations.append(
                (period.fiscal_year, "gross_profit = revenue - COGS", str(exact["gross_profit"]))
            )
        fcf = exact["operating_cash_flow"] - exact["capex"]
        derivations.append(
            (period.fiscal_year, "free_cash_flow = operating_cash_flow - capex", str(fcf))
        )
        model_values = {
            field: original._projection(value, field)
            for field, value in exact.items()
            if field != "capex"
        }
        years.append(
            AnnualFundamentals.model_validate(
                {
                    "fiscal_year": period.fiscal_year,
                    "period_end": period.end,
                    "free_cash_flow": original._projection(fcf, "free_cash_flow"),
                    **model_values,
                }
            )
        )
        exact_values.append(
            (period.fiscal_year, tuple((field, str(value)) for field, value in exact.items()))
        )
    history = FundamentalsHistory(
        symbol=claim.symbol,
        cik=identity.cik,
        entity_name=claim.entity_name,
        form=identity.form,
        accession_number=identity.accession,
        source_url=claim.source_url,
        source="audited-original-dom-claims-v1",
        years=tuple(years),
    )
    return VerifiedOriginal(history, identity, claim, tuple(exact_values), tuple(derivations))
