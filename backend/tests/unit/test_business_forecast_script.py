import json
from pathlib import Path

import pytest
from scripts import business_forecast as script


def _write(folder: Path, tag: str, period: int | str, rows: dict[int, float]) -> None:
    data = [{"cik": cik, "val": value} for cik, value in rows.items()]
    (folder / f"{tag}_{period}.json").write_text(json.dumps({"data": data}))


def test_the_frozen_estimates_are_unchanged_and_enough() -> None:
    table = script.estimates()
    assert len(table) == 409
    assert table["trend"].notna().sum() == 393
    assert table["cik"].is_unique


def test_changed_estimates_are_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    changed = tmp_path / "estimates.csv"
    changed.write_text(script.ESTIMATES.read_text() + "\n")
    monkeypatch.setattr(script, "ESTIMATES", changed)
    with pytest.raises(SystemExit, match="changed"):
        script.estimates()


def test_quarterly_revenue_takes_the_largest_figure(tmp_path: Path) -> None:
    for tag in script.br.REVENUE:
        _write(tmp_path, tag, "2026Q1", {})
    _write(tmp_path, script.br.REVENUE[0], "2026Q1", {1: 5.0, 2: 7.0})
    _write(tmp_path, script.br.REVENUE[1], "2026Q1", {1: 6.0})
    revenue = script.quarterly_revenue(tmp_path, ["2026Q1"])
    assert revenue["2026Q1"].to_dict() == {1: 6.0, 2: 7.0}


def test_yearly_margins_follow_the_pages_rules(tmp_path: Path) -> None:
    for tag in script.MARGIN_TAGS:
        _write(tmp_path, tag, 2026, {})
    _write(tmp_path, script.br.REVENUE[0], 2026, {1: 100.0, 2: 100.0})
    _write(tmp_path, script.br.OPERATING_CASH[0], 2026, {1: 20.0})
    _write(tmp_path, script.br.CAPITAL_SPENDING[0], 2026, {1: 5.0})
    _write(tmp_path, script.br.STOCK_PAY[0], 2026, {1: 3.0})
    margins = script.yearly_margins(tmp_path, range(2026, 2027))
    assert margins[2026].to_dict() == pytest.approx({1: 0.12})


@pytest.mark.parametrize("question", ["growth", "margin"])
def test_a_look_is_refused_before_its_date(
    question: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(script.OPENS, question, script.date(9999, 1, 1))
    with pytest.raises(SystemExit, match="opens on"):
        script.main(["look", question, str(tmp_path)])


def test_a_look_is_taken_only_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(script.OPENS, "growth", script.date(2026, 1, 1))
    monkeypatch.setattr(script, "EVIDENCE", tmp_path)
    (tmp_path / "growth.json").write_text("{}")
    with pytest.raises(SystemExit, match="already"):
        script.main(["look", "growth", str(tmp_path)])


def test_the_estimates_are_frozen_only_once(tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match="already frozen"):
        script.main(["freeze", str(tmp_path), str(tmp_path / "none.csv")])
