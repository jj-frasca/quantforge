"""Independent fixed assertions for the five synthetic integration receipts."""

import gzip
import json
import math
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

result_path = Path(sys.argv[1])
result = json.loads(result_path.read_text())
artifacts = json.loads(
    gzip.decompress((result_path.parent / "synthetic-artifacts.json.gz").read_bytes())
)


def dated_curve(book):
    return {
        datetime.fromisoformat(p["timestamp"])
        .astimezone(ZoneInfo("America/New_York"))
        .date()
        .isoformat(): (p["strategy_equity"], p["buy_and_hold_equity"])
        for p in book[0]["score"]["forward_equity"]
    }


assert result["economic_trials"] == 0
assert len(result["cases"]) == 5
expected = {
    "preserved": (True, "preserved", [], []),
    "lost": (False, "lost", ["2026-12-08"], []),
    "inserted": (False, "preserved", [], ["2026-12-08"]),
    "repriced": (True, "preserved", [], []),
    "legacy": (False, "unverified", [], []),
}
for case in result["cases"]:
    revised = case["revised"]
    row = revised["row"]
    shown, history, missing, inserted = expected[case["case"]]
    assert revised["shown"] is shown
    assert (row["history"], row["missing_sessions"], row["inserted_sessions"]) == (
        history,
        missing,
        inserted,
    )
    assert row["source_reached"] is True
    assert row["measurement"] == "measured"
    assert revised["session_sequence"] == revised["vendor_finality"] == "unknown"
    assert revised["oracle_match"] and revised["binding_pass"]
    assert case["former"]["binding_pass"]
    assert case["former"]["shown"] is True
    assert case["curves_equal_between_versions"]
    if case["case"] == "repriced":
        assert row["revised_sessions"] > 0
    elif case["case"] in ("preserved", "legacy"):
        assert row["revised_sessions"] == 0
    # Post-observation correction: date insertion/loss can revise later compounded
    # values. Compare the retained curves; no zero-change assumption is valid.
    files = artifacts[case["case"] + "/revised"]["files"]
    before = dated_curve(json.loads(files["book_before.json"]))
    after = dated_curve(json.loads(files["book_after.json"]))
    changed = sum(
        not all(
            math.isclose(a, b, rel_tol=1e-9)
            for a, b in zip(before[d], after[d], strict=True)
        )
        for d in before.keys() & after.keys()
    )
    assert row["revised_sessions"] == changed
assert result["shared_modules_match_candidate"]
print(
    "PASS: five observed paired cases; qualified protocol deviation; zero economic trials"
)
