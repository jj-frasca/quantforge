import unittest

from receipts import parse_passes


class ReceiptTests(unittest.TestCase):
    def test_two_passes_remain_separate(self):
        text = """=== shard 2 attempt 1 ===
Fundamentals coverage: requested_unique=61, provider_invocations=15, returned_experiments=15, screened_pass=8, screened_fail=2, independently_verified_inapplicable=0, unavailable=3, unknown=2, not_reached=46
shard 2: 15 experiments, 0 graduate(s), 46 error(s), yield 25% -> /x
=== shard 2 attempt 2 ===
Fundamentals coverage: requested_unique=61, provider_invocations=16, returned_experiments=16, screened_pass=9, screened_fail=2, independently_verified_inapplicable=0, unavailable=3, unknown=2, not_reached=45
shard 2: 16 experiments, 0 graduate(s), 45 error(s), yield 26% -> /x
"""
        rows = parse_passes(text, 2, 61)
        self.assertEqual([r["pass"] for r in rows], [1, 2])
        self.assertEqual(
            [r["coverage"]["returned_experiments"] for r in rows], [15, 16]
        )

    def test_incomplete_receipt_is_explicit(self):
        rows = parse_passes("=== shard 0 attempt 1 ===\n", 0, 62)
        self.assertIsNone(rows[0]["coverage"])
        self.assertIsNone(rows[0]["summary"])

    def test_incoherent_total_refuses(self):
        text = """=== shard 0 attempt 1 ===
Fundamentals coverage: requested_unique=62, provider_invocations=0, returned_experiments=0, screened_pass=0, screened_fail=0, independently_verified_inapplicable=0, unavailable=0, unknown=0, not_reached=61
"""
        with self.assertRaises(AssertionError):
            parse_passes(text, 0, 62)

    def test_cross_shard_receipt_refuses(self):
        with self.assertRaises(AssertionError):
            parse_passes("=== shard 1 attempt 1 ===\n", 0, 62)


class AdditionalReceiptTests(unittest.TestCase):
    def text(self, providers=1, graduates=0, displayed=50):
        return f"""=== shard 0 attempt 1 ===
Fundamentals coverage: requested_unique=2, provider_invocations={providers}, returned_experiments=1, screened_pass=1, screened_fail=0, independently_verified_inapplicable=0, unavailable=0, unknown=0, not_reached=1
shard 0: 1 experiments, {graduates} graduate(s), 1 error(s), yield {displayed}% -> /x
"""

    def test_provider_count_matches_reached(self):
        with self.assertRaises(AssertionError):
            parse_passes(self.text(providers=2), 0, 2)

    def test_graduates_bounded_by_returned(self):
        with self.assertRaises(AssertionError):
            parse_passes(self.text(graduates=2), 0, 2)

    def test_displayed_yield_matches_format(self):
        with self.assertRaises(AssertionError):
            parse_passes(self.text(displayed=49), 0, 2)

    def test_valid_partial_yield(self):
        self.assertEqual(
            parse_passes(self.text(), 0, 2)[0]["summary"]["rounded_yield"], 50
        )


if __name__ == "__main__":
    unittest.main()
