"""Build a company dossier's computed files (ADR-489). Public filings only; no order, no signal.

From backend/, with a saved SEC companyfacts response:
    PYTHONPATH=. uv run python scripts/company_dossier.py facts <companyfacts.json> <dossier dir> TAG...
    PYTHONPATH=. uv run python scripts/company_dossier.py evaluate <dossier dir>/inputs.json
The result is written beside the inputs, as result.json (inputs-x.json gives result-x.json).
"""

import json
import sys
from pathlib import Path

from app.research.equity.facts import annual_series, trailing_year
from app.research.equity.scenario import DossierInputs, evaluate


def _write(path: Path, content: object) -> None:
    path.write_text(json.dumps(content, indent=1) + "\n")


def main(argv: list[str]) -> None:
    match argv:
        case ["facts", source, folder, *tags] if tags:
            facts = json.loads(Path(source).read_text())
            table = {
                tag: {
                    "annual": {k: v._asdict() for k, v in annual_series(facts, tag).items()},
                    "trailing_year": trailing_year(facts, tag),
                }
                for tag in tags
            }
            _write(
                Path(folder) / "facts.json",
                {"entity": facts["entityName"], "cik": facts["cik"], "figures": table},
            )
        case ["evaluate", source] if Path(source).name.startswith("inputs"):
            path = Path(source)
            inputs = DossierInputs.model_validate_json(path.read_text())
            rows = {name: row.model_dump() for name, row in evaluate(inputs).items()}
            _write(path.with_name(path.name.replace("inputs", "result")), rows)
            print(json.dumps(rows, indent=1))
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
