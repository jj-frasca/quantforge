"""Read-only idea ledger (ADR-589): every idea fixed in advance, with what happened to it.

Serves the JSON that `scripts/idea_ledger.py` writes beside the Markdown ledger. A missing file is
an empty ledger; a malformed one fails, because half a ledger would hide rejected ideas."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends

from app.research.lab.idea_ledger import Ledger

router = APIRouter(tags=["idea-ledger"])

_LEDGER = Path(__file__).resolve().parents[4] / "docs" / "findings" / "idea-ledger.json"


def get_idea_ledger_path() -> Path:
    return _LEDGER


@router.get("/idea-ledger", response_model=Ledger)
def idea_ledger(path: Annotated[Path, Depends(get_idea_ledger_path)]) -> Ledger:
    if not path.exists():
        return Ledger(ideas=0, settings=0, batches=[])
    return Ledger.model_validate_json(path.read_text())
