import xml.etree.ElementTree as ET

import pytest
from facts import tagged_charge, yearly_facts

HEAD = """<xbrl xmlns="http://www.xbrl.org/2003/instance"
 xmlns:us-gaap="http://fasb.org/us-gaap/2015-01-31"
 xmlns:xbrldi="http://xbrl.org/2006/xbrldi"
 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
 <unit id="usd"><measure>iso4217:USD</measure></unit>
 <unit id="eur"><measure>iso4217:EUR</measure></unit>"""


def context(name, start, end, member=False):
    segment = (
        "<segment><xbrldi:explicitMember>x</xbrldi:explicitMember></segment>"
        if member
        else ""
    )
    return (
        f'<context id="{name}"><entity>{segment}</entity><period><startDate>{start}</startDate>'
        f"<endDate>{end}</endDate></period></context>"
    )


def fact(tag, ctx, value, unit="usd", extra=""):
    return f'<us-gaap:{tag} contextRef="{ctx}" unitRef="{unit}" {extra}>{value}</us-gaap:{tag}>'


def read(*parts):
    contexts = "".join(
        [
            context("y15", "2015-01-01", "2015-12-31"),
            context("y14", "2014-01-01", "2014-12-31"),
            context("w53", "2014-12-28", "2016-01-02"),
            context("q4", "2015-10-01", "2015-12-31"),
            context("part", "2015-01-01", "2015-12-31", member=True),
        ]
    )
    return yearly_facts(ET.fromstring(HEAD + contexts + "".join(parts) + "</xbrl>"))


def test_only_whole_company_dollar_years_count():
    got = read(
        fact("RestructuringCharges", "y15", 5),
        fact("RestructuringCharges", "q4", 2),
        fact("RestructuringCharges", "part", 3),
        fact("RestructuringCharges", "y14", 9, unit="eur"),
    )
    assert got["charge"] == {"RestructuringCharges": {2015: 5.0}}


def test_a_year_that_ends_in_early_january_belongs_to_the_year_before():
    got = read(fact("RestructuringCharges", "w53", 4))
    assert got["charge"]["RestructuringCharges"] == {2015: 4.0}


def test_zero_is_kept_and_an_empty_fact_stays_unknown():
    got = read(
        fact("RestructuringCharges", "y15", 0),
        fact("RestructuringCharges", "y14", "", extra='xsi:nil="true"'),
    )
    assert got["charge"]["RestructuringCharges"] == {2015: 0.0}
    assert tagged_charge(got, [2015]) == 0.0
    assert tagged_charge(got, [2014, 2015]) is None


def test_two_values_for_one_year_are_refused():
    with pytest.raises(ValueError, match="two values"):
        read(
            fact("RestructuringCharges", "y15", 5),
            fact("RestructuringCharges", "y15", 6),
        )


def test_tags_are_never_added_together_or_joined_across_years():
    got = read(
        fact("RestructuringCharges", "y15", 5),
        fact("SeveranceCosts1", "y15", 3),
        fact("SeveranceCosts1", "y14", 1),
    )
    assert tagged_charge(got, [2014, 2015]) == 4.0
    assert tagged_charge(got, [2015]) == 5.0


def test_write_downs_cash_and_deal_costs_stay_apart():
    got = read(
        fact("RestructuringCostsAndAssetImpairmentCharges", "y15", 50),
        fact("PaymentsForRestructuring", "y15", 7),
        fact("BusinessCombinationAcquisitionRelatedCosts", "y15", 2),
    )
    assert got["charge"] == {}
    assert tagged_charge(got, [2015]) is None
    assert got["cash_paid"] == {"PaymentsForRestructuring": {2015: 7.0}}
    assert got["deal_costs"] == {
        "BusinessCombinationAcquisitionRelatedCosts": {2015: 2.0}
    }
