"""Synthetic checks only. Run with python -m unittest from this directory."""

import unittest
from fractions import Fraction as F

from policy import Pair, decide, evaluate


def sample(*actuals, low=90, high=110):
    return {2019 + i: Pair(low, high, v) for i, v in enumerate(actuals)}


class PolicyTests(unittest.TestCase):
    def test_equality_is_not_a_miss(self):
        self.assertFalse(decide(sample(90, 90, 95, 95, 95), 2024))
        self.assertFalse(decide(sample(89, 89, 89, 101, 101, 101), 2025))

    def test_criteria_are_independent(self):
        self.assertTrue(decide(sample(94, 94, 94, 100, 101), 2024))
        self.assertTrue(decide(sample(98, 98, 98, 100, 101, low=99, high=101), 2024))

    def test_target_cannot_trigger_own_warning(self):
        history = sample(70, 70, 100, 100, 100, 70, 70)
        self.assertFalse(decide(history, 2024))
        self.assertTrue(decide(history, 2025))
        self.assertIsNone(decide(sample(70, 70, 70, 70), 2024))

    def test_noop_and_tie_differ(self):
        panel = {
            "a": sample(80, 80, 80, 80, 80, 95),
            "b": sample(80, 80, 80, 80, 80, 100, low=100, high=100),
            "c": sample(100, 100, 100, 100, 100, 80),
            "d": sample(80, 80, 80, 80, 80, 90),
            "e": sample(90, 90, 90),
        }
        scores, missing = evaluate(panel, 2024)
        self.assertEqual(missing, {"e": "no target"})
        self.assertEqual(
            [r.outcome for r in scores], ["tie", "unchanged", "unchanged", "win"]
        )
        self.assertEqual(sum(r.warn for r in scores), 3)
        self.assertEqual(
            sum(r.control - r.policy for r in scores) / len(scores), F(1, 40)
        )

    def test_bad_range(self):
        for args in [(3, 2, 1), (0, 0, 1)]:
            with self.assertRaises(ValueError):
                Pair(*args)


class InputTest(unittest.TestCase):
    def test_adjust_and_exclude(self):
        from policy import observation

        pool = {
            "low": "4",
            "high": "6",
            "tax_in_forecast": "1",
            "result_without_tax": "5",
        }
        self.assertEqual(observation(pool, 626), Pair(3, 5, 5))
        self.assertIsNone(observation(dict(pool, low=""), 626))
        self.assertIsNone(observation(dict(pool, low="0", high="1"), 626))
        with self.assertRaises(ValueError):
            observation(dict(pool, high="3"), 626)
