import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[2] / "scripts" / "paper_fill_evidence.py"
START = "2001-01-05T12:00:00Z"
ACK = "2001-01-05T12:01:00Z"
LATE = "2001-01-08T09:00:00Z"
READ = "2001-01-08T12:00:00Z"


class Cli(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.a = Path(folder.name) / "ack.json"
        self.b = self.a.with_name("activity.json")
        self.ack = {
            "schema": "paper-ack-v1",
            "source": {
                "run_id": "fixture-run",
                "attempt": "1",
                "paper_scope": "fixture-paper",
                "checkout_sha": "a" * 40,
                "started_at": START,
            },
            "order_id": "fixture-order",
            "symbol": "FIX",
            "side": "buy",
            "qty": "3",
            "status": "pending_new",
            "observed_at": ACK,
        }
        self.a.write_text(json.dumps(self.ack))
        self.digest = hashlib.sha256(self.a.read_bytes()).hexdigest()
        self.event = {
            "activity_type": "FILL",
            "id": "activity-A",
            "order_id": "fixture-order",
            "symbol": "FIX",
            "side": "buy",
            "qty": "0.125",
            "price": "10.035",
            "transaction_time": START,
        }
        self.page = {"cursor": None, "activities": [self.event], "observed_at": READ}
        self.bundle = {
            "schema": "paper-fill-pages-v1",
            "ack_sha256": self.digest,
            "paper_scope": "fixture-paper",
            "through": READ,
            "pages": [self.page],
        }

    def invoke(self, *, activity=True, valid=True):
        args = [sys.executable, str(CLI), str(self.a)]
        if activity:
            self.b.write_text(json.dumps(self.bundle))
            args.append(str(self.b))
        proc = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0 if valid else 2, proc.stderr)
        if valid:
            result = json.loads(proc.stdout)
            self.assertEqual(result["ack_sha256"], self.digest)
            self.assertEqual(result["current_holdings"], "unknown")
            return result
        self.assertEqual(proc.stdout, "")
        return proc.stderr

    def test_cutoff_plus_one_nanosecond(self):
        self.event["transaction_time"] = "2001-01-08T12:00:00.000000001Z"
        self.assertIn("outside query interval", self.invoke(valid=False))

    def test_same_id_distinct_nanoseconds(self):
        self.event["transaction_time"] = "2001-01-05T12:00:00.123456781Z"
        self.page["activities"].append(
            dict(self.event, transaction_time="2001-01-05T12:00:00.123456782Z")
        )
        self.assertIn("conflicting activity ID", self.invoke(valid=False))

    def test_equivalent_offsets_and_original_text(self):
        original = "2001-01-08T06:30:00.000000000-05:30"
        self.event["transaction_time"] = original
        self.page["activities"].append(dict(self.event, transaction_time=READ))
        result = self.invoke()
        self.assertEqual(result["duplicate_count"], 1)
        self.assertEqual(result["fills"][0]["transaction_time"], original)

    def test_reject_unsupported_times(self):
        for value in (
            "12:00:00.1234567890Z",
            "12:00:00+00:00:00.5",
            "12:00:00-00:00",
            "12:00:00+01:60",
            "12:00:00+24:00",
            "12:00:60Z",
            "12:00:00.Z",
        ):
            with self.subTest(value=value):
                self.event["transaction_time"] = "2001-01-05T" + value
                self.invoke(valid=False)

    def test_ack_only_or_snapshot(self):
        self.assertIsNone(self.invoke(activity=False)["observed_qty"])
        self.a.write_text('{"cash":"100","n_positions":5}')
        self.invoke(activity=False, valid=False)

    def test_missing_and_exhausted(self):
        self.page["activities"] = []
        for extra in ({}, {"next_cursor": "next"}, {"next_cursor": None}):
            self.page.update(extra)
            r = self.invoke()
            self.assertEqual(r["pagination"], "incomplete")
            self.assertIsNone(r["observed_qty"])
        self.page["exhaustion_verified"] = True
        self.assertEqual(self.invoke()["observed_qty"], "0")

    def test_late_partial_and_duplicate(self):
        self.page["next_cursor"] = "p2"
        late = dict(self.event, id="activity-B", qty="0.250", transaction_time=LATE)
        self.bundle["pages"].append(
            {
                "cursor": "p2",
                "next_cursor": None,
                "exhaustion_verified": True,
                "activities": [self.event, late],
                "observed_at": READ,
            }
        )
        r = self.invoke()
        self.assertEqual((r["observed_qty"], r["duplicate_count"]), ("0.375", 1))
        self.assertEqual([f["price"] for f in r["fills"]], ["10.035"] * 2)
        self.assertEqual(r["pagination"], "complete_for_declared_window")

    def test_conflict_overfill_and_identity(self):
        self.page["activities"].append(dict(self.event, price="22"))
        self.assertIn("conflicting activity", self.invoke(valid=False))
        self.page["activities"].pop()
        for field, bad in (
            ("qty", "3.001"),
            ("price", "NaN"),
            ("qty", 0.1),
            ("side", "sell"),
            ("order_id", "another"),
            ("symbol", "fix"),
            ("id", ""),
            ("transaction_time", "2001-01-05T12:00"),
            ("activity_type", "DIV"),
        ):
            with self.subTest(field=field):
                self.page["activities"] = [dict(self.event, **{field: bad})]
                self.invoke(valid=False)

    def test_bad_time_scope_and_cursor(self):
        for k, v in (
            ("cursor", "gap"),
            ("observed_at", ACK),
            ("observed_at", "2001-01-08T12:00"),
            ("next_cursor", "repeat"),
        ):
            self.bundle["pages"] = [dict(self.page, **{k: v})]
            if k == "next_cursor":
                self.bundle["pages"].append(dict(self.page, cursor=v, next_cursor=v))
            self.invoke(valid=False)
        self.bundle["pages"] = [self.page]
        self.bundle["ack_sha256"] = "wrong"
        self.invoke(valid=False)
        self.bundle.update(ack_sha256=self.digest, paper_scope="wrong")
        self.invoke(valid=False)


if __name__ == "__main__":
    unittest.main()
