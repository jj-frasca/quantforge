"""Build a company dossier's computed files (ADR-489). Public filings only; no order, no signal.

From backend/, with saved SEC companyfacts and submissions responses:
    PYTHONPATH=. uv run python scripts/company_dossier.py facts <companyfacts.json> <submissions.json> <dossier dir> TAG...
    PYTHONPATH=. uv run python scripts/company_dossier.py margins <companyfacts.json> <dossier dir> [YEAR_END=ONE_OFF_DOLLARS]...
    PYTHONPATH=. uv run python scripts/company_dossier.py check <companyfacts.json> <submissions.json> <dossier dir>/inputs.json
    PYTHONPATH=. uv run python scripts/company_dossier.py evaluate <dossier dir>/inputs.json
    PYTHONPATH=. uv run python scripts/company_dossier.py preview <dossier dir>/inputs.json
    PYTHONPATH=. uv run python scripts/company_dossier.py net <dossier dir>/inputs.json ENTRY_BPS EXIT_BPS
    PYTHONPATH=. uv run python scripts/company_dossier.py ledger <dossier dir>/inputs.json
    PYTHONPATH=. uv run python scripts/company_dossier.py capital [--show-defaults] <companyfacts.json>
    PYTHONPATH=. uv run python scripts/company_dossier.py capital-amortization <companyfacts.json>
    PYTHONPATH=. uv run python scripts/company_dossier.py shortlist ../docs/equity
Evaluate creates result.json (inputs-x.json gives result-x.json) or accepts an exact replay.
Preview prints the computation without writing a result (ADR-490).
Margins saves the company's own margin history, which the shortlist uses (ADR-496).
Check prints tax, debt and leadership prompts plus Item 2.02 results candidates filed after
the latest known period end through the price date. Inspect the exhibits and acceptance times
separately. It writes nothing. Inputs must be in millions (FINDING-417 to FINDING-419, FINDING-495).
Capital-amortization prints selected USD filings, conflicts and flow coverage (ADR-522).
Capital prints each year's profit and capital, and the return on money added since (FINDING-420).
With --show-defaults, stderr lists missing debt and amortization and flags unused
commercial paper and short borrowings for reconciliation (FINDING-471).
Ledger checks the page's ledger.json, an itemised list of cash, debt and claims, against the
inputs (ADR-512). For a fixed drawn facility, commitment_fee reports the average
annual unused fee separately and includes it before tax (ADR-524). No files are written.
Shortlist rebuilds SHORTLIST.md and companies.json from every published result (ADR-495, ADR-593).
"""

import json
import os
import stat
import sys
import tempfile
from datetime import date
from pathlib import Path
from typing import Any

from app.research.equity.capital_amortization import amortization_audit
from app.research.equity.capital_returns import capital_inputs, current_debt_notes, gaps, new_money
from app.research.equity.cash_ledger import Ledger, reconcile
from app.research.equity.facts import annual_series, latest_period_end, trailing_year
from app.research.equity.margin_history import (
    five_year_average,
    latest_full_year,
    owner_margins,
)
from app.research.equity.page_checks import report as page_report
from app.research.equity.scenario import DossierInputs, evaluate
from app.research.equity.shortlist import companies, read_entries, render
from app.research.equity.trading_costs import net_preview


def _write(path: Path, content: object) -> None:
    path.write_text(json.dumps(content, indent=1) + "\n")


def _same_company(source: str, filing_list: str) -> tuple[dict[str, Any], dict[str, Any]]:
    facts: dict[str, Any] = json.loads(Path(source).read_text())
    submissions: dict[str, Any] = json.loads(Path(filing_list).read_text())
    if int(facts["cik"]) != int(submissions["cik"]):
        raise SystemExit("The two files describe different companies")
    return facts, submissions


def _figure(facts: dict[str, Any], tag: str, latest_end: date) -> dict[str, object]:
    figure: dict[str, object] = {
        "annual": {end: row._asdict() for end, row in annual_series(facts, tag).items()}
    }
    try:
        return {**figure, "trailing_year": trailing_year(facts, tag, latest_end)}
    except ValueError as exc:
        return {**figure, "trailing_year": None, "trailing_year_refused": str(exc)}


def _publish_result(path: Path, payload: bytes) -> None:
    """Link complete bytes once. Never replace a saved scenario on replay."""
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.") as temp:
        temp.write(payload)
        temp.flush()
        try:
            os.link(temp.name, path)
        except FileExistsError:
            if path.is_file() and not path.is_symlink():
                fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                with os.fdopen(fd, "rb") as saved:
                    if stat.S_ISREG(os.fstat(fd).st_mode) and saved.read() == payload:
                        return
            raise SystemExit(
                f"Refusing to replace {path}. Use preview for a read-only comparison."
            ) from None


def main(argv: list[str]) -> None:
    match argv:
        case ["facts", source, filing_list, folder, *tags] if tags:
            facts, submissions = _same_company(source, filing_list)
            latest_end = latest_period_end(submissions)
            _write(
                Path(folder) / "facts.json",
                {
                    "entity": facts["entityName"],
                    "cik": facts["cik"],
                    "period_end": latest_end.isoformat(),
                    "figures": {tag: _figure(facts, tag, latest_end) for tag in tags},
                },
            )
        case ["margins", source, folder, *receipts]:
            facts = json.loads(Path(source).read_text())
            one_off = {end: float(amount) for end, amount in (r.split("=") for r in receipts)}
            annual = owner_margins(facts, one_off)
            saved: dict[str, object] = {"cik": facts["cik"], "annual": annual}
            if one_off:
                saved["one_off_receipts"] = one_off
            try:
                saved["five_year_average"] = five_year_average(annual, latest_full_year(facts))
            except ValueError as exc:
                saved |= {"five_year_average": None, "refused": str(exc)}
            _write(Path(folder) / "margins.json", saved)
        case ["check", source, filing_list, inputs_file]:
            facts, submissions = _same_company(source, filing_list)
            inputs = DossierInputs.model_validate_json(Path(inputs_file).read_text())
            found = page_report(facts, submissions, inputs)
            print(json.dumps(found, indent=1, allow_nan=False))
        case ["net", source, entry, sale] if Path(source).name.startswith("inputs"):
            inputs = DossierInputs.model_validate_json(Path(source).read_text())
            try:
                entry_bps, exit_bps = float(entry), float(sale)
            except ValueError as exc:
                raise SystemExit("Expected entry and exit basis points in [0, 10000)") from exc
            try:
                report = net_preview(inputs, entry_bps, exit_bps)
                print(json.dumps(report, indent=1, allow_nan=False))
            except ValueError as exc:
                raise SystemExit(str(exc)) from exc
        case ["evaluate" | "preview" as action, source] if Path(source).name.startswith("inputs"):
            path = Path(source)
            inputs = DossierInputs.model_validate_json(path.read_text())
            rows = {name: row.model_dump() for name, row in evaluate(inputs).items()}
            output = json.dumps(rows, indent=1) + "\n"
            if action == "evaluate":
                _publish_result(
                    path.with_name(path.name.replace("inputs", "result")), output.encode()
                )
            sys.stdout.write(output)
        case ["ledger", source] if Path(source).name.startswith("inputs"):
            path = Path(source)
            inputs = DossierInputs.model_validate_json(path.read_text())
            try:
                ledger = Ledger.model_validate_json(path.with_name("ledger.json").read_text())
                print(json.dumps(reconcile(ledger, inputs), indent=1, allow_nan=False))
            except ValueError as exc:
                raise SystemExit(str(exc)) from exc
        case ["capital-amortization", source]:
            print(
                json.dumps(
                    amortization_audit(json.loads(Path(source).read_text())),
                    indent=1,
                    allow_nan=False,
                )
            )
        case ["capital", source] | ["capital", "--show-defaults", source]:
            facts = json.loads(Path(source).read_text())
            selected = capital_inputs(facts)
            years = selected.years
            if len(argv) == 3:
                debt_notes = current_debt_notes(facts, years)
                for end in years:
                    if end in selected.missing_debt:
                        print(
                            f"{end}: debt defaulted to zero (no recognized USD balance)",
                            file=sys.stderr,
                        )
                    for note in debt_notes.get(end, []):
                        print(f"{end}: {note}", file=sys.stderr)
                    if end in selected.missing_amortization:
                        print(
                            f"{end}: amortization defaulted to zero (no eligible annual USD fact)",
                            file=sys.stderr,
                        )
            *starts, last = years
            table = {
                "entity": facts["entityName"],
                "cik": facts["cik"],
                "gaps": gaps(years),
                "years": {end: year.model_dump() for end, year in years.items()},
                "since": {end: new_money(years, end, last)._asdict() for end in starts},
            }
            print(json.dumps(table, indent=1, allow_nan=False))
        case ["shortlist", folder]:
            root = Path(folder)
            entries = read_entries(root)
            (root / "SHORTLIST.md").write_text(render(entries))
            (root / "companies.json").write_text(
                companies(entries).model_dump_json(indent=1) + "\n"
            )
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
