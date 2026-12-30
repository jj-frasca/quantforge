"""GET /api/v1/idea-ledger serves the published ledger (ADR-589)."""

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from scripts import idea_ledger as script

from app.api.v1.idea_ledger import get_idea_ledger_path
from app.main import app

URL = "/api/v1/idea-ledger"


@pytest.fixture
def client() -> Iterator[TestClient]:
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture(scope="module")
def markdown() -> str:
    """Building reads every saved result, so do it once."""
    return script.build()


def test_the_published_json_matches_the_saved_results() -> None:
    path = get_idea_ledger_path()
    assert path == script.DOCS / "findings" / "idea-ledger.json"
    assert path.read_text() == script.build_json()


def test_the_endpoint_has_the_same_totals_and_ideas_as_the_markdown(
    client: TestClient, markdown: str
) -> None:
    body = client.get(URL).json()
    assert f"{body['ideas']} ideas in {body['settings']} settings" in markdown
    ideas = [idea for batch in body["batches"] for idea in batch["ideas"]]
    assert len(ideas) == body["ideas"]
    for idea in ideas:
        assert f"| {idea['name']} | {idea['reason']} |" in markdown
        assert "**" not in idea["outcome"] and "](" not in idea["outcome"]


def test_withheld_results_stay_withheld(client: TestClient) -> None:
    ideas = {i["name"]: i for b in client.get(URL).json()["batches"] for i in b["ideas"]}
    for name, verdict in (("split offs", "disputed"), ("rate sensitivity", "quarantined")):
        assert ideas[name]["verdict"] == verdict
        assert ideas[name]["screen_p"] is None
        assert ideas[name]["later_p"] is None


def test_a_missing_file_is_an_empty_ledger(client: TestClient, tmp_path: Path) -> None:
    app.dependency_overrides[get_idea_ledger_path] = lambda: tmp_path / "none.json"
    response = client.get(URL)
    assert response.status_code == 200
    assert response.json() == {"ideas": 0, "settings": 0, "batches": []}


def test_a_malformed_file_is_not_served(client: TestClient, tmp_path: Path) -> None:
    broken = tmp_path / "ledger.json"
    broken.write_text(json.dumps({"ideas": 1}))
    app.dependency_overrides[get_idea_ledger_path] = lambda: broken
    with pytest.raises(ValidationError):
        client.get(URL)
