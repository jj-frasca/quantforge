import gzip
import json
from datetime import date
from email.message import Message
from pathlib import Path
from urllib.error import HTTPError

import pytest
from scripts import sales_forecast as script


def test_the_frozen_forecasts_are_unchanged_and_enough() -> None:
    table = script.frozen()
    assert len(table) == 324
    assert table["cik"].is_unique
    assert table.notna().all().all()
    pages = script.pd.read_csv(script.PAGE_ESTIMATES, index_col="symbol", keep_default_na=False)
    assert (table["page"] == pages["growth"].reindex(table.index)).all()


def test_no_company_of_a_sealed_study_is_included() -> None:
    folder = script.EVIDENCE.parent
    names = set(script.frozen().index)
    for file in ("ADR-418/cohort.json.gz", "ADR-442/cohort.json.gz", "ADR-448/cohort-1.json.gz"):
        roster = json.loads(gzip.decompress((folder / file).read_bytes()))["full_roster"]
        assert roster
        assert not names & {row if isinstance(row, str) else row["symbol"] for row in roster}


def test_changed_forecasts_are_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    changed = tmp_path / "forecasts.csv"
    changed.write_text(script.FROZEN.read_text() + "\n")
    monkeypatch.setattr(script, "FROZEN", changed)
    with pytest.raises(SystemExit, match="changed"):
        script.frozen()


def _rows(end: int, now: float, filing: str, filed: str) -> list[dict[str, object]]:
    return [
        {
            "form": "10-K",
            "accn": filing,
            "filed": filed,
            "start": f"{year}-01-01",
            "end": f"{year}-12-31",
            "val": value,
        }
        for year, value in ((end - 1, 100.0), (end, now))
    ]


def test_the_judged_year_comes_from_the_first_report_that_shows_it() -> None:
    rows = _rows(2026, 150.0, "a", "2027-02-20") + _rows(2027, 110.0, "b", "2028-02-20")
    assert script.year_growth("Revenues", rows) == pytest.approx(0.10)
    later = rows + _rows(2027, 130.0, "c", "2028-04-20")
    assert script.year_growth("Revenues", later) == pytest.approx(0.10)
    assert script.year_growth("Revenues", rows[:2]) is None


def test_a_look_is_refused_before_its_date(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(script, "OPENS", script.date(9999, 1, 1))
    with pytest.raises(SystemExit, match="opens on"):
        script.main(["look", str(tmp_path)])


def _open(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> list[tuple[int, str]]:
    """Open the look on a made-up receipt folder, with made-up filings and no network."""
    asked: list[tuple[int, str]] = []

    def fetch(folder: Path, cik: int, tag: str) -> None:
        asked.append((cik, tag))
        rows = _rows(2027, 100.0 + cik % 37, "b", "2028-02-20")
        (folder / f"{cik}.json").write_text(json.dumps({"units": {"USD": rows}}))

    companies = script.frozen()
    monkeypatch.setattr(script, "frozen", lambda: companies)
    monkeypatch.setattr(script, "EVIDENCE", tmp_path)
    monkeypatch.setattr(script, "_fetch", fetch)

    class Later(script.datetime):
        @classmethod
        def now(cls, tz: object = None) -> "Later":
            return cls(2028, 5, 2, tzinfo=script.UTC)

    monkeypatch.setattr(script, "datetime", Later)
    return asked


def test_a_look_asks_only_for_the_frozen_items_and_runs_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked = _open(tmp_path, monkeypatch)
    script.main(["look", str(tmp_path / "sec")])
    table = script.frozen()
    assert sorted(asked) == sorted(zip(table["cik"], table["tag"], strict=True))
    receipt = json.loads((tmp_path / "look.json").read_text())
    assert receipt["result"]["companies"] == len(table)
    assert receipt["result"]["missing"] == 0
    with pytest.raises(SystemExit, match="already"):
        script.main(["look", str(tmp_path / "sec")])


def test_a_look_with_too_many_missing_results_leaves_a_receipt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _open(tmp_path, monkeypatch)
    monkeypatch.setattr(
        script,
        "_fetch",
        lambda folder, cik, tag: (folder / f"{cik}.json").write_text('{"units": {}}'),
    )
    script.main(["look", str(tmp_path / "sec")])
    assert "no verdict" in json.loads((tmp_path / "look.json").read_text())["no_verdict"]


def test_the_forecasts_are_frozen_only_once(tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="already frozen"):
        script.main(["freeze", str(tmp_path)])


def test_the_frozen_file_follows_the_rule_in_the_decision() -> None:
    frozen = script.frozen()
    held = frozen["trend"].clip(-0.10, 0.25)
    assert (frozen["rule"] - (0.026 + 0.457 * held)).abs().max() < 1e-6
    assert (frozen["lean"] - (frozen["page"] - 0.025 - 0.156 * held)).abs().max() < 1e-6
    assert frozen["last_year_end"].between("2025-09-15", "2026-12-26").all()
    days = frozen["last_year_end"].str[5:]
    assert ((days >= "09-15") | (days <= "02-05")).all()
    assert (date(2027, 9, 15), date(2028, 2, 5)) == script.YEAR_ENDS
    assert date(2028, 5, 1) == script.OPENS


@pytest.mark.parametrize("code", [404, 503])
def test_only_a_missing_item_counts_as_no_result(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: int
) -> None:
    def refuse(*_: object, **__: object) -> None:
        raise HTTPError("https://data.sec.gov", code, "refused", Message(), None)

    monkeypatch.setattr("time.sleep", lambda _: None)
    monkeypatch.setattr("urllib.request.urlopen", refuse)
    if code == 404:
        script._fetch(tmp_path, 1, "Revenues")
        assert json.loads((tmp_path / "1.json").read_text()) == {"units": {}}
    else:
        with pytest.raises(HTTPError):
            script._fetch(tmp_path, 1, "Revenues")
        assert not (tmp_path / "1.json").exists()
