from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from scripts import new_filings as script

START = datetime(2026, 12, 23, tzinfo=UTC)


def _submissions(*rows: tuple[str, str, str]) -> dict[str, Any]:
    accepted, forms, items = zip(*rows, strict=True) if rows else ((), (), ())
    recent = {
        "acceptanceDateTime": list(accepted),
        "form": list(forms),
        "items": list(items),
        "accessionNumber": [f"n{i}" for i in range(len(rows))],
    }
    return {"filings": {"recent": recent, "files": []}}


def test_only_new_filings_that_matter_are_listed_oldest_first() -> None:
    body = _submissions(
        ("2026-12-28T21:10:00.000Z", "8-K", "1.01,2.03"),
        ("2026-12-28T20:00:00.000Z", "4", ""),
        ("2026-12-23T00:00:00.000Z", "SCHEDULE 13D", ""),
        ("2026-12-22T23:59:59.000Z", "8-K", "2.02"),
    )
    assert script.since(body, START) == [
        ("2026-12-23T00:00:00.000Z", "SCHEDULE 13D", "", "n2"),
        ("2026-12-28T21:10:00.000Z", "8-K", "1.01,2.03", "n0"),
    ]
    assert script.since(_submissions(), START) == []


def test_a_start_older_than_the_recent_list_is_refused() -> None:
    body = _submissions(("2026-12-28T21:10:00.000Z", "8-K", "2.02"))
    body["filings"]["files"] = [{"name": "older.json", "filingTo": "2026-12-22"}]
    assert len(script.since(body, START)) == 1
    body["filings"]["files"].append({"name": "newer.json", "filingTo": "2026-12-23"})
    with pytest.raises(ValueError, match=r"newer\.json"):
        script.since(body, START)


@pytest.mark.parametrize("form", ["4", "4/A", "144", "424B2", "S-8", "SCHEDULE 13G/A", "ARS"])
def test_routine_forms(form: str) -> None:
    assert script.is_routine(form)


@pytest.mark.parametrize(
    "form",
    ["8-K", "8-K/A", "10-Q", "NT 10-K", "SCHEDULE 13D/A", "S-4", "SC TO-T", "DEFM14A", "6-K"],
)
def test_forms_that_can_change_a_page(form: str) -> None:
    assert not script.is_routine(form)


def test_every_page_company_has_a_number() -> None:
    found = script.companies(script.EQUITY)
    assert found["HRB"] == 12659
    assert len(found) >= 400


def test_the_list_names_the_company(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(script, "companies", lambda root: {"AAA": 1, "BBB": 2})
    rows = {1: _submissions(("2026-12-28T21:10:00.000Z", "8-K", "5.02")), 2: _submissions()}
    monkeypatch.setattr(script, "_submissions", rows.__getitem__)
    script.main(["2026-12-28"])
    printed = capsys.readouterr()
    assert printed.out == "AAA 2026-12-28T21:10:00.000Z 8-K 5.02 n0\n"
    assert printed.err == "checked 2 of 2 companies, 1 filing\n"
    assert script.EQUITY.is_relative_to(Path(script.__file__).parents[2])
