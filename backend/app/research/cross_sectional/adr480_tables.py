"""Readers for the committed tables ADR-480 assembles from (ADR-455, ADR-474, ADR-478, ADR-479).

They read no fundamentals. A blank split, separation or dividend in ADR-479's CSV means 1, 0 or 0,
except that a step flagged ``separation unpriced`` has no separation value.
"""

import csv
import gzip
import json
from collections.abc import Sequence
from pathlib import Path

from app.data.total_returns import Step


def _rows(paths: Sequence[Path]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for path in paths:
        with gzip.open(path, "rt", newline="") as handle:
            out.extend(csv.DictReader(handle))
    return out


def read_steps(paths: Sequence[Path]) -> dict[str, list[Step]]:
    steps: dict[str, list[Step]] = {}
    for r in _rows(paths):
        flags = tuple(r["flags"].split(";")) if r["flags"] else ()
        separation = None if "separation unpriced" in flags else float(r["separation"] or 0.0)
        step = Step(
            r["class_key"],
            r["after"],
            r["by"],
            int(r["months"]),
            float(r["gross"]) if r["gross"] else None,
            float(r["split"] or 1.0),
            separation,
            float(r["dividends"] or 0.0),
            r["ending"] == "1",
            flags,
        )
        path = steps.setdefault(step.class_key, [])
        if path and path[-1].by != step.after:
            raise ValueError(
                f"{step.class_key}: step from {step.after} does not follow {path[-1].by}"
            )
        path.append(step)
    return steps


def read_june_families(paths: Sequence[Path]) -> dict[tuple[str, str], int]:
    return {
        (r["class_key"], r["month"]): len(r["families"].split("+"))
        for r in _rows(paths)
        if r["month"].endswith("-06")
    }


def read_acquired(path: Path) -> frozenset[str]:
    pending = json.loads(path.read_text())["pending"]
    missing = [p["class_key"] for p in pending if "kind" not in p]
    if missing:
        raise ValueError(f"pending entries without a kind: {missing}")
    return frozenset(p["class_key"] for p in pending if p["kind"] == "acquired")


def read_membership(path: Path) -> dict[int, list[tuple[str, str | None]]]:
    years = json.loads(path.read_text())["years"]
    return {
        int(year): [(str(row[0]), None if row[1] is None else str(row[1])) for row in body["rows"]]
        for year, body in years.items()
    }
