"""Deployment diff between two fundamentals-pool revisions (ADR-436..440 deployment records).

Usage (from backend/): PYTHONPATH=. uv run python scripts/fundamentals_pool_diff.py PRE [POST]
PRE/POST are git revisions of data/fundamentals_pool.json (POST defaults to HEAD). Prints JSON:
row counts, score changes over CIKs present in both (new CIKs counted separately), top-quintile turnover, flag counts, revenue-tag switches, fiscal-year
moves and out-of-band flow spans. Value diffs are price-confounded when either sweep ran during
market hours (RUNNING_STATE rhythm 30).
"""

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from app.data.fundamentals import _annual_duration

REPO = Path(__file__).resolve().parents[2]
_SCORES = ("quality_score", "value_score", "combined_score", "f_score")


def _changed(a: object, b: object) -> bool:
    if a is None or b is None:
        return (a is None) != (b is None)
    return abs(float(a) - float(b)) > 1e-9  # type: ignore[arg-type]


def _top_quintile(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    scored = sorted(
        (r for r in rows if r.get("combined_score") is not None),
        key=lambda r: -float(r["combined_score"]),
    )
    return scored[: len(scored) // 5]


def _latest_revenue_tag(row: dict[str, Any]) -> str | None:
    history = row.get("flow_fact_history") or []
    facts = (history[-1].get("facts") or {}) if history else {}
    fact = facts.get("revenue")
    return str(fact["tag"]) if fact else None


def _out_of_band_spans(row: dict[str, Any]) -> int:
    return sum(
        not _annual_duration(dict(fact["row"]))
        for year in row.get("flow_fact_history") or []
        for fact in (year.get("facts") or {}).values()
        if fact and fact.get("row")
    )


def diff_pools(pre: list[dict[str, Any]], post: list[dict[str, Any]]) -> dict[str, Any]:
    old = {r["cik"]: r for r in pre}
    pairs = [(old[r["cik"]], r) for r in post if r["cik"] in old]
    out: dict[str, Any] = {
        "rows": (len(pre), len(post)),
        "new_ciks": sum(r["cik"] not in old for r in post),
        "unchanged_rows": sum(o == n for o, n in pairs),
        "combined_scored": tuple(
            sum(r.get("combined_score") is not None for r in rows) for rows in (pre, post)
        ),
    }
    for key in _SCORES:
        out[key] = {
            "changed": sum(_changed(o.get(key), n.get(key)) for o, n in pairs),
            "newly_none": sum(o.get(key) is not None and n.get(key) is None for o, n in pairs),
            "newly_scored": sum(o.get(key) is None and n.get(key) is not None for o, n in pairs),
        }
    top_pre, top_post = _top_quintile(pre), _top_quintile(post)
    post_ciks = {r["cik"] for r in top_post}
    pre_ciks = {r["cik"] for r in top_pre}
    out["top_quintile"] = {
        "size": (len(top_pre), len(top_post)),
        "overlap": len(pre_ciks & post_ciks),
        "left": [r["symbol"] for r in top_pre if r["cik"] not in post_ciks],
        "entered": [r["symbol"] for r in top_post if r["cik"] not in pre_ciks],
    }
    flags_pre = Counter(f for r in pre for f in r.get("flags", []))
    flags_post = Counter(f for r in post for f in r.get("flags", []))
    out["flags"] = {f: (flags_pre[f], flags_post[f]) for f in sorted(flags_pre | flags_post)}
    out["revenue_tag_switched"] = sum(
        bool(_latest_revenue_tag(o) and _latest_revenue_tag(n))
        and _latest_revenue_tag(o) != _latest_revenue_tag(n)
        for o, n in pairs
    )
    out["fiscal_year"] = {
        "up": sum(n["fiscal_year"] > o["fiscal_year"] for o, n in pairs),
        "down": sum(n["fiscal_year"] < o["fiscal_year"] for o, n in pairs),
    }
    out["out_of_band_spans"] = (
        sum(_out_of_band_spans(r) for r in pre),
        sum(_out_of_band_spans(r) for r in post),
    )
    return out


def _load(rev: str) -> list[dict[str, Any]]:
    raw = subprocess.run(
        ["git", "-C", str(REPO), "show", f"{rev}:data/fundamentals_pool.json"],
        check=True,
        capture_output=True,
    ).stdout
    rows: list[dict[str, Any]] = json.loads(raw)
    return rows


def main() -> None:
    pre = sys.argv[1]
    post = sys.argv[2] if len(sys.argv) > 2 else "HEAD"
    result = diff_pools(_load(pre), _load(post))
    result["top_quintile"]["left"] = result["top_quintile"]["left"][:25]
    result["top_quintile"]["entered"] = result["top_quintile"]["entered"][:25]
    print(json.dumps({"pre": pre, "post": post, **result}, indent=1))


if __name__ == "__main__":
    main()
