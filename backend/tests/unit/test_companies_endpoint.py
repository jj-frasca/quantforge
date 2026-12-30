"""GET /api/v1/companies serves the published company pages (ADR-593)."""

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.api.v1.companies import get_companies_path
from app.main import app
from app.research.equity.shortlist import Entry, companies, read_entries, render, shortlisted

URL = "/api/v1/companies"


@pytest.fixture
def client() -> Iterator[TestClient]:
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(scope="module")
def entries() -> list[Entry]:
    return read_entries(get_companies_path().parent)


def test_the_published_json_matches_the_company_pages(entries: list[Entry]) -> None:
    published = get_companies_path().read_text()
    assert published == companies(entries).model_dump_json(indent=1) + "\n"


def test_the_endpoint_agrees_with_the_shortlist(client: TestClient, entries: list[Entry]) -> None:
    body, page = client.get(URL).json(), render(entries)
    assert f"**{body['shortlisted']} of {body['total']} companies pass both tests.**" in page
    assert f"Only {body['passing_corrected']} of the" in page
    first = body["companies"][: body["shortlisted"]]
    assert [c["folder"] for c in first] == [e.folder for e in shortlisted(entries)]
    rest = body["companies"][body["shortlisted"] :]
    assert not any(c["shortlisted"] or c["passes_corrected"] for c in rest)
    assert [c["name"] for c in rest] == sorted((c["name"] for c in rest), key=str.casefold)
    assert len({c["symbol"] for c in body["companies"]}) == body["total"] == len(entries)


def test_no_company_looks_better_than_its_worst_case(client: TestClient) -> None:
    for company in client.get(URL).json()["companies"]:
        assert company["worst"] <= company["base"]


def test_a_missing_file_is_an_empty_list(client: TestClient, tmp_path: Path) -> None:
    app.dependency_overrides[get_companies_path] = lambda: tmp_path / "none.json"
    response = client.get(URL)
    assert response.status_code == 200
    assert response.json() == {
        "total": 0,
        "shortlisted": 0,
        "passing_corrected": 0,
        "companies": [],
    }


def test_a_malformed_file_is_not_served(client: TestClient, tmp_path: Path) -> None:
    broken = tmp_path / "companies.json"
    broken.write_text(json.dumps({"total": 1}))
    app.dependency_overrides[get_companies_path] = lambda: broken
    with pytest.raises(ValidationError):
        client.get(URL)
