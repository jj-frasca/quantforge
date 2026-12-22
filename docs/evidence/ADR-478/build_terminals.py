"""Value what holders received for every class in terminals.json (ADR-478).

From backend/: ``PYTHONPATH=.:../docs/evidence/ADR-476:../docs/evidence/ADR-474 uv run python
../docs/evidence/ADR-478/build_terminals.py <dir>`` where ``<dir>`` holds ADR-474's filings.

Writes values.json beside this file. It reads ADR-474's marks, aliases and filings only.
"""

import json
import pathlib
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from fractions import Fraction

from build_panel import read_filing
from build_separations import load_marks

from app.data.fund_mark_panel import Alias, Observation, bound_observations
from app.data.fund_schedules import normalise_issuer
from app.data.terminal_values import (
    Leg,
    Terminal,
    outside_price,
    outside_window,
    receiving_class,
    terminal_value,
)

HERE = pathlib.Path(__file__).resolve().parent
ADR474 = HERE.parent / "ADR-474"
# A value this far below the last mark needs a reason; deals usually pay a premium.
FAR_BELOW = 0.7


def leg(share: dict[str, str]) -> Leg:
    issuer, letter = normalise_issuer(share["receive"])
    # ``less``: the part of each old share exchanged earlier, before this ratio (21st Century Fox).
    ratio = Fraction(share["ratio"]) * (1 - Fraction(share.get("less", "0")))
    return Leg(
        issuer,
        ratio,
        share.get("class", letter),
        tuple(share.get("aliases", ())),
        bool(share.get("depositary", False)),
    )


def outside_prices(
    corpus: pathlib.Path, wanted: dict[Leg, set[str]]
) -> dict[Leg, dict[str, float]]:
    """Fund-row prices for each leg in the months the panel does not mark it (revision 2)."""
    months = set().union(*wanted.values())
    observed: dict[str, list[Observation]] = defaultdict(list)
    with ProcessPoolExecutor() as pool:
        for month, _, rows in pool.map(
            read_filing, sorted(corpus.iterdir()), chunksize=4
        ):
            if month in months:
                observed[month] += rows
    bound = {month: bound_observations(rows) for month, rows in observed.items()}
    found: dict[Leg, dict[str, float]] = defaultdict(dict)
    for share, needed in wanted.items():
        for month in needed:
            price = outside_price(bound.get(month, []), share)
            if price is not None:
                found[share][month] = price
    return found


def months_apart(first: str, last: str) -> int:
    return (int(last[:4]) - int(first[:4])) * 12 + int(last[5:]) - int(first[5:])


def main(corpus: pathlib.Path) -> None:
    marks = load_marks()
    aliases = [
        Alias(**a) for a in json.loads((ADR474 / "aliases.json").read_text())["aliases"]
    ]
    table = json.loads((HERE / "terminals.json").read_text())
    terminals = [
        Terminal(
            entry["class_key"],
            date.fromisoformat(entry["effective_by"]),
            Fraction(entry["cash"]),
            tuple(leg(s) for s in entry["shares"]),
            entry.get("contingent", ""),
        )
        for entry in table["terminals"]
    ]
    wanted: dict[Leg, set[str]] = defaultdict(set)
    for terminal in terminals:
        window = outside_window(terminal.effective)
        for share in terminal.legs:
            key = receiving_class(share.issuer, window[0], aliases, share.share_class)
            wanted[share] |= {m for m in window if m not in marks.get(key or "", {})}
    outside = outside_prices(corpus, {k: v for k, v in wanted.items() if v})
    out, status = [], Counter()
    for entry, terminal in zip(table["terminals"], terminals, strict=True):
        value = terminal_value(terminal, aliases, marks, outside)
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
                "priced_from_fund_rows": list(value.outside),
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
    main(pathlib.Path(sys.argv[1]))
