"""Composite undervaluation score (ADR-022).

Blends the peer-free signals — where the current P/E and P/S sit within the company's own
history, and the DCF margin of safety — into a single 0-1 score, cited to the latest 10-K.
A low own-history percentile and a positive margin of safety push the score up. Only the
*available* components are averaged; every missing input becomes a flag, never a silent default.
A component excluded because of a sign (loss, non-positive cash flow) counts as 0 cheapness
(ADR-441); one missing for a data reason is still dropped.
Honest per rule 6: it flags a company as *potentially* undervalued, never asserts it is.
"""

import json

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.data.fundamentals import FundamentalsHistory
from app.research.valuation.intrinsic_value import DcfAssumptions, dcf_intrinsic_value
from app.research.valuation.multiples import compute_multiples, identity_gross

VALUATION_POLICY = "ADR-441"
NON_POSITIVE_EPS_FLAG = "non-positive latest EPS — P/E cheapness scored 0 (ADR-441)"
NON_POSITIVE_CASH_FLOW_FLAG = (
    "non-positive DCF base cash flow — margin of safety scored 0 (ADR-441)"
)


class UndervaluationScore(BaseModel):
    """How undervalued a company looks versus its own history + intrinsic value, cited (rule 6)."""

    model_config = ConfigDict(frozen=True, allow_inf_nan=False)

    symbol: str
    cik: int
    entity_name: str
    fiscal_year: int
    form: str
    accession_number: str
    source_url: str
    source: str = "SEC EDGAR"

    current_price: float

    pe_ratio: float | None
    pe_percentile: float | None
    ps_ratio: float | None
    ps_percentile: float | None

    intrinsic_value_per_share: float | None
    margin_of_safety: float | None
    growth_rate_used: float | None
    fcf_is_net_income_proxy: bool

    score: float | None
    flags: list[str]
    valuation_policy: str = "ADR-022"
    dcf_assumptions: DcfAssumptions | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @field_validator("dcf_assumptions", mode="before")
    @classmethod
    def _snapshot_dcf_assumptions(cls, value: object) -> DcfAssumptions | None:
        if value is None:
            return None
        raw = value.model_dump(round_trip=True) if isinstance(value, BaseModel) else value
        rebuilt = DcfAssumptions.model_validate(raw)
        original = json.dumps(raw, sort_keys=True, allow_nan=False, separators=(",", ":"))
        snapshot = json.dumps(
            rebuilt.model_dump(round_trip=True),
            sort_keys=True,
            allow_nan=False,
            separators=(",", ":"),
        )
        if original != snapshot:
            raise ValueError("DCF assumptions must preserve complete canonical JSON evidence")
        return rebuilt


def score_valuation(
    history: FundamentalsHistory,
    price: float,
    *,
    assumptions: DcfAssumptions | None = None,
) -> UndervaluationScore:
    """Score how undervalued ``history``'s company looks at ``price``. ``score`` is the mean of the
    available components — cheapness vs own P/E history, vs own P/S history, and margin of safety
    (each in [0, 1], cheap = high) — or None when no component is computable."""
    multiples = compute_multiples(history, price)
    intrinsic = dcf_intrinsic_value(history, assumptions)
    latest = history.years[-1]

    ivps = intrinsic.intrinsic_value_per_share
    dcf_flags: list[str] = []
    if ivps is not None and identity_gross(latest):
        # DCF divides by the latest diluted shares, an unattributable operand here (ADR-430).
        ivps = None
        dcf_flags.append(
            "latest EPS x diluted shares grossly disagrees with net income (ADR-430)"
            " — DCF per-share value not used"
        )
    margin_of_safety = (ivps - price) / ivps if ivps is not None and ivps > 0 else None

    # ADR-430 precedence: a gross latest year makes the EPS sign (and a net-income proxy base)
    # untrustworthy; a reported FCF's sign does not depend on EPS or shares.
    latest_gross = identity_gross(latest)
    eps_sign_zero = latest.eps is not None and latest.eps <= 0 and not latest_gross
    cash_sign_zero = (
        intrinsic.fcf_base is not None
        and intrinsic.fcf_base <= 0
        and not (latest_gross and intrinsic.fcf_is_net_income_proxy)
    )
    sign_flags: list[str] = []
    if cash_sign_zero:
        margin_of_safety = 0.0
        sign_flags.append(NON_POSITIVE_CASH_FLOW_FLAG)

    components: list[float] = []
    if eps_sign_zero:
        components.append(0.0)
        sign_flags.append(NON_POSITIVE_EPS_FLAG)
    elif multiples.pe_percentile is not None:
        components.append(1.0 - multiples.pe_percentile)
    if multiples.ps_percentile is not None:
        components.append(1.0 - multiples.ps_percentile)
    if margin_of_safety is not None:
        components.append(min(max(margin_of_safety, 0.0), 1.0))

    score = sum(components) / len(components) if components else None
    flags = [*multiples.flags, *intrinsic.flags, *dcf_flags, *sign_flags]
    if score is None:
        flags.append("no valuation components available — cannot score")

    return UndervaluationScore(
        symbol=history.symbol,
        cik=history.cik,
        entity_name=history.entity_name,
        fiscal_year=latest.fiscal_year,
        form=history.form,
        accession_number=history.accession_number,
        source_url=history.source_url,
        source=history.source,
        current_price=price,
        pe_ratio=multiples.pe_ratio,
        pe_percentile=multiples.pe_percentile,
        ps_ratio=multiples.ps_ratio,
        ps_percentile=multiples.ps_percentile,
        intrinsic_value_per_share=ivps,
        margin_of_safety=margin_of_safety,
        growth_rate_used=intrinsic.growth_rate_used,
        fcf_is_net_income_proxy=intrinsic.fcf_is_net_income_proxy,
        score=score,
        flags=flags,
        dcf_assumptions=intrinsic.assumptions,
        valuation_policy=VALUATION_POLICY,
    )
