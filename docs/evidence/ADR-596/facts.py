"""Yearly restructuring figures that one original 10-K tags for its own fiscal years (ADR-596).

python3 -I facts.py INSTANCE_XML
Consolidated yearly dollar facts only. An untagged item is unknown, never zero.
"""

import json
import sys
import xml.etree.ElementTree as ET
from datetime import date

XBRLI = "{http://www.xbrl.org/2003/instance}"
NIL = "{http://www.w3.org/2001/XMLSchema-instance}nil"
FAMILIES = {
    "charge": (
        "RestructuringCharges",
        "RestructuringAndRelatedCostIncurredCost",
        "BusinessExitCosts1",
        "SeveranceCosts1",
    ),
    "charge_with_write_downs": (
        "RestructuringCostsAndAssetImpairmentCharges",
        "RestructuringSettlementAndImpairmentProvisions",
    ),
    "cash_paid": ("PaymentsForRestructuring",),
    "deal_costs": (
        "BusinessCombinationAcquisitionRelatedCosts",
        "BusinessCombinationIntegrationRelatedCosts",
    ),
    "sales": (
        "Revenues",
        "SalesRevenueNet",
        "SalesRevenueGoodsNet",
        "SalesRevenueServicesNet",
    ),
}


def yearly_contexts(root: ET.Element) -> dict[str, int]:
    """Contexts of the whole company over 350 to 380 days, by the year in which they end."""
    found = {}
    for context in root.iter(f"{XBRLI}context"):
        start = context.find(f"{XBRLI}period/{XBRLI}startDate")
        end = context.find(f"{XBRLI}period/{XBRLI}endDate")
        if start is None or end is None:
            continue
        if any(
            "explicitMember" in e.tag or "typedMember" in e.tag for e in context.iter()
        ):
            continue
        first = date.fromisoformat((start.text or "").strip()[:10])
        last = date.fromisoformat((end.text or "").strip()[:10])
        if 350 <= (last - first).days + 1 <= 380:
            found[context.get("id", "")] = (
                last.year if last.month > 1 else last.year - 1
            )
    return found


def dollar_units(root: ET.Element) -> set[str]:
    units = set()
    for unit in root.iter(f"{XBRLI}unit"):
        measures = [(m.text or "").strip() for m in unit.iter(f"{XBRLI}measure")]
        if measures == ["iso4217:USD"]:
            units.add(unit.get("id", ""))
    return units


def yearly_facts(root: ET.Element) -> dict[str, dict[str, dict[int, float]]]:
    """Family, tag and year. A tag with two different values for a year is a conflict and is refused."""
    contexts, units = yearly_contexts(root), dollar_units(root)
    out: dict[str, dict[str, dict[int, float]]] = {family: {} for family in FAMILIES}
    for element in root:
        if "us-gaap" not in element.tag:
            continue
        name = element.tag.rpartition("}")[2]
        family = next((f for f, tags in FAMILIES.items() if name in tags), None)
        year = contexts.get(element.get("contextRef", ""))
        if family is None or year is None or element.get("unitRef") not in units:
            continue
        if element.get(NIL) in ("true", "1") or not (element.text or "").strip():
            continue
        value = float(element.text or "")
        years = out[family].setdefault(name, {})
        if years.setdefault(year, value) != value:
            raise ValueError(f"{name} has two values for {year}")
    return out


def tagged_charge(
    facts: dict[str, dict[str, dict[int, float]]], years: list[int]
) -> float | None:
    """The sum over `years` of the first charge tag, in the fixed order, that covers every year."""
    for tag in FAMILIES["charge"]:
        values = facts["charge"].get(tag, {})
        if all(y in values for y in years):
            return sum(values[y] for y in years)
    return None


def main() -> None:
    print(json.dumps(yearly_facts(ET.parse(sys.argv[1]).getroot()), indent=1))


if __name__ == "__main__":
    main()
