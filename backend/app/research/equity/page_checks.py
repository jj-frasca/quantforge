"""What a dossier page may have left out, from saved SEC responses (FINDING-417 to FINDING-419).

Prompts for reading the filing, never proof: a missing tag does not mean a zero amount. Inputs must
be in millions. Run `known_by` first: it keeps what had been filed by a date, in dollars.
"""

from collections import defaultdict
from datetime import date, timedelta
from typing import Any

from app.research.equity.facts import (
    annual_series,
    annual_span,
    latest_period_end,
    trailing_periods,
)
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
    # Normal for a steady business. It acts like debt if buyers earn interest or orders shrink.
    "customer_advances": (
        "ContractWithCustomerLiability",
        "ContractWithCustomerLiabilityCurrent",
        "ContractWithCustomerLiabilityNoncurrent",
        "CustomerAdvancesCurrent",
        "CustomerDepositsCurrent",
    ),
}
_MATURITY = "LongTermDebtMaturitiesRepaymentsOfPrincipal"
# Companies count either fiscal years or rolling twelve months, and name the first year differently.
_DUE = tuple(
    tuple(_MATURITY + part for part in parts)
    for parts in (
        ("InNextTwelveMonths", "RemainderOfFiscalYear", "InNextRollingTwelveMonths"),
        ("InYearTwo", "InRollingYearTwo"),
        ("InYearThree", "InRollingYearThree"),
    )
)
_TAGS = {_CHARGE, *_PAID, *(t for ts in (*_DEBTS.values(), *_DUE) for t in ts)}
_MILLION = 1e6
# Many of these amounts appear only in annual reports, so the newest can be over a year old.
_RECENT = timedelta(days=460)
_LEADERS = "5.02"
_BORROWING = "2.03"
_RESULTS = "2.02"


def known_by(
    facts: dict[str, Any], submissions: dict[str, Any], day: date
) -> tuple[dict[str, Any], dict[str, Any], list[str]]:
    """Both responses as they stood on a day, and the tags dropped for contradicting themselves."""
    limit = day.isoformat()
    kept: dict[str, Any] = {}
    conflicting = []
    for tag in sorted(_TAGS & facts["facts"]["us-gaap"].keys()):
        rows = facts["facts"]["us-gaap"][tag]["units"].get("USD", [])
        rows = [r for r in rows if r["filed"] <= limit]
        values = defaultdict(set)
        for r in rows:
            values[r.get("start"), r["end"], r["accn"]].add(r["val"])
        if any(len(v) > 1 for v in values.values()):
            conflicting.append(tag)
        elif rows:
            kept[tag] = {"units": {"USD": rows}}
    recent = submissions["filings"]["recent"]
    on_time = [i for i, filed in enumerate(recent["filingDate"]) if filed <= limit]
    filings = {column: [values[i] for i in on_time] for column, values in recent.items()}
    return (
        {**facts, "facts": {"us-gaap": kept}},
        {**submissions, "filings": {"recent": filings}},
        conflicting,
    )


def _shared_period(
    facts: dict[str, Any], paid: str, latest_end: date
) -> tuple[str, str, float, float, str | None] | None:
    try:
        charge = trailing_periods(facts, _CHARGE, latest_end)
        payment = trailing_periods(facts, paid, latest_end)
        if charge.annual == payment.annual and charge.interim == payment.interim:
            first, last = charge.annual
            if charge.interim is None:
                return latest_end.isoformat(), "last 12 months", charge.value, payment.value, None
            (start, _), (prior, prior_end) = charge.interim
            if (
                start - last == timedelta(days=1)
                and prior == first
                and first <= prior_end < last < start <= latest_end
            ):
                return latest_end.isoformat(), "last 12 months", charge.value, payment.value, None
    except ValueError:
        pass
    try:
        charges, payments = annual_series(facts, _CHARGE), annual_series(facts, paid)
    except ValueError:
        return None
    shared = charges.keys() & payments.keys()
    end = max((d for d in shared if d <= latest_end.isoformat()), default=None)
    if end is None or date.fromisoformat(end) < latest_end - _RECENT:
        return None
    try:
        close = date.fromisoformat(end)
        span = annual_span(facts, _CHARGE, close, charges[end])
        if span != annual_span(facts, paid, close, payments[end]):
            return None
    except ValueError:
        return None
    return (
        end,
        "last full year with both",
        charges[end].value,
        payments[end].value,
        span[0].isoformat(),
    )


def tax_gap(
    facts: dict[str, Any], submissions: dict[str, Any], inputs: DossierInputs
) -> dict[str, object]:
    """Tax charged less tax paid. The share is of the dossier's revenue, not the period's own."""
    latest_end = latest_period_end(submissions)
    found = [p for tag in _PAID if (p := _shared_period(facts, tag, latest_end))]
    if not found:
        return {"not_found": "no recent period has both figures; read the cash flow statement"}
    end, basis, charge, paid, start = max(found, key=lambda p: p[0])
    return {
        "basis": basis,
        **({"period_start": start} if start else {}),
        "period_end": end,
        "charge": charge / _MILLION,
        "paid": paid / _MILLION,
        "gap_share_of_dossier_revenue": (charge - paid) / _MILLION / inputs.revenue,
    }


def _newest(facts: dict[str, Any], tag: str, since: date) -> dict[str, Any] | None:
    rows = facts["facts"]["us-gaap"].get(tag, {"units": {"USD": []}})["units"]["USD"]
    row: dict[str, Any] | None = max(
        (r for r in rows if date.fromisoformat(r["end"]) >= since),
        key=lambda r: (r["end"], r["filed"], r["accn"]),
        default=None,
    )
    return row


def hidden_debts(
    facts: dict[str, Any], submissions: dict[str, Any], inputs: DossierInputs
) -> dict[str, list[dict[str, object]]]:
    """The newest amount under each tag, in millions. An empty list means that no tag has one."""
    since = latest_period_end(submissions) - _RECENT
    market_value = inputs.price * inputs.shares
    return {
        kind: [
            {
                "tag": tag,
                "period_end": row["end"],
                "accession": row["accn"],
                "amount": row["val"] / _MILLION,
                "share_of_market_value": row["val"] / _MILLION / market_value,
            }
            for tag in tags
            if (row := _newest(facts, tag, since))
        ]
        for kind, tags in _DEBTS.items()
    }


def debt_due(
    facts: dict[str, Any], submissions: dict[str, Any], inputs: DossierInputs
) -> dict[str, object] | None:
    """Debt falling due in each of three years, beside the cash and earnings that could repay it.

    The years start at `period_end`. Some filers count from there and others by fiscal year.
    """
    since = latest_period_end(submissions) - _RECENT
    years = [[row for tag in tags if (row := _newest(facts, tag, since))] for tags in _DUE]
    end = max((row["end"] for year in years for row in year), default=None)
    if end is None:
        return None
    due = [
        max((row["val"] / _MILLION for row in year if row["end"] == end), default=None)
        for year in years
    ]
    yearly = inputs.revenue * inputs.current_margin - inputs.after_tax_interest
    return {
        "period_end": end,
        "due_by_year": due,
        "due_in_years_shown": sum(amount for amount in due if amount is not None),
        "every_year_shown": None not in due,
        "cash_and_three_years_of_earnings": inputs.cash + 3 * yearly,
    }


def _filings(
    submissions: dict[str, Any], item: str, first: date, last: date
) -> list[dict[str, str]]:
    """8-Ks with an item, filed between two days."""
    recent = submissions["filings"]["recent"]
    columns = ("form", "filingDate", "items", "accessionNumber")

    def matches(form: str, items: str) -> bool:
        if item == _RESULTS:
            return form in {"8-K", "8-K/A"} and item in map(str.strip, items.split(","))
        return form.startswith("8-K") and item in items.split(",")

    return [
        {"filed": filed, "accession": accession}
        for form, filed, items, accession in zip(*(recent[c] for c in columns), strict=True)
        if first.isoformat() <= filed <= last.isoformat() and matches(form, items)
    ]


def leader_filings(submissions: dict[str, Any], inputs: DossierInputs) -> list[dict[str, str]]:
    """8-Ks on directors and officers (item 5.02) in the year before the price date."""
    first = inputs.price_date - timedelta(days=365)
    return _filings(submissions, _LEADERS, first, inputs.price_date)


def borrowing_filings(submissions: dict[str, Any], inputs: DossierInputs) -> list[dict[str, str]]:
    """8-Ks on new debt (item 2.03) since the newest balance sheet. Each may change `debt_due`."""
    first = latest_period_end(submissions) + timedelta(days=1)
    return _filings(submissions, _BORROWING, first, inputs.price_date)


def report(
    facts: dict[str, Any], submissions: dict[str, Any], inputs: DossierInputs
) -> dict[str, object]:
    """Every check, using only what had been filed by the dossier's price date."""
    facts, submissions, conflicting = known_by(facts, submissions, inputs.price_date)
    first = latest_period_end(submissions) + timedelta(days=1)
    return {
        "filed_by": inputs.price_date.isoformat(),
        "symbol_matches_filer": inputs.symbol in submissions["tickers"],
        "contradictory_tags_ignored": conflicting,
        "tax": tax_gap(facts, submissions, inputs),
        "hidden_debts": hidden_debts(facts, submissions, inputs),
        "debt_due": debt_due(facts, submissions, inputs),
        "borrowing_filings": borrowing_filings(submissions, inputs),
        "results_filings": _filings(submissions, _RESULTS, first, inputs.price_date),
        "leader_filings": leader_filings(submissions, inputs),
    }
