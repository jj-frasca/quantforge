"""Read-only list of the company pages (ADR-593).

Serves the JSON that `scripts/company_dossier.py shortlist` writes beside the shortlist. A missing
file is an empty list; a malformed one fails."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends

from app.research.equity.shortlist import Companies

router = APIRouter(tags=["companies"])

_COMPANIES = Path(__file__).resolve().parents[4] / "docs" / "equity" / "companies.json"


def get_companies_path() -> Path:
    return _COMPANIES


@router.get("/companies", response_model=Companies)
def list_companies(path: Annotated[Path, Depends(get_companies_path)]) -> Companies:
    if not path.exists():
        return Companies(total=0, shortlisted=0, passing_corrected=0, companies=[])
    return Companies.model_validate_json(path.read_text())
