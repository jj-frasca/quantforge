"""Evaluation evidence is hash-bound, so no commit hook may rewrite it."""

import re
from pathlib import Path

import pytest

CONFIG = Path(__file__).resolve().parents[3] / ".pre-commit-config.yaml"


def _exclude() -> re.Pattern[str]:
    found = re.search(r"^exclude: '(.+)'$", CONFIG.read_text(), re.MULTILINE)
    assert found, "no top-level exclude in .pre-commit-config.yaml"
    return re.compile(found.group(1))


@pytest.mark.parametrize(
    "path",
    [
        "docs/evidence/ADR-448/cohort-1-evaluation/START.json",
        "docs/evidence/ADR-448/cohort-8-evaluation/source-0001.json",
        "docs/evidence/ADR-444/evaluation/result.json",
    ],
)
def test_hooks_skip_evaluation_evidence(path: str) -> None:
    assert _exclude().search(path)


@pytest.mark.parametrize(
    "path",
    [
        "docs/evidence/ADR-448/RUNBOOK.md",
        "docs/evidence/ADR-448/custody/cohort-1/2026-W51.json",
        "backend/scripts/evaluate_cohort_series.py",
        "docs/adr/ADR-450-cohort-series-window-mechanics.md",
    ],
)
def test_hooks_still_cover_everything_else(path: str) -> None:
    assert not _exclude().search(path)
