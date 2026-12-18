"""Run ADR-480 once on pinned inputs (§2.10). Synthetic-tested; the freeze commit supplies the pins.

Every pinned file must match before anything is read. The result file is then claimed exclusively,
so a second call refuses without evaluating, and an input that fails assembly is recorded as
``NOT_RUN_INPUT`` rather than retried.
"""

import dataclasses
import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from app.research.cross_sectional.adr454_calendar import SessionCalendar
from app.research.cross_sectional.adr454_classes import load_class_links
from app.research.cross_sectional.adr480_assembly import build_adr480_inputs
from app.research.cross_sectional.adr480_runner import Adr480Inputs, Adr480Result, evaluate_adr480
from app.research.cross_sectional.adr480_tables import (
    read_acquired,
    read_june_families,
    read_membership,
    read_steps,
)
from app.research.cross_sectional.fsds_filings import SicRecord
from app.research.cross_sectional.preregistered_formation import AnnualFiling

_E = "docs/evidence"
MEMBERSHIP = f"{_E}/ADR-454/membership-2011-2026.json"
CLASS_LINKS = f"{_E}/ADR-454/class-links.json"
MARKS = (f"{_E}/ADR-474/marks-2011-2018.csv.gz", f"{_E}/ADR-474/marks-2019-2026.csv.gz")
STEPS = (f"{_E}/ADR-479/returns-2011-2018.csv.gz", f"{_E}/ADR-479/returns-2019-2026.csv.gz")
TERMINALS = f"{_E}/ADR-478/terminals.json"
PINNED: tuple[str, ...] = (
    MEMBERSHIP,
    CLASS_LINKS,
    *MARKS,
    f"{_E}/ADR-474/aliases.json",
    f"{_E}/ADR-475/splits.json",
    f"{_E}/ADR-475/reviewed.json",
    f"{_E}/ADR-476/separations.json",
    f"{_E}/ADR-476/distributions.json",
    f"{_E}/ADR-477/dividends.csv.gz",
    f"{_E}/ADR-477/reviewed.json",
    TERMINALS,
    f"{_E}/ADR-478/values.json",
    *STEPS,
)


def verify_pins(repo: Path, pins: Mapping[str, str]) -> None:
    if set(pins) != set(PINNED):
        raise ValueError(f"pins must name exactly the {len(PINNED)} ADR-480 inputs")
    bad = [
        path
        for path in PINNED
        if not (repo / path).is_file()
        or hashlib.sha256((repo / path).read_bytes()).hexdigest() != pins[path]
    ]
    if bad:
        raise ValueError(f"input SHA-256 mismatch: {bad}")


def run_once(
    repo: Path,
    pins: Mapping[str, str],
    out: Path,
    *,
    calendar: SessionCalendar,
    filings: list[AnnualFiling],
    sic_records: Sequence[SicRecord],
    evaluate: Callable[[Adr480Inputs], Adr480Result] = evaluate_adr480,
) -> Adr480Result:
    verify_pins(repo, pins)
    with out.open("x") as handle:
        try:
            inputs, _ = build_adr480_inputs(
                calendar=calendar,
                membership=read_membership(repo / MEMBERSHIP),
                class_links=load_class_links(repo / CLASS_LINKS),
                filings=filings,
                sic_records=sic_records,
                steps=read_steps([repo / p for p in STEPS]),
                june_families=read_june_families([repo / p for p in MARKS]),
                pending_acquisitions=read_acquired(repo / TERMINALS),
            )
        except ValueError as exc:
            result = Adr480Result(verdict="NOT_RUN_INPUT", reason=str(exc))
        else:
            result = evaluate(inputs)
        json.dump({"pins": dict(pins), "result": dataclasses.asdict(result)}, handle, indent=1)
    return result
