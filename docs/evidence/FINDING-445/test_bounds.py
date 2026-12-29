"""Synthetic checks only. The archive is never opened here."""

import unittest
from decimal import Decimal as D

from bounds import decode, measure, starts


class BoundsTest(unittest.TestCase):
    def test_two_observations_and_a_missing_endpoint(self):
        # Latest 20%, mean 10%, midpoint 15%. At 14%, halfway saves
        # five points vs latest and three vs mean. At 20%, it loses
        # five vs latest and saves five vs mean.
        rows = [(D(".20"), D(".10"), end) for end in [D(".14"), D(".20"), None]]
        self.assertEqual(measure(rows, 0), (D(0), -D(5) / 3, D(5) / 3))
        self.assertEqual(measure(rows, 1), (D(4), D(1), D(13) / 3))
        for index in (0, 1):
            for extreme, endpoint in [(1, rows[2][index]), (2, D(".15"))]:
                complete = rows[:2] + [(D(".20"), D(".10"), endpoint)]
                self.assertEqual(
                    measure(complete, index)[0], measure(rows, index)[extreme]
                )

    def test_calendar_and_missingness(self):
        history = {year: D(".4") for year in range(2009, 2014)}
        self.assertEqual(list(starts(history)), [])
        history[2013] = D(".02")
        self.assertEqual(list(starts(history)), [(2013, (D(".02"), D(".324"), None))])
        self.assertEqual(
            measure([next(starts(history))[1]], 0), (None, D("-15.2"), D("15.2"))
        )
        history[2016] = D(0)
        self.assertEqual(next(starts(history))[1][-1], D(0))
        del history[2011]
        self.assertEqual(list(starts(history)), [])
        with self.assertRaises(ValueError):
            list(starts({2026: D(".10")}))

    def test_refuse_changed_bytes_before_decompression(self):
        with self.assertRaisesRegex(ValueError, "digest"):
            decode(b"not the pin")
