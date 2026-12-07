"""FINDING-357 runner: are EDGAR EPS facts restated for splits effective before filing?

Run from backend/: PYTHONPATH=. uv run python ../docs/evidence/FINDING-357/runner.py
Writes result.json beside this file. See contract.md for the frozen protocol.
"""

import hashlib
import json
import subprocess
import sys
import time
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import yfinance as yf

from app.data.sources.edgar import SecEdgarFundamentalsSource

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "FINDING-356" / "result.json"
USER_AGENT = "QuantForge-research-bot"
COMPANY_FACTS = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"


def sample() -> list[str]:
    rows = json.loads(SOURCE.read_text())["rows"]
    return [r["symbol"] for r in rows if r["n_splits"] > 0]


def eps_rows(facts: dict[str, Any]) -> list[dict[str, Any]]:
    gaap = facts.get("facts", {}).get("us-gaap", {})
    for tag in ("EarningsPerShareDiluted", "EarningsPerShareBasic"):
        rows = gaap.get(tag, {}).get("units", {}).get("USD/shares", [])
        rows = [
            r
            for r in rows
            if str(r.get("form", "")).startswith("10-K")
            and r.get("start")
            and r.get("end")
            and 300
            <= (date.fromisoformat(r["end"]) - date.fromisoformat(r["start"])).days
            <= 400
        ]
        if rows:
            return rows
    return []


def splits(symbol: str, since: date) -> list[tuple[date, float]]:
    frame = yf.Ticker(symbol).history(
        start=since.isoformat(),
        end=datetime.now(UTC).date().isoformat(),
        auto_adjust=False,
        actions=True,
    )
    out = []
    for ts, ratio in zip(frame.index, frame["Stock Splits"], strict=True):
        if float(ratio) > 0:
            out.append((ts.tz_convert("UTC").date(), float(ratio)))
    return out


def classify(bv: float, av: float, r: float) -> str:
    # Rounding-aware: EPS is reported to the cent, so allow half a cent on each side.
    restated = abs(bv - r * av) <= 0.005 * (1 + r) + 0.01 * abs(bv)
    unrestated = abs(bv - av) <= 0.01 + 0.01 * abs(bv)
    if restated and unrestated:
        return "ambiguous"
    if restated:
        return "restated"
    if unrestated:
        return "unrestated"
    return "other"


def pairs_for(
    rows: list[dict[str, Any]], ex: date, all_splits: list[tuple[date, float]]
) -> list[dict[str, Any]]:
    periods: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in rows:
        periods.setdefault((row["start"], row["end"]), []).append(row)
    out = []
    for (start, end), group in sorted(periods.items()):
        if date.fromisoformat(end) >= ex:
            continue
        before = [g for g in group if date.fromisoformat(g["filed"]) < ex]
        after = [g for g in group if date.fromisoformat(g["filed"]) >= ex]
        if not before or not after:
            continue
        b = max(before, key=lambda g: g["filed"])
        a = min(after, key=lambda g: g["filed"])
        bv, av = float(b["val"]), float(a["val"])
        if abs(av) < 0.05 or bv == 0 or av == 0 or (bv > 0) != (av > 0):
            continue
        q = bv / av
        expected = 1.0
        n_between = 0
        for e, ratio in all_splits:
            if date.fromisoformat(b["filed"]) < e <= date.fromisoformat(a["filed"]):
                expected *= ratio
                n_between += 1
        out.append(
            {
                "start": start,
                "end": end,
                "before": {"filed": b["filed"], "accn": b["accn"], "val": bv},
                "after": {"filed": a["filed"], "accn": a["accn"], "val": av},
                "q": q,
                "expected_ratio": expected,
                "n_splits_between": n_between,
                "after_filed_minus_ex_days": (date.fromisoformat(a["filed"]) - ex).days,
                "class": classify(bv, av, expected),
            }
        )
    return out


def main() -> None:
    symbols = sample()
    edgar = SecEdgarFundamentalsSource(user_agent=USER_AGENT)
    edgar.all_tickers()
    results: list[dict[str, Any]] = []
    failures: list[dict[str, str]] = []
    for symbol in symbols:
        try:
            cik = edgar._cik_for(symbol)
            facts = edgar._fetch_json(COMPANY_FACTS.format(cik=cik))
            rows = eps_rows(facts)
            if not rows:
                raise ValueError("no 10-K EPS rows")
            since = min(date.fromisoformat(r["end"]) for r in rows)
            events = splits(symbol, since)
            for ex, r in events:
                if abs(r - 1) <= 0.1:
                    continue
                results.append(
                    {
                        "symbol": symbol,
                        "ex": ex.isoformat(),
                        "ratio": r,
                        "pairs": pairs_for(rows, ex, events),
                    }
                )
        except Exception as exc:  # every failure is recorded, never retried
            failures.append(
                {"symbol": symbol, "error": f"{type(exc).__name__}: {exc}"[:200]}
            )
        time.sleep(0.2)
        print(symbol, file=sys.stderr)
    unique = {
        (s["symbol"], p["start"], p["end"], p["before"]["accn"], p["after"]["accn"]): p[
            "class"
        ]
        for s in results
        for p in s["pairs"]
    }
    pair_counts = Counter(unique.values())
    split_counts: Counter[str] = Counter()
    for s in results:
        if not s["pairs"]:
            split_counts["no_evaluable_pair"] += 1
            continue
        ranked = Counter(p["class"] for p in s["pairs"]).most_common()
        tied = len(ranked) > 1 and ranked[0][1] == ranked[1][1]
        split_counts["mixed" if tied else ranked[0][0]] += 1
    n = sum(pair_counts.values())
    n_splits = sum(v for k, v in split_counts.items() if k != "no_evaluable_pair")
    summary: dict[str, Any] = {
        "evaluable_pairs": n,
        "evaluable_splits": n_splits,
        "pair_counts": dict(pair_counts),
        "split_counts": dict(split_counts),
        "frac_restated": pair_counts["restated"] / n if n else None,
        "frac_unrestated": pair_counts["unrestated"] / n if n else None,
        "split_frac_restated": split_counts["restated"] / n_splits
        if n_splits
        else None,
        "non_restated_pairs": [
            {"symbol": s["symbol"], "ex": s["ex"], **p}
            for s in results
            for p in s["pairs"]
            if p["class"] != "restated"
        ],
    }
    if n < 20 or n_splits < 10:
        summary["verdict"] = "INCONCLUSIVE"
    elif (
        summary["frac_restated"] >= 0.8
        and summary["frac_unrestated"] <= 0.1
        and summary["split_frac_restated"] >= 0.8
    ):
        summary["verdict"] = "SUPPORTED"
    else:
        summary["verdict"] = "NOT_SUPPORTED"
    result = {
        "run_at": datetime.now(UTC).isoformat(),
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "repo_head": subprocess.run(
            ["git", "-C", str(HERE), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip(),
        "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "sample": symbols,
        "failures": failures,
        "summary": summary,
        "splits": results,
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=1) + "\n")
    print(
        json.dumps(
            {k: v for k, v in summary.items() if k != "non_restated_pairs"}, indent=1
        )
    )


if __name__ == "__main__":
    main()
