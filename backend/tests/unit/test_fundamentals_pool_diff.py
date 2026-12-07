"""Deployment diff between two fundamentals-pool revisions (scripts/fundamentals_pool_diff.py)."""

import importlib
from typing import Any

diff = importlib.import_module("scripts.fundamentals_pool_diff")


def _row(
    cik: int,
    combined: float | None,
    *,
    fy: int = 2025,
    quality: float | None = 0.5,
    flags: tuple[str, ...] = (),
    tag: str = "Revenues",
    start: str = "2025-01-01",
) -> dict[str, Any]:
    value = None if combined is None else combined / (quality or 1.0)
    return {
        "symbol": f"S{cik}",
        "cik": cik,
        "fiscal_year": fy,
        "quality_score": quality,
        "value_score": value,
        "combined_score": combined,
        "f_score": 5,
        "flags": list(flags),
        "flow_fact_history": [
            {
                "fiscal_year": fy,
                "facts": {
                    "revenue": {
                        "tag": tag,
                        "unit": "USD",
                        "row": {"start": start, "end": "2025-12-31"},
                    }
                },
            }
        ],
    }


def test_counts_score_changes_and_newly_scored_rows() -> None:
    pre = [_row(1, 0.4), _row(2, None), _row(3, 0.2)]
    post = [_row(1, 0.3), _row(2, 0.1), _row(3, 0.2), _row(4, 0.5)]
    out = diff.diff_pools(pre, post)
    assert out["rows"] == (3, 4)
    assert out["new_ciks"] == 1
    assert out["combined_score"] == {"changed": 2, "newly_none": 0, "newly_scored": 1}
    assert out["combined_scored"] == (2, 4)


def test_top_quintile_turnover() -> None:
    pre = [_row(i, i / 100) for i in range(1, 11)]
    post = [_row(i, (11 - i) / 100) for i in range(1, 11)]
    out = diff.diff_pools(pre, post)
    assert out["top_quintile"]["overlap"] == 0
    assert out["top_quintile"]["left"] == ["S10", "S9"]


def test_flags_tags_fiscal_years_and_spans() -> None:
    pre = [
        _row(1, 0.4, fy=2023, flags=("stale_latest_fiscal_year",)),
        _row(2, 0.3, start="2025-10-01"),
    ]
    post = [_row(1, 0.4, fy=2025, tag="Other"), _row(2, 0.3)]
    out = diff.diff_pools(pre, post)
    assert out["flags"]["stale_latest_fiscal_year"] == (1, 0)
    assert out["revenue_tag_switched"] == 1
    assert out["fiscal_year"] == {"up": 1, "down": 0}
    assert out["out_of_band_spans"] == (1, 0)
    assert out["unchanged_rows"] == 0


def test_identical_pools_report_no_change() -> None:
    pool = [_row(1, 0.4), _row(2, None)]
    out = diff.diff_pools(pool, pool)
    assert out["unchanged_rows"] == 2
    assert out["combined_score"] == {"changed": 0, "newly_none": 0, "newly_scored": 0}
    assert out["top_quintile"]["overlap"] == out["top_quintile"]["size"][0]
