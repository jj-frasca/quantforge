"""What a dossier page may have left out, from saved SEC responses (FINDING-417 to FINDING-419).

Prompts for reading the filing, never proof: a missing tag does not mean a zero amount.
"""

from datetime import date, timedelta
from typing import Any

from app.research.equity.facts import annual_series, latest_period_end, trailing_year
from app.research.equity.scenario import DossierInputs

_CHARGE = "IncomeTaxExpenseBenefit"
_PAID = ("IncomeTaxesPaidNet", "IncomeTaxesPaid")
_DEBTS = {
    "supplier_finance": (
        "SupplierFinanceProgramObligationCurrent",
        "SupplierFinanceProgramObligation",
    ),
    "disputed_tax": ("UnrecognizedTaxBenefits", "LiabilityForUncertainTaxPositionsNoncurrent"),
    "minority_interest": (
        "MinorityInterest",
        "RedeemableNoncontrollingInterestEquityCarryingAmount",
    ),
    "preferred_shares": (
        "PreferredStockValue",
        "TemporaryEquityCarryingAmountAttributableToParent",
    ),
    "pension": (
        "PensionAndOtherPostretirementDefinedBenefitPlansLiabilitiesNoncurrent",
        "DefinedBenefitPensionPlanLiabilitiesNoncurrent",
    ),
    "purchase_payments_owed": (
        "BusinessCombinationContingentConsiderationLiability",
        "BusinessCombinationContingentConsiderationLiabilityNoncurrent",
    ),
}
_MATURITY = "LongTermDebtMaturitiesRepaymentsOfPrincipal"
# Companies count either fiscal years or rolling twelve months, and name the first year differently.
_DUE = (
    ("InNextTwelveMonths", "RemainderOfFiscalYear", "InNextRollingTwelveMonths"),
    ("InYearTwo", "InRollingYearTwo"),
    ("InYearThree", "InRollingYearThree"),
)
_MILLION = 1e6
# Many of these amounts appear only in annual reports, so the newest can be over a year old.
_RECENT = timedelta(days=460)
_LEADERS = "5.02"


def _shared_period(
    facts: dict[str, Any], paid: str, latest_end: date
) -> tuple[str, float, float] | None:
    try:
        both = trailing_year(facts, _CHARGE, latest_end), trailing_year(facts, paid, latest_end)
        return latest_end.isoformat(), *both
    except ValueError:
        pass
    try:
        charges, payments = annual_series(facts, _CHARGE), annual_series(facts, paid)
    except ValueError:
        return None
    end = max(charges.keys() & payments.keys(), default=None)
    if end is None or date.fromisoformat(end) < latest_end - _RECENT:
        return None
    return end, charges[end].value, payments[end].value


def tax_gap(
    facts: dict[str, Any], submissions: dict[str, Any], inputs: DossierInputs
) -> dict[str, object]:
    """Tax charged less tax paid, over the dossier's revenue. Inputs must be in millions."""
    latest_end = latest_period_end(submissions)
    found = [p for tag in _PAID if (p := _shared_period(facts, tag, latest_end))]
    if not found:
        return {"not_found": "no recent period has both figures; read the cash flow statement"}
    end, charge, paid = max(found, key=lambda p: p[0])
    return {
        "period_end": end,
        "charge": charge / _MILLION,
        "paid": paid / _MILLION,
        "gap_share_of_revenue": (charge - paid) / _MILLION / inputs.revenue,
    }


def _newest(facts: dict[str, Any], tag: str, since: date) -> tuple[float, str, str] | None:
    rows = facts["facts"]["us-gaap"].get(tag, {"units": {}})["units"].get("USD", [])
    recent = [r for r in rows if date.fromisoformat(r["end"]) >= since]
    if not recent:
        return None
    row = max(recent, key=lambda r: (r["end"], r["filed"]))
    return row["val"] / _MILLION, row["end"], tag


def hidden_debts(
    facts: dict[str, Any], submissions: dict[str, Any], inputs: DossierInputs
) -> dict[str, dict[str, object] | None]:
    """The largest recent amount of each kind, in millions, or None when no tag has one."""
    since = latest_period_end(submissions) - _RECENT
    market_value = inputs.price * inputs.shares
    report: dict[str, dict[str, object] | None] = {}
    for kind, tags in _DEBTS.items():
        found = [row for tag in tags if (row := _newest(facts, tag, since))]
        if not found:
            report[kind] = None
            continue
        amount, end, tag = max(found)
        report[kind] = {
            "tag": tag,
            "period_end": end,
            "amount": amount,
            "share_of_market_value": amount / market_value,
        }
    return report


def debt_due(
    facts: dict[str, Any], submissions: dict[str, Any], inputs: DossierInputs
) -> dict[str, object] | None:
    """Debt falling due in about three years, beside the cash and earnings that could repay it."""
    since = latest_period_end(submissions) - _RECENT
    years = [
        [row for name in names if (row := _newest(facts, _MATURITY + name, since))]
        for names in _DUE
    ]
    end = max((row[1] for year in years for row in year), default=None)
    if end is None:
        return None
    due = sum(max((row[0] for row in year if row[1] == end), default=0.0) for year in years)
    yearly = inputs.revenue * inputs.current_margin - inputs.after_tax_interest
    return {
        "period_end": end,
        "due_within_three_years": due,
        "cash_and_three_years_of_earnings": inputs.cash + 3 * yearly,
    }


def leader_filings(submissions: dict[str, Any], inputs: DossierInputs) -> list[dict[str, str]]:
    """8-Ks on directors and officers (item 5.02) in the year before the price date."""
    recent = submissions["filings"]["recent"]
    columns = ("form", "filingDate", "items", "accessionNumber")
    first = (inputs.price_date - timedelta(days=365)).isoformat()
    return [
        {"filed": filed, "accession": accession}
        for form, filed, items, accession in zip(*(recent[c] for c in columns), strict=True)
        if form.startswith("8-K")
        and _LEADERS in items.split(",")
        and first <= filed <= inputs.price_date.isoformat()
    ]
