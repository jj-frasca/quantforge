"""Exercise the public argument parser and output with synthetic retained records."""

import json
import sys

import pytest
from pydantic import ValidationError
from scripts.paper_evidence_report import main


def test_open_cutoffs_relative_to_explicit_friday(tmp_path, monkeypatch, capsys):
    base = {
        "symbol": "FIX",
        "parameters": {},
        "strategy_name": "fixture",
        "frozen_at": "2026-07-01T00:00Z",
    }
    score = {
        "forward_bars": 1,
        "forward_return": 0,
        "forward_sharpe": 0,
        "buy_and_hold_return": 0,
        "buy_and_hold_sharpe": 0,
        "beats_buy_and_hold": False,
    }
    cutoffs = ["2026-07-09T12:00Z", "2026-07-11T00:30+02:00", "2026-07-13T12:00Z"]
    rows = [dict(base, score=dict(score, as_of=t)) for t in cutoffs]
    rows.extend(
        [base, dict(rows[0], status="closed", closed_at=cutoffs[-1], exit_reasons=["fixture"])]
    )
    ledger = tmp_path / "ledger.json"
    ledger.write_text(json.dumps(rows))
    argv = ["paper_evidence_report.py", str(ledger)]
    monkeypatch.setattr(sys, "argv", argv)
    main()
    baseline = json.loads(capsys.readouterr().out)
    assert "open_score_freshness" not in baseline
    monkeypatch.setattr(sys, "argv", [*argv, "--expected-score-date", "2026-07-10"])
    main()
    report = json.loads(capsys.readouterr().out)
    assert report.pop("open_score_freshness") == {
        "expected_utc_date": "2026-07-10",
        "counts": {"before": 1, "on": 1, "after": 1, "missing": 1},
    }
    assert report == baseline
    for bad in ("broken", "2026-07-10T12:00"):
        ledger.write_text(json.dumps([dict(base, score=dict(score, as_of=bad))]))
        with pytest.raises(ValidationError):
            main()
        assert capsys.readouterr().out == ""


@pytest.mark.parametrize("bad", ["2026-02-30", "20260710", "2026-W28-5"])
def test_invalid_expected_date(bad, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["paper_evidence_report.py", "--expected-score-date", bad])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert "YYYY-MM-DD" in capsys.readouterr().err
