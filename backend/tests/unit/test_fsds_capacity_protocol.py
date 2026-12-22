"""ADR-482's generated full-parser fixture, never actual source data."""

import runpy
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / "docs/evidence/ADR-482/capacity.py"


def test_generated_capacity_fixture_retains_every_quarter_and_field(tmp_path: Path) -> None:
    module = runpy.run_path(str(SCRIPT))
    geometry = module["build_fixture"](tmp_path, 2, 8)
    result = module["measure_fixture"](tmp_path)
    assert geometry["quarters"] == 2
    assert geometry["numeric_rows_per_quarter"] == 8
    assert result["filings"] == result["sics"] == 4
    assert result["distinct_ciks"] == 4
    assert result["values_match"] is True
    assert len(result["archive_identities"]) == 2
    assert result["peak_rss_bytes"] >= result["import_baseline_rss_bytes"] > 0


def test_generated_capacity_fixture_refuses_a_replaced_archive(tmp_path: Path) -> None:
    module = runpy.run_path(str(SCRIPT))
    module["build_fixture"](tmp_path, 1, 8)
    path = tmp_path / "store" / "synthetic1.zip"
    path.write_bytes(b"unverified invented replacement")
    with pytest.raises(ValueError, match="synthetic1"):
        module["measure_fixture"](tmp_path)


def _driver(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, object]:
    module = runpy.run_path(str(SCRIPT))
    driver = module["run_attempt"].__globals__
    monkeypatch.setitem(driver, "ROOT", tmp_path / "attempt")
    monkeypatch.setitem(driver, "CELLS", [(1, 8), (1, 12)])
    monkeypatch.setenv("PYTHONPATH", str(SCRIPT.parents[3] / "backend"))
    return driver


def test_capacity_driver_completes_tiny_cells_and_refuses_a_second_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import json

    driver = _driver(tmp_path, monkeypatch)
    driver["run_attempt"]()
    root = tmp_path / "attempt"
    events = [json.loads(line) for line in (root / "events.jsonl").read_text().splitlines()]
    assert [row["state"] for row in events] == ["STARTED", "COMPLETE", "STARTED", "COMPLETE"]
    assert len(json.loads((root / "complete.json").read_text())["cells"]) == 2
    original = (root / "events.jsonl").read_bytes()
    with pytest.raises(FileExistsError):
        driver["run_attempt"]()
    assert (root / "events.jsonl").read_bytes() == original


def test_capacity_driver_stops_after_first_failed_child(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import json

    driver = _driver(tmp_path, monkeypatch)
    build = driver["build_fixture"]

    def corrupt(root: Path, q: int, n: int) -> dict[str, object]:
        result = build(root, q, n)
        if n == 8:
            (root / "store/synthetic1.zip").write_bytes(b"unverified invented bytes")
        return result

    monkeypatch.setitem(driver, "build_fixture", corrupt)
    with pytest.raises(RuntimeError, match="CHILD_FAILURE"):
        driver["run_attempt"]()
    root = tmp_path / "attempt"
    events = [json.loads(line) for line in (root / "events.jsonl").read_text().splitlines()]
    assert [row["state"] for row in events] == ["STARTED", "CHILD_FAILURE"]
    assert not (root / "q1-n12/stdout.json").exists()
    assert not (root / "complete.json").exists()


def test_capacity_driver_reaps_child_on_resource_breach(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import json
    import os

    driver = _driver(tmp_path, monkeypatch)
    monkeypatch.setitem(
        driver, "RSS_LIMIT", 1
    )  # Injected tiny control, not the registered ceiling.
    with pytest.raises(RuntimeError, match="RESOURCE_CEILING"):
        driver["run_attempt"]()
    root = tmp_path / "attempt"
    events = [json.loads(line) for line in (root / "events.jsonl").read_text().splitlines()]
    assert [row["state"] for row in events] == ["STARTED", "RESOURCE_CEILING"]
    assert events[-1]["resource_reason"] == "RSS"
    with pytest.raises(ChildProcessError):
        os.waitpid(events[-1]["child_pid"], os.WNOHANG)
    assert not (root / "q1-n12/stdout.json").exists()


@pytest.mark.parametrize(
    ("rss", "cell_wall", "total_wall", "reason"),
    [
        (0, 60, 600, None),
        ((1 << 30) + 1, 0, 0, "RSS"),
        (0, 60.01, 0, "CELL_WALL"),
        (0, 0, 600.01, "TOTAL_WALL"),
    ],
)
def test_capacity_limits_include_absolute_total_after_child_exit(
    rss: int, cell_wall: float, total_wall: float, reason: str | None
) -> None:
    module = runpy.run_path(str(SCRIPT))
    assert module["_limit_reason"](rss, cell_wall, total_wall) == reason
