"""What the one-time looks say together. Reads saved results only, computes no return.

Usage: python -I docs/evidence/FINDING-566/together.py docs/evidence
"""

import json
import re
import statistics
import sys
from pathlib import Path

# Second looks at an idea that another file already holds.
FOLLOW_UPS = {"FINDING-526", "FINDING-528", "FINDING-540"}


def looks(node: object, name: str = "") -> list[tuple[str, dict[str, float]]]:
    if not isinstance(node, dict):
        return []
    if "first_half_vs_market" in node and "second_half_vs_market" in node:
        return [(name, node)]
    return [found for key, value in node.items() for found in looks(value, key)]


def ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=values.__getitem__)
    placed = [0.0] * len(values)
    for place, index in enumerate(order):
        placed[index] = float(place)
    return placed


def main(folder: Path) -> None:
    rows = []
    for path in sorted(folder.glob("FINDING-*/result.json")):
        if path.parent.name in FOLLOW_UPS:
            continue
        for name, found in looks(json.loads(path.read_text())):
            middle = re.match(r"\d{4}", str(found.get("middle", "")))
            rows.append(
                (path.parent.name, name, found, int(middle.group()) if middle else None)
            )
    halves = [
        (f["first_half_vs_market"], f["second_half_vs_market"]) for *_, f, _ in rows
    ]
    first, second = ([100.0 * pair[side] for pair in halves] for side in (0, 1))
    print(f"{len(rows)} ideas")
    for label, values in (("first half", first), ("second half", second)):
        better = sum(value > 0.0 for value in values)
        print(f"{label}: middle {statistics.median(values):+.2f}, above zero {better}")
    for label, keep in (("gained", True), ("lost", False)):
        later = [b for a, b in zip(first, second, strict=True) if (a > 0.0) is keep]
        won = sum(value > 0.0 for value in later)
        print(
            f"{label} first: {len(later)}, then above zero {won}, middle {statistics.median(later):+.2f}"
        )
    print(
        f"rank correlation {statistics.correlation(ranks(first), ranks(second)):+.2f}"
    )
    top = sorted(zip(first, second, strict=True), reverse=True)[: len(rows) // 4]
    print(
        f"best quarter first: {statistics.median(a for a, _ in top):+.2f}, "
        f"then {statistics.median(b for _, b in top):+.2f}"
    )
    for key in ("p_vs_market", "p_sharpe"):
        known = [f[key] for *_, f, _ in rows if key in f]
        low = sum(value <= 0.05 for value in known)
        print(
            f"{key}: {len(known)}, at or below 0.05 {low}, middle {statistics.median(known):.2f}"
        )
    print(
        "supported", [(finding, name) for finding, name, f, _ in rows if f["supported"]]
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
