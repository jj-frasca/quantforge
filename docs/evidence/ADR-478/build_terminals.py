"""Value what holders received for every class in terminals.json (ADR-478).

From backend/: ``PYTHONPATH=.:../docs/evidence/ADR-476 uv run python
../docs/evidence/ADR-478/build_terminals.py``

Writes values.json beside this file. It reads ADR-474's marks and aliases only.
"""

import json
import pathlib
from collections import Counter
from datetime import date
from fractions import Fraction

from build_separations import load_marks

from app.data.fund_mark_panel import Alias
from app.data.fund_schedules import normalise_issuer
from app.data.terminal_values import Leg, Terminal, terminal_value

HERE = pathlib.Path(__file__).resolve().parent
ADR474 = HERE.parent / "ADR-474"
# A value this far below the last mark needs a reason; deals usually pay a premium.
FAR_BELOW = 0.7


def leg(share: dict[str, str]) -> Leg:
    issuer, letter = normalise_issuer(share["receive"])
    # ``less``: the part of each old share exchanged earlier, before this ratio (21st Century Fox).
    ratio = Fraction(share["ratio"]) * (1 - Fraction(share.get("less", "0")))
    return Leg(issuer, ratio, share.get("class", letter))


def months_apart(first: str, last: str) -> int:
    return (int(last[:4]) - int(first[:4])) * 12 + int(last[5:]) - int(first[5:])


def main() -> None:
    marks = load_marks()
    aliases = [
        Alias(**a) for a in json.loads((ADR474 / "aliases.json").read_text())["aliases"]
    ]
    table = json.loads((HERE / "terminals.json").read_text())
    out, status = [], Counter()
    for entry in table["terminals"]:
        terminal = Terminal(
            entry["class_key"],
            date.fromisoformat(entry["effective_by"]),
            Fraction(entry["cash"]),
            tuple(leg(s) for s in entry["shares"]),
            entry.get("contingent", ""),
        )
        value = terminal_value(terminal, aliases, marks)
        path = marks[entry["class_key"]]
        last = max(m for m in path if m <= value.month)
        share = None if value.amount is None else round(value.amount / path[last], 4)
        kind = (
            "unpriced"
            if share is None
            else "far below"
            if share < FAR_BELOW
            else "lower bound"
            if value.lower_bound
            else "valued"
        )
        status[kind] += 1
        out.append(
            {
                "class_key": entry["class_key"],
                "effective": entry["effective_by"],
                "date_basis": entry["date_basis"],
                "months_after_effective": months_apart(
                    entry["effective_by"][:7], value.month
                ),
                "last_mark": last,
                "last_price": path[last],
                "month": value.month,
                "status": kind,
                "value": None if value.amount is None else round(value.amount, 4),
                "value_over_last_price": share,
                "unpriced": list(value.unpriced),
                "contingent": entry.get("contingent", ""),
            }
        )
    summary = {
        "adr": "ADR-478",
        "entries": len(out),
        "status": dict(sorted(status.items())),
        "pending": len(table["pending"]),
    }
    text = {**summary, "values": out}
    (HERE / "values.json").write_text(json.dumps(text, indent=1) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
