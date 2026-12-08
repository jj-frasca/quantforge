"""Full sealed geometry verifies no financial computation follows final decision."""

from pathlib import Path

import pytest
from tests.unit.test_second_cohort_evaluator import OPEN, REPO, _provider

from app.research.cross_sectional import second_cohort_evaluator as ev


def test_full_accounts_and_screen_finish_before_final_decision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plan = ev.prepare(REPO)
    root = tmp_path / "financial-boundary"
    provider, _ = _provider(plan)
    decision_taken = False
    financial_calls = []
    original_hold, original_screen = ev.funded_hold, ev.exact_funded_screen

    def hold(*args, **kwargs):
        assert not decision_taken
        financial_calls.append("account")
        return original_hold(*args, **kwargs)

    def screen(*args, **kwargs):
        assert not decision_taken
        financial_calls.append("screen")
        return original_screen(*args, **kwargs)

    def clock():
        nonlocal decision_taken
        if (root / "candidate.json").exists():
            assert financial_calls == ["account", "account", "account", "screen"]
            if decision_taken:
                return ev.WINDOW_END  # late metadata observation, no more economics
            decision_taken = True
        return OPEN

    monkeypatch.setattr(ev, "funded_hold", hold)
    monkeypatch.setattr(ev, "exact_funded_screen", screen)
    receipt = ev.evaluate_synthetic(plan, root, provider_factory=lambda: provider, clock=clock)
    assert decision_taken and receipt["status"] == "COMPLETE"
    assert "accounts" not in receipt
    assert ev.completed_candidate(root)["screen_passed"] is False
