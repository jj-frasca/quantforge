"""How long a forward test of all on-top ideas together would need. Reads saved summaries only.

Usage: python -I docs/evidence/FINDING-566/mix.py docs/evidence
"""

import json
import math
import statistics as st
import sys
from pathlib import Path

# On top of US shares or timing them; industry baskets in place of US shares are left out.
# Second looks and parts of the same rule are left out too.
FIRST = 524
LEFT_OUT = set("526 528 540 548 551 553 555 556 557 559 560 567 568 569".split())
NORMAL = st.NormalDist()


def months(start: str, end: str) -> int:
    (a, b), (c, d) = (map(int, x.split("-")) for x in (start, end))
    return 12 * (c - a) + d - b + 1


def main(folder: Path) -> None:
    rows = []
    for path in sorted(folder.glob("FINDING-5*/result.json")):
        number = path.parent.name[-3:]
        if int(number) < FIRST or number in LEFT_OUT:
            continue
        found = json.loads(path.read_text())
        found = found.get("look", found)
        if not isinstance(found, dict) or "ideas" not in found or "start" not in found:
            continue
        years = months(found["start"], found["end"]) / 12.0
        for name, idea in found["ideas"].items():
            if "p_vs_market" not in idea:
                continue
            t = NORMAL.inv_cdf(1.0 - idea["p_vs_market"])
            gain = idea["yearly_vs_market"]
            swing = abs(gain) * math.sqrt(years) / abs(t) if abs(t) > 0.05 else None
            rows.append(
                (number, name, years, gain, t, swing, idea["second_half_vs_market"])
            )
    for row in rows:
        print(*(f"{x:.4f}" if isinstance(x, float) else x for x in row))
    ratios = [t / math.sqrt(y) for _, _, y, _, t, _, _ in rows]
    late = [s / w for *_, w, s in rows if w]
    n = len(rows)
    whole, recent = st.mean(ratios), st.mean(late)
    print(
        f"{n} ideas, mean yearly ratio of gain to swings {whole:.2f}, second half {recent:.2f}"
    )
    for label, ratio in (("whole span", whole), ("second half", recent)):
        for alike in (0.0, 0.05, 0.1, 0.2):
            joint = ratio * math.sqrt(n / (1.0 + (n - 1) * alike))
            two, more = 4.0 / joint**2, 12.25 / joint**2
            print(
                f"{label}, correlation {alike:.2f}: {joint:.2f}, years {two:.0f}, {more:.0f}"
            )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
