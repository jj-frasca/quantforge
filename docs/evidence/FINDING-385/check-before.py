"""Independent fixed assertions for the five synthetic integration receipts."""

import json
import sys
from pathlib import Path

result = json.loads(Path(sys.argv[1]).read_text())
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
    else:
        assert row["revised_sessions"] == 0
assert result["shared_modules_match_candidate"]
print("PASS: five fixed paired integration cases; zero economic trials")
