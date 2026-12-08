import math
from datetime import date
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.data.flow_facts import SelectedFlowFact, SelectedFlowFacts
from app.data.shares_scale import ShareYear, cover_shares_by_accn, scale_repairs

# Ordered GAAP tag fallbacks per concept — filer tag usage varies (ADR-017). The tag reaching the latest fy wins (ADR-438).
_REVENUE_TAGS = (
    "RevenueFromContractWithCustomerExcludingAssessedTax",
    "Revenues",
    "SalesRevenueNet",
    "RevenueFromContractWithCustomerIncludingAssessedTax",  # ADR-440, FINDING-364
)
_NET_INCOME_TAGS = ("NetIncomeLoss",)
_OPERATING_INCOME_TAGS = ("OperatingIncomeLoss",)
_GROSS_PROFIT_TAGS = ("GrossProfit",)
_EPS_TAGS = ("EarningsPerShareDiluted", "EarningsPerShareBasic")
_SHARES_TAGS = (
    "WeightedAverageNumberOfDilutedSharesOutstanding",
    "WeightedAverageNumberOfSharesOutstandingBasic",
)
_OCF_TAGS = (
    "NetCashProvidedByUsedInOperatingActivities",
    "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
)
_CAPEX_TAGS = ("PaymentsToAcquirePropertyPlantAndEquipment",)
# Balance-sheet + cash-flow line items for the quality factors (ADR-029, Layer 1).
_TOTAL_ASSETS_TAGS = ("Assets",)
_CURRENT_ASSETS_TAGS = ("AssetsCurrent",)
_CURRENT_LIABILITIES_TAGS = ("LiabilitiesCurrent",)
_LONG_TERM_DEBT_TAGS = ("LongTermDebtNoncurrent", "LongTermDebt")
_COGS_TAGS = ("CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsSold")
_RETAINED_EARNINGS_TAGS = ("RetainedEarningsAccumulatedDeficit",)
_EQUITY_TAGS = (
    "StockholdersEquity",
    "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
)


class FundamentalSnapshot(BaseModel):
    """Point-in-time fundamentals for a symbol, each figure traceable to a specific SEC filing
    (ADR-017). Reports what the filer stated — never a claim of correctness (rule 6)."""

    model_config = ConfigDict(frozen=True, allow_inf_nan=False)

    symbol: str
    cik: int
    entity_name: str
    fiscal_year: int
    form: str
    accession_number: str
    source_url: str
    source: str = "SEC EDGAR"

    revenue: float
    revenue_growth_yoy: float | None = None
    gross_margin: float | None = None
    net_margin: float | None = None
    eps: float | None = None
    pe_ratio: float | None = None  # None until joined with a market price


class AnnualFundamentals(BaseModel):
    """One fiscal year of line items for a symbol (ADR-022). ``price`` is the market price near
    the fiscal-year end, joined from the price layer upstream — EDGAR carries no prices."""

    model_config = ConfigDict(frozen=True)

    fiscal_year: int
    period_end: date | None = None
    revenue: float
    net_income: float | None = None
    eps: float | None = None
    shares_diluted: float | None = None
    # k when shares_diluted was rescaled by 10^(-3k) under ADR-432; None means as filed.
    shares_scale_repair: int | None = Field(default=None, exclude_if=lambda v: v is None)
    free_cash_flow: float | None = None
    # Balance-sheet + cash-flow line items for the quality factors (ADR-029). Each is None when
    # the filer does not report the tag (resilient per-field, like the other optional fields).
    total_assets: float | None = None
    total_current_assets: float | None = None
    total_current_liabilities: float | None = None
    long_term_debt: float | None = None
    gross_profit: float | None = None
    operating_cash_flow: float | None = None
    retained_earnings: float | None = None
    total_equity: float | None = None
    price: float | None = None
    flow_facts: SelectedFlowFacts | None = Field(default=None, exclude_if=lambda v: v is None)


class FundamentalsHistory(BaseModel):
    """Multi-year fundamentals for a symbol, oldest→newest, cited to the latest 10-K (ADR-022).
    Reports what the filer stated — never a claim of correctness (rule 6)."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    cik: int
    entity_name: str
    form: str
    accession_number: str
    source_url: str
    source: str = "SEC EDGAR"

    years: tuple[AnnualFundamentals, ...]


class FundamentalCriteria(BaseModel):
    """Tunable 'sane fundamentals' thresholds (ADR-017). A None threshold skips that check."""

    model_config = ConfigDict(frozen=True, allow_inf_nan=False)

    min_revenue_growth_yoy: float | None = 0.0
    min_net_margin: float | None = 0.0


class FundamentalScreen(BaseModel):
    """Whether a name's fundamentals clear the criteria, with a reason per failed check."""

    model_config = ConfigDict(frozen=True)

    passed: bool
    reasons: list[str] = []


def screen_fundamentals(
    snapshot: FundamentalSnapshot, criteria: FundamentalCriteria
) -> FundamentalScreen:
    """Enabled checks fail missing or nonfinite metrics; disabled checks ignore their metrics.

    Snapshot numeric persistence and provider missingness remain separate (FINDING-320).
    """
    reasons: list[str] = []
    if criteria.min_revenue_growth_yoy is not None:
        g = snapshot.revenue_growth_yoy
        if g is None:
            reasons.append("revenue growth unavailable (cannot verify)")
        elif not math.isfinite(g):
            reasons.append("revenue growth is not finite (cannot verify)")
        elif g < criteria.min_revenue_growth_yoy:
            reasons.append(f"revenue growth {g:.1%} < {criteria.min_revenue_growth_yoy:.1%}")
    if criteria.min_net_margin is not None:
        m = snapshot.net_margin
        if m is None:
            reasons.append("net margin unavailable (cannot verify)")
        elif not math.isfinite(m):
            reasons.append("net margin is not finite (cannot verify)")
        elif m < criteria.min_net_margin:
            reasons.append(f"net margin {m:.1%} < {criteria.min_net_margin:.1%}")
    return FundamentalScreen(passed=not reasons, reasons=reasons)


def _iso(value: object) -> date | None:
    try:
        return date.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


def _annual_duration(row: dict[str, Any]) -> bool:
    raw_start, raw_end = row.get("start"), row.get("end")
    if raw_start is None:
        return raw_end is None or _iso(raw_end) is not None  # period-less legacy or instant
    start, end = _iso(raw_start), _iso(raw_end)
    return start is not None and end is not None and 350 <= (end - start).days <= 380


def _tag_annual_rows(gaap: dict[str, Any], tag: str, unit: str) -> list[dict[str, Any]]:
    """One tag's FY 10-K rows, one per reported fy, ordered by fy (ADR-437).

    A row with `start` must last 350-380 days (FINDING-363: 10-K quarterly notes tag Q4 as
    fp=FY); instants (no `start`) are kept; unparseable dates reject the row. Per fy the latest
    filed wins, then the latest `end` within that filing; a fy whose pick ends before another
    FY row of the same filing (a promoted comparative) is dropped.
    """
    node = gaap.get(tag)
    if not node:
        return []
    rows = node.get("units", {}).get(unit, [])
    fy_rows = [r for r in rows if r.get("fp") == "FY" and str(r.get("form", "")).startswith("10-K")]
    last_end: dict[object, date] = {}
    for r in fy_rows:
        end = _iso(r.get("end"))
        if end is not None and (r.get("accn") not in last_end or end > last_end[r.get("accn")]):
            last_end[r.get("accn")] = end
    by_year: dict[int, dict[str, Any]] = {}
    annual = [r for r in fy_rows if _annual_duration(r)]
    for row in sorted(annual, key=lambda r: (r.get("filed", ""), r.get("end") or "")):
        by_year[int(row["fy"])] = row  # later filed overwrites -> latest restatement wins
    return [
        by_year[fy]
        for fy in sorted(by_year)
        if _iso(by_year[fy].get("end")) == last_end.get(by_year[fy].get("accn"))
    ]


def _chosen_tag_rows(
    gaap: dict[str, Any], tags: tuple[str, ...], unit: str
) -> tuple[str, list[dict[str, Any]]] | None:
    """The fallback tag whose admitted rows reach the latest fy; ties keep tag order (ADR-438).

    The whole series comes from that one tag: per-year merging across tags splices different
    scopes (FINDING-361).
    """
    best: tuple[str, list[dict[str, Any]]] | None = None
    for tag in tags:
        rows = _tag_annual_rows(gaap, tag, unit)
        if rows and (best is None or int(rows[-1]["fy"]) > int(best[1][-1]["fy"])):
            best = (tag, rows)
    return best


def _annual_facts(
    gaap: dict[str, Any], tags: tuple[str, ...], unit: str = "USD"
) -> list[dict[str, Any]]:
    """Annual rows of the chosen fallback tag (ADR-437/438), ordered by reported fy."""
    chosen = _chosen_tag_rows(gaap, tags, unit)
    return chosen[1] if chosen else []


def parse_company_facts(company_facts: dict[str, Any], symbol: str) -> FundamentalSnapshot:
    """Parse CompanyFacts into a snapshot for the latest selected reported fiscal-year label.

    Duration rows must be annual; per fy the latest filing's latest end wins (ADR-437).

    Raises ValueError if no annual revenue facts are present (revenue anchors margins + growth).
    """
    cik = int(company_facts.get("cik", 0))
    entity_name = str(company_facts.get("entityName", symbol))
    gaap = company_facts.get("facts", {}).get("us-gaap", {})

    revenue_rows = _annual_facts(gaap, _REVENUE_TAGS)
    if not revenue_rows:
        raise ValueError(f"no annual revenue facts found for {symbol!r}")
    latest = revenue_rows[-1]
    fiscal_year = int(latest["fy"])
    revenue = float(latest["val"])

    revenue_growth_yoy: float | None = None
    if len(revenue_rows) >= 2 and int(revenue_rows[-2]["fy"]) == fiscal_year - 1:
        prior = float(revenue_rows[-2]["val"])
        if prior != 0.0:
            revenue_growth_yoy = (revenue - prior) / abs(prior)

    def _latest_value_for_year(tags: tuple[str, ...], unit: str = "USD") -> float | None:
        rows = _annual_facts(gaap, tags, unit)
        for row in rows:
            if int(row["fy"]) == fiscal_year:
                return float(row["val"])
        return None

    net_income = _latest_value_for_year(_NET_INCOME_TAGS)
    gross_profit = _latest_value_for_year(_GROSS_PROFIT_TAGS)
    eps = _latest_value_for_year(_EPS_TAGS, unit="USD/shares")

    net_margin = net_income / revenue if net_income is not None and revenue != 0.0 else None
    gross_margin = gross_profit / revenue if gross_profit is not None and revenue != 0.0 else None

    accession = str(latest["accn"])
    return FundamentalSnapshot(
        symbol=symbol,
        cik=cik,
        entity_name=entity_name,
        fiscal_year=fiscal_year,
        form=str(latest["form"]),
        accession_number=accession,
        source_url=(
            f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}"
            f"&type=10-K&accession_number={accession}"
        ),
        revenue=revenue,
        revenue_growth_yoy=revenue_growth_yoy,
        gross_margin=gross_margin,
        net_margin=net_margin,
        eps=eps,
    )


def _year_value_map(
    gaap: dict[str, Any], tags: tuple[str, ...], unit: str = "USD"
) -> dict[int, float]:
    """Fiscal-year → value for the chosen fallback tag (ADR-438). Empty if no tag matches."""
    return {int(row["fy"]): float(row["val"]) for row in _annual_facts(gaap, tags, unit)}


def _selected_flow_rows(
    gaap: dict[str, Any], tags: tuple[str, ...], unit: str = "USD"
) -> tuple[list[dict[str, Any]], dict[int, SelectedFlowFact]]:
    """Keep the selector's rows and their actual chosen tag together."""
    chosen = _chosen_tag_rows(gaap, tags, unit)
    if chosen is None:
        return [], {}
    tag, rows = chosen
    keys = ("fy", "fp", "form", "filed", "accn", "start", "end", "frame", "val")
    return rows, {
        int(row["fy"]): SelectedFlowFact(
            tag=tag, unit=unit, row={key: row[key] for key in keys if key in row}
        )
        for row in rows
    }


def parse_company_facts_history(company_facts: dict[str, Any], symbol: str) -> FundamentalsHistory:
    """Parse CompanyFacts into history ordered by selected reported fiscal-year labels (ADR-022).

    Duration rows must be annual; per fy the latest filing's latest end wins (ADR-437).

    Revenue anchors the set of fiscal years; other line items are joined per year where present.
    Raises ValueError if no annual revenue facts exist.
    Raises OverflowError if the revenue-minus-COGS fallback is nonfinite (ADR-380).
    """
    cik = int(company_facts.get("cik", 0))
    entity_name = str(company_facts.get("entityName", symbol))
    gaap = company_facts.get("facts", {}).get("us-gaap", {})

    revenue_rows, revenue_facts = _selected_flow_rows(gaap, _REVENUE_TAGS)
    if not revenue_rows:
        raise ValueError(f"no annual revenue facts found for {symbol!r}")

    revenue_by_year = {int(row["fy"]): float(row["val"]) for row in revenue_rows}
    period_end_by_year = {
        int(row["fy"]): date.fromisoformat(row["end"]) for row in revenue_rows if row.get("end")
    }
    ni_rows, ni_facts = _selected_flow_rows(gaap, _NET_INCOME_TAGS)
    net_income = {int(row["fy"]): float(row["val"]) for row in ni_rows}
    eps_rows, eps_facts = _selected_flow_rows(gaap, _EPS_TAGS, unit="USD/shares")
    _, oi_facts = _selected_flow_rows(gaap, _OPERATING_INCOME_TAGS)
    eps = {int(row["fy"]): float(row["val"]) for row in eps_rows}
    shares_rows = _annual_facts(gaap, _SHARES_TAGS, unit="shares")
    shares = {int(row["fy"]): float(row["val"]) for row in shares_rows}
    cover = cover_shares_by_accn(company_facts)
    repairs = scale_repairs(
        {
            int(row["fy"]): ShareYear(
                eps=eps.get(int(row["fy"])),
                shares=float(row["val"]),
                net_income=net_income.get(int(row["fy"])),
                cover=cover.get(str(row.get("accn"))),
            )
            for row in shares_rows
            if int(row["fy"]) in revenue_by_year
        }
    )
    for fy, k in repairs.items():
        shares[fy] = shares[fy] * 10 ** (-3 * k)
    ocf = _year_value_map(gaap, _OCF_TAGS)
    capex = _year_value_map(gaap, _CAPEX_TAGS)
    total_assets = _year_value_map(gaap, _TOTAL_ASSETS_TAGS)
    current_assets = _year_value_map(gaap, _CURRENT_ASSETS_TAGS)
    current_liabilities = _year_value_map(gaap, _CURRENT_LIABILITIES_TAGS)
    long_term_debt = _year_value_map(gaap, _LONG_TERM_DEBT_TAGS)
    gross_profit = _year_value_map(gaap, _GROSS_PROFIT_TAGS)
    cogs = _year_value_map(gaap, _COGS_TAGS)
    retained_earnings = _year_value_map(gaap, _RETAINED_EARNINGS_TAGS)
    equity = _year_value_map(gaap, _EQUITY_TAGS)

    years: list[AnnualFundamentals] = []
    for fy in sorted(revenue_by_year):
        cash_from_ops, capital_spend = ocf.get(fy), capex.get(fy)
        fcf = (
            cash_from_ops - capital_spend
            if cash_from_ops is not None and capital_spend is not None
            else None
        )
        # GrossProfit direct; else derive revenue - COGS when a COGS tag is present.
        gp = gross_profit.get(fy)
        if gp is None and cogs.get(fy) is not None:
            gp = revenue_by_year[fy] - cogs[fy]
            if not math.isfinite(gp):
                raise OverflowError("derived gross profit is not finite")
        years.append(
            AnnualFundamentals(
                fiscal_year=fy,
                period_end=period_end_by_year.get(fy),
                revenue=revenue_by_year[fy],
                net_income=net_income.get(fy),
                eps=eps.get(fy),
                shares_diluted=shares.get(fy),
                shares_scale_repair=repairs.get(fy),
                free_cash_flow=fcf,
                total_assets=total_assets.get(fy),
                total_current_assets=current_assets.get(fy),
                total_current_liabilities=current_liabilities.get(fy),
                long_term_debt=long_term_debt.get(fy),
                gross_profit=gp,
                operating_cash_flow=cash_from_ops,
                retained_earnings=retained_earnings.get(fy),
                total_equity=equity.get(fy),
                flow_facts=SelectedFlowFacts(
                    revenue=revenue_facts[fy],
                    net_income=ni_facts.get(fy),
                    eps=eps_facts.get(fy),
                    operating_income=oi_facts.get(fy),
                ),
            )
        )

    latest = revenue_rows[-1]
    accession = str(latest["accn"])
    return FundamentalsHistory(
        symbol=symbol,
        cik=cik,
        entity_name=entity_name,
        form=str(latest["form"]),
        accession_number=accession,
        source_url=(
            f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}"
            f"&type=10-K&accession_number={accession}"
        ),
        years=tuple(years),
    )
