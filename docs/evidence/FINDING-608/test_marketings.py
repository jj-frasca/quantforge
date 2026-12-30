"""Synthetic checks for ADR-595. No external data or network."""

from datetime import date
from unittest import TestCase

from marketings import compare, extract, pairs


class TestMarketings(TestCase):
    def test_december_and_printed_indexes(self):
        report = """Released January 24, 2014, by the National Agricultural Statistics Service
1,000+ Capacity Feedlots - United States: January 1, 2013 and 2014
Percent of
2013 : 2014 :previous year
Placed on feed during December ...: 120 120 100
Fed cattle marketed during December ...: 200 201 101
Other disappearance during December ...: 1 2 200
Number on Feed by Class on 1,000+ Capacity Feedlots - United States: January 1, 2013 and 2014
"""
        day = date(2014, 1, 24)
        self.assertEqual(extract(report, day), (100, 101))
        for bad in (
            "1,000+",
            "previous year",
            "marketed during December",
            "January 24",
        ):
            with self.assertRaises(ValueError):
                extract(report.replace(bad, "wrong"), day)

    def test_fixed_lag_and_no_missing_month(self):
        observations = [
            (date(2014 + i // 12, i % 12 + 1, 20), 90 if i < 55 else None, 100 + i)
            for i in range(60)
        ]
        result = pairs(observations)
        self.assertEqual(len(result), 55)
        self.assertEqual(result[0], (15, 5))
        self.assertEqual(result[-1], (69, 5))
        for bad in (observations[1:], observations[:2] + observations[1:59]):
            with self.assertRaises(ValueError):
                pairs(bad)

    def test_both_conditions_required(self):
        self.assertFalse(compare([(0, 1), (0, 1), (3, 0)]))
        self.assertFalse(compare([(0, 5), (1, 0)]))
        self.assertTrue(compare([(0, 1), (1, 1), (2, 2)]))
