"""Write every class's steps from ADR-474 to ADR-478's committed tables (ADR-479).

From backend/: ``PYTHONPATH=.:../docs/evidence/ADR-476:../docs/evidence/ADR-474 uv run python
../docs/evidence/ADR-479/build_returns.py``

Writes returns.csv.gz and summary.json beside this file. It reports counts and flags, never a return
statistic: no study is registered yet.
"""

import csv
import gzip
import io
import json
import pathlib
from collections import Counter, defaultdict
from fractions import Fraction

from build_separations import load_marks

from app.data.total_returns import Ending, class_steps

HERE = pathlib.Path(__file__).resolve().parent
EVIDENCE = HERE.parent
LAST_MONTH = "2026-06"


def load_json(path: str) -> dict:  # type: ignore[type-arg]
    data: dict = json.loads((EVIDENCE / path).read_text())  # type: ignore[type-arg]
    return data


def main() -> None:
    marks = load_marks()
    splits_found = load_json("ADR-475/splits.json")
    splits: dict[str, dict[str, float]] = defaultdict(dict)
    for e in splits_found["accepted"]:
        splits[e["class_key"]][e["by"]] = float(e["ratio"])
    for e in load_json("ADR-475/reviewed.json")["splits"]:
        splits[e["class_key"]][e["by"]] = float(Fraction(e["ratio"]))
    unconfirmed: dict[str, set[str]] = defaultdict(set)
    for e in splits_found["review"]:
        if e["by"] not in splits[e["class_key"]]:
            unconfirmed[e["class_key"]].add(e["by"])
    large: dict[str, set[str]] = defaultdict(set)
    for key, _, by, _ in splits_found["large_moves_without_a_ratio"]:
        large[key].add(by)

    separations: dict[str, dict[str, float | None]] = defaultdict(dict)
    for e in load_json("ADR-476/separations.json")["separations"]:
        found = separations[e["class_key"]]
        value = e["value_per_old_share"]
        before = found.get(e["by"], 0.0)
        found[e["by"]] = None if value is None or before is None else before + value

    quarters: dict[str, dict[str, float]] = defaultdict(dict)
    review: dict[str, set[str]] = defaultdict(set)
    with gzip.open(EVIDENCE / "ADR-477/dividends.csv.gz", "rt") as handle:
        for row in csv.DictReader(handle):
            if row["status"] == "used":
                quarters[row["class_key"]][row["quarter_end"]] = float(row["dividend"])
            else:
                review[row["class_key"]].add(row["quarter_end"])

    terminals = load_json("ADR-478/values.json")
    endings = {
        v["class_key"]: Ending(
            v["month"],
            v["value"],
            v["status"] == "lower bound",
            v["months_after_effective"],
        )
        for v in terminals["values"]
    }
    pending = {p["class_key"] for p in load_json("ADR-478/terminals.json")["pending"]}

    header = [
        "class_key",
        "after",
        "by",
        "months",
        "gross",
        "split",
        "separation",
        "dividends",
        "ending",
        "flags",
    ]
    rows: list[list[object]] = []
    flags, kinds = Counter(), Counter()
    for key in sorted(marks):
        steps = class_steps(
            key,
            marks[key],
            splits[key],
            unconfirmed[key],
            separations[key],
            quarters[key],
            review[key],
            large[key],
            endings.get(key),
        )
        last = max(marks[key])
        if key in endings:
            kinds["ends with an ADR-478 value"] += 1
        elif key in pending:
            kinds["ends in ADR-478's pending list"] += 1
        elif last < LAST_MONTH and last.endswith("-06"):
            kinds["last mark at an earlier June: left the index"] += 1
        elif last < LAST_MONTH:
            kinds["last mark before 2026-06, not a June, no ADR-478 entry"] += 1
        else:
            kinds["marked at 2026-06"] += 1
        for s in steps:
            flags.update(s.flags)
            flags["steps"] += 1
            flags["computed" if s.gross is not None else "not computed"] += 1
            # Blank split, separation or dividends means 1, 0 and 0; a blank gross is flagged.
            rows.append(
                [
                    s.class_key,
                    s.after,
                    s.by,
                    s.months,
                    "" if s.gross is None else f"{s.gross:.8f}",
                    "" if s.split == 1 else f"{s.split:g}",
                    f"{s.separation:.4f}" if s.separation else "",
                    f"{s.dividends:.6f}" if s.dividends else "",
                    int(s.ending),
                    ";".join(s.flags),
                ]
            )
    # Two files, as ADR-474's marks, to stay under the repository's large-file limit.
    for name, keep in [("2011-2018", "2018-12"), ("2019-2026", "9999-12")]:
        first = "2019-01" if name == "2019-2026" else ""
        buffer = io.StringIO()
        out = csv.writer(buffer, lineterminator="\n")
        out.writerow(header)
        out.writerows(r for r in rows if first <= str(r[2]) <= keep)
        (HERE / f"returns-{name}.csv.gz").write_bytes(
            gzip.compress(buffer.getvalue().encode(), compresslevel=9, mtime=0)
        )
    summary = {
        "adr": "ADR-479",
        "classes": len(marks),
        "class_ends": dict(sorted(kinds.items())),
        "steps": dict(sorted(flags.items())),
    }
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
