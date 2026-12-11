"""Rebuild membership-2011-2026.json (ADR-455 §6, ADR-456 cutoff, ADR-459 parsing) from the pins.

From backend/: ``PYTHONPATH=. uv run python ../docs/evidence/ADR-454/build_membership.py <dir>``
where <dir> holds ``w<year>.txt``, each the raw page of that year's pinned revision
(``https://en.wikipedia.org/w/index.php?oldid=<revid>&action=raw``). Each page is refused
unless its SHA-256 matches the pin. Membership only: no price or fundamental is read.
"""

import json
import pathlib
import sys

from app.research.cross_sectional.wikipedia_membership import (
    apply_overrides,
    read_pinned,
    resolve_ciks,
)

EVIDENCE = pathlib.Path(__file__).resolve().parent
DIAGNOSTIC_FIELDS = (
    "symbol",
    "token",
    "venue",
    "link_cik",
    "cell_cik",
    "cik",
    "problem",
    "override",
)


def main(pages: pathlib.Path) -> None:
    pins = {
        r["year"]: r
        for r in json.loads((EVIDENCE / "wikipedia-revisions.json").read_text())
    }
    cik_map = json.loads((EVIDENCE / "cik-map-2011-2013.json").read_text())["map"]
    hand = {t: v["cik"] for t, v in cik_map.items() if v.get("cik")}
    overrides = json.loads((EVIDENCE / "membership-overrides.json").read_text())[
        "overrides"
    ]
    snap = {
        y: apply_overrides(
            read_pinned((pages / f"w{y}.txt").read_bytes(), pins[y]["sha256"]),
            revid=pins[y]["revid"],
            overrides=[o for o in overrides if o["year"] == y],
        )
        for y in pins
    }
    years = {}
    for y in sorted(snap):
        resolved = resolve_ciks(snap[y], snap[2014], hand if y <= 2013 else {})
        rows = [[r["symbol"], *resolved[str(r["symbol"])]] for r in snap[y]]
        years[str(y)] = {
            "revid": pins[y]["revid"],
            "sha256": pins[y]["sha256"],
            "n": len(rows),
            "unresolved": [s for s, cik, _ in rows if cik is None],
            "rows": rows,
            "diagnostics": [
                {k: r.get(k) for k in DIAGNOSTIC_FIELDS}
                for r in snap[y]
                if r["problem"]
                or r.get("override")
                or r["venue"] not in ("NyseSymbol", "NasdaqSymbol")
                or (r["link_cik"] and r["cell_cik"] and r["link_cik"] != r["cell_cik"])
            ],
        }
    out = {
        "adr": "ADR-455 section 6 (with ADR-456 cutoff and ADR-459 parsing)",
        "built_by": "docs/evidence/ADR-454/build_membership.py",
        "years": years,
    }
    (EVIDENCE / "membership-2011-2026.json").write_text(
        json.dumps(out, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
