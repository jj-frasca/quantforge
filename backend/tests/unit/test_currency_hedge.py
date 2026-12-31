"""Tests for the currency look of ADR-601. Every return here is made up."""

import json
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from hypothesis import given
from hypothesis import strategies as st
from scripts import currency_hedge as script

from app.research.lab import currency_hedge as hedge

Tables = tuple[pd.Series, pd.DataFrame, pd.DataFrame]


def world(link: float, first: str = "2006-01", months: int = 240) -> Tables:
    """Shares everywhere share one cause, and currencies move with it by `link`."""
    index = pd.period_range(first, periods=months, freq="M")
    draw = np.random.default_rng(1)
    cause = draw.normal(0.006, 0.04, months)
    us = pd.Series(cause + draw.normal(0, 0.01, months), index)
    local = pd.DataFrame({c: cause + draw.normal(0, 0.02, months) for c in hedge.WEIGHTS}, index)
    change = pd.DataFrame(
        {c: link * (cause - 0.006) + draw.normal(0, 0.015, months) for c in hedge.WEIGHTS}, index
    )
    return us, (1 + local) * (1 + change) - 1, local


def test_currency_that_falls_with_shares_passes() -> None:
    result = hedge.look(*world(0.5))
    assert result.passes
    assert result.low < result.fall < result.high
    assert (result.first, result.last) == ("2006-01", "2025-12")


def test_currency_that_cushions_falls_does_not_pass() -> None:
    result = hedge.look(*world(-0.3))
    assert result.fall < 0
    assert not result.passes


def test_without_currency_moves_nothing_differs() -> None:
    us, _, local = world(0.0)
    result = hedge.look(us, local, local)
    assert result.fall == pytest.approx(0, abs=1e-12)
    assert (result.low, result.high) == pytest.approx((0, 0), abs=1e-12)
    assert not result.passes


def test_the_same_input_gives_the_same_answer() -> None:
    assert hedge.look(*world(0.5)) == hedge.look(*world(0.5))


def test_weights_add_up_to_one() -> None:
    assert sum(hedge.WEIGHTS.values()) == pytest.approx(1)


def test_a_missing_month_is_refused() -> None:
    us, dollar, local = world(0.5)
    dollar.iloc[3, 0] = np.nan
    with pytest.raises(ValueError, match="missing"):
        hedge.look(us, dollar, local)


@given(st.floats(-0.5, 0.5), st.floats(-0.3, 0.3))
def test_hedged_return_is_dollar_return_less_currency(gain: float, change: float) -> None:
    dollar = pd.DataFrame({"a": [(1 + gain) * (1 + change) - 1]})
    value = float(hedge.hedged(dollar, pd.DataFrame({"a": [gain]})).iloc[0, 0])
    assert value == pytest.approx(gain * (1 + change), abs=1e-12)
    assert value + change == pytest.approx(float(dollar.iloc[0, 0]), abs=1e-12)


@given(st.lists(st.floats(-0.5, 0.5), min_size=1, max_size=40))
def test_worst_fall_is_a_loss_of_part_of_the_money(returns: list[float]) -> None:
    assert -1 < hedge.worst_fall(pd.Series(returns)) <= 0


def test_worst_fall_counts_the_first_month() -> None:
    assert hedge.worst_fall(pd.Series([-0.2, 0.1])) == pytest.approx(-0.2)


@pytest.mark.parametrize(("link", "go_on"), [(0.5, True), (-0.3, False)])
def test_early_years_decide_whether_to_go_on(
    link: float, go_on: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(hedge, "DRAWS", 500)
    result = hedge.early_look(*world(link, "1985-01", 252))
    assert result.windows == 13
    assert result.go_on is go_on


def key(month: pd.Period) -> str:
    return str(month.strftime("%Y%m"))


def write_files(folder: Path, readable_to: str) -> None:
    """Files shaped like the real ones. Later months hold text that is no number, or no second cell."""
    index = pd.period_range("1977-01", "2025-12", freq="M")
    us, dollar, local = world(0.5, "1977-01", len(index))

    def line(month: pd.Period, *values: float) -> list[str]:
        if month > pd.Period(readable_to, "M"):
            return [key(month)] if month.month % 2 else [key(month), *["unread"] * len(values)]
        return [key(month), *(f"{value * 100:.4f}" for value in values)]

    folder.mkdir(exist_ok=True)
    with zipfile.ZipFile(folder / script.COUNTRIES, "w") as archive:
        for name in hedge.WEIGHTS:
            lines = []
            for currency, table in (("Dollar", dollar), ("Local ", local)):
                lines += [f"  Value-Weight {currency} Returns   All 4 Data Items Not Reqd", " --"]
                lines += ["   Mkt High Low"]
                lines += [" ".join(line(m, table.at[m, name], 0.01, 0.01)) for m in index] + [""]
            archive.writestr(f"{name}.Dat", "\n".join(lines))
    rows = [",".join(line(m, us[m] - 0.001, 0, 0, 0.001)) for m in index]
    with zipfile.ZipFile(folder / script.FACTORS, "w") as archive:
        archive.writestr(
            "f.csv", "\n".join(["note", "", ",Mkt-RF,SMB,HML,RF", *rows, "", " Annual"])
        )


def digest(path: Path) -> str:
    return script.digest(path.read_bytes())


def register(folder: Path, patch: pytest.MonkeyPatch) -> None:
    names = (script.COUNTRIES, script.FACTORS)
    patch.setattr(script, "SHA256", {name: digest(folder / name) for name in names})


@pytest.fixture
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Private sources that can be read to 2005 only, and an empty results folder."""
    write_files(tmp_path / "sources", "2005-12")
    monkeypatch.setattr(script, "SOURCES", tmp_path / "sources")
    monkeypatch.setattr(script, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(hedge, "DRAWS", 50)
    register(tmp_path / "sources", monkeypatch)
    return tmp_path


def test_early_stage_runs_once_and_touches_no_later_return(folder: Path) -> None:
    script.main(["early"])
    text = (folder / "results/early.json").read_text()
    receipt = script.EarlyReceipt.model_validate_json(text)
    assert (receipt.result.whole.first, receipt.result.whole.last) == ("1977-01", "2005-12")
    assert receipt.result.windows == script.WINDOWS
    assert receipt.sources == script.SHA256
    with pytest.raises(SystemExit, match="one attempt"):
        script.main(["early"])
    assert (folder / "results/early.json").read_text() == text


def test_a_failed_attempt_is_not_repeated(folder: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def broken(*_: object) -> None:
        raise RuntimeError("made up")

    monkeypatch.setattr(script, "early_look", broken)
    with pytest.raises(RuntimeError, match="made up"):
        script.main(["early"])
    monkeypatch.undo()
    monkeypatch.setattr(script, "SOURCES", folder / "sources")
    monkeypatch.setattr(script, "RESULTS", folder / "results")
    register(folder / "sources", monkeypatch)
    with pytest.raises(SystemExit, match="one attempt"):
        script.main(["early"])
    assert not (folder / "results/early.json").exists()


def test_only_one_of_many_writers_succeeds(tmp_path: Path) -> None:
    def attempt(number: int) -> bool:
        try:
            script.write_new(tmp_path / "attempt.json", str(number))
        except SystemExit:
            return False
        return True

    with ThreadPoolExecutor(8) as pool:
        assert sum(pool.map(attempt, range(32))) == 1


def test_loaded_returns_match_what_was_written(folder: Path) -> None:
    us, dollar, local = world(0.5, "1977-01", 588)
    got_us = script.us_returns(
        script.us_lines(script.source(script.FACTORS), hedge.EARLY), hedge.EARLY
    )
    pd.testing.assert_series_equal(got_us, us.loc[:"2005-12"], atol=1e-5, check_names=False)
    for currency, table in (("Dollar", dollar), ("Local", local)):
        archive = script.source(script.COUNTRIES)
        lines = {
            name: script.country_lines(archive, name, currency, hedge.EARLY)
            for name in hedge.WEIGHTS
        }
        got = script.country_returns(lines, hedge.EARLY)
        pd.testing.assert_frame_equal(got, table.loc[:"2005-12"], atol=1e-5)


def test_no_return_is_cut_out_before_the_attempt_is_marked(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mark, real, seen = folder / "results/early-attempt.json", script.cells, []

    def cells(lines: list[str], comma: bool) -> list[list[str]]:
        seen.append(mark.exists())
        return real(lines, comma)

    monkeypatch.setattr(script, "cells", cells)
    script.main(["early"])
    assert seen == [True] * 21
    with pytest.raises(SystemExit, match="one attempt"):
        script.main(["early"])
    assert len(seen) == 21


def test_the_checked_bytes_are_the_ones_read(folder: Path) -> None:
    archive = script.source(script.FACTORS)
    before = script.us_lines(archive, hedge.EARLY)
    (folder / "sources" / script.FACTORS).write_bytes(b"swapped after the check")
    assert script.us_lines(archive, hedge.EARLY) == before


class Line(str):
    """A line that may be cut only if it is a title, a header or an early month."""

    __slots__ = ()

    def split(self, *args: object, **kwargs: object) -> list[str]:  # type: ignore[override]
        if self.lstrip()[:6].isdigit():
            raise AssertionError("a month was cut before the attempt was marked")
        return super().split(*args, **kwargs)  # type: ignore[arg-type]


class Archive:
    """Stands in for a zip file and hands out lines that watch themselves."""

    def __init__(self, lines: list[str]) -> None:
        self.lines = [Line(line) for line in lines]

    def namelist(self) -> list[str]:
        return ["f.csv"]

    def read(self, _: str) -> "Archive":
        return self

    def decode(self, _: str) -> "Archive":
        return self

    def splitlines(self) -> list[Line]:
        return self.lines


def test_choosing_months_cuts_no_row() -> None:
    title = "Value-Weight {} Returns All 4 Data Items Not Reqd"
    rows = ["197701 1 2 3", "197702 4 5 6", "197703 7 8 9", ""]
    tables = [
        part
        for currency in ("Dollar", "Local")
        for part in (title.format(currency), "--", "Mkt High Low", *rows)
    ]
    got = script.country_lines(Archive(tables), "Japan", "Local", TWO)  # type: ignore[arg-type]
    assert got == ["197701 1 2 3", "197702 4 5 6"]
    factors = ["note", ",Mkt-RF,SMB,HML,RF", "197701,1,2,3,4", "197702,1,2,3,4", "197703,1,2,3,4"]
    got = script.us_lines(Archive(factors), TWO)  # type: ignore[arg-type]
    assert got == factors[1:4]


def test_returns_that_overflow_leave_a_mark_and_no_receipt(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def extreme(_: list[str], span: script.Span) -> pd.Series:
        months = pd.period_range(*span, freq="M")
        return pd.Series(9.0, index=months)

    monkeypatch.setattr(script, "us_returns", extreme)
    monkeypatch.setattr(
        script,
        "country_returns",
        lambda _, span: pd.DataFrame(9.0, extreme([], span).index, [*hedge.WEIGHTS]),
    )
    with pytest.raises(SystemExit, match="not a finite number"):
        script.main(["early"])
    assert (folder / "results/early-attempt.json").exists()
    assert not (folder / "results/early.json").exists()


@pytest.mark.parametrize("bad", [np.nan, np.inf, -np.inf])
def test_a_result_that_is_not_finite_is_refused(bad: float) -> None:
    whole = hedge.look(*world(0.5))
    assert script.finite(whole) is whole
    broken = whole.model_copy(update={"hedged_worst": bad})
    early = hedge.EarlyLook(whole=broken, windows=109, windows_met=37, go_on=True)
    for answer in (broken, early):
        with pytest.raises(SystemExit, match="not a finite number"):
            script.finite(answer)


def released(folder: Path, patch: pytest.MonkeyPatch, **changes: object) -> None:
    """An early receipt with `changes`, a note, and a release that fits both."""
    whole = hedge.look(*world(0.5, "1977-01", 348)).model_dump()
    result = {"whole": whole, "windows": 109, "windows_met": 37, "go_on": True}
    receipt = {
        "sources": script.SHA256,
        "module_sha256": script.rule_digest(),
        "result": result | changes,
    }
    results = folder / "results"
    results.mkdir()
    (results / "early.json").write_text(json.dumps(receipt))
    (results / "release.md").write_text("made up\n")
    digests = (digest(results / name) for name in ("early.json", "release.md"))
    early, note = digests
    patch.setattr(script, "RELEASE", script.Release(early_sha256=early, note_sha256=note))


def test_later_stage_is_shut_as_committed(folder: Path) -> None:
    assert script.RELEASE is None
    script.main(["early"])
    (folder / "results/release.md").write_text("go\n")
    with pytest.raises(SystemExit, match="not released"):
        script.main(["later"])
    assert not (folder / "results/later-attempt.json").exists()


def test_released_later_stage_runs_once(folder: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    write_files(folder / "sources", "2025-12")
    register(folder / "sources", monkeypatch)
    released(folder, monkeypatch)
    script.main(["later"])
    text = (folder / "results/later.json").read_text()
    result = hedge.HedgeLook.model_validate_json(text)
    assert (result.first, result.last) == ("2006-01", "2025-12")
    with pytest.raises(SystemExit, match="one attempt"):
        script.main(["later"])


@pytest.mark.parametrize(
    "changes",
    [
        {"windows_met": 0},
        {"windows_met": 36},
        {"windows_met": 110},
        {"go_on": False},
        {"windows": 13, "windows_met": 13},
    ],
)
def test_a_receipt_that_does_not_say_go_on_is_refused(
    folder: Path, monkeypatch: pytest.MonkeyPatch, changes: dict[str, object]
) -> None:
    released(folder, monkeypatch, **changes)
    with pytest.raises(SystemExit, match=r"go on|other months"):
        script.main(["later"])


@pytest.mark.parametrize("name", ["early.json", "release.md"])
@pytest.mark.parametrize("change", ["edited", "gone", "folder"])
def test_a_changed_receipt_or_note_is_refused(
    folder: Path, monkeypatch: pytest.MonkeyPatch, name: str, change: str
) -> None:
    released(folder, monkeypatch)
    path = folder / "results" / name
    if change == "edited":
        path.write_text(path.read_text() + " ")
    else:
        path.unlink()
        if change == "folder":
            path.mkdir()
    with pytest.raises(SystemExit, match=r"missing|not the released one"):
        script.main(["later"])


def test_a_changed_source_after_the_early_years_is_refused(
    folder: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    released(folder, monkeypatch)
    write_files(folder / "sources", "2025-12")
    register(folder / "sources", monkeypatch)
    with pytest.raises(SystemExit, match="changed after"):
        script.main(["later"])


def test_an_unregistered_source_is_refused_without_using_the_attempt(folder: Path) -> None:
    (folder / "sources" / script.FACTORS).write_bytes(b"other")
    with pytest.raises(SystemExit, match="not the registered file"):
        script.main(["early"])
    assert not (folder / "results").exists()


TWO = (pd.Period("1977-01", "M"), pd.Period("1977-02", "M"))


def test_lines_are_chosen_by_their_month_alone() -> None:
    lines = ["197612 x", "  197701 1 2", "197702 3 4", "197703", "197704 y", "", "197701 9 9"]
    assert script.select(lines, TWO) == ["197701 1 2", "197702 3 4"]


def test_one_month_can_be_chosen() -> None:
    assert script.select(["197701 1", "197702 2"], (TWO[1], TWO[1])) == ["197702 2"]


@pytest.mark.parametrize(
    "lines",
    [
        ["197701 1"],
        ["197701 1", "197701 1", "197702 2"],
        ["197701 1", "197702 2", "197702 2"],
        ["197702 2", "197701 1"],
        ["197701 1", "19770x 2", "197702 2"],
        ["197701 1", "", "197702 2"],
        ["197701 1", "197713 2", "197702 2"],
        [],
    ],
)
def test_missing_repeated_or_malformed_months_are_refused(lines: list[str]) -> None:
    with pytest.raises(SystemExit, match="month"):
        script.select(lines, TWO)


@pytest.mark.parametrize(
    "bad", ["-99.99", "-99", "-999", "nan", "inf", "-inf", "1e999", "2e3", "", "x"]
)
def test_marks_and_impossible_returns_are_refused(bad: str) -> None:
    with pytest.raises(SystemExit, match="a return is"):
        script.returns(["1.0", bad], TWO)


@pytest.mark.parametrize(
    "rows",
    [["197701 1 1", "197702 1"], ["197701", "197702"], ["1977011 1", "197702 1"]],
)
def test_rows_that_do_not_fit_together_are_refused(rows: list[str]) -> None:
    with pytest.raises(SystemExit, match="do not fit"):
        script.cells(rows, comma=False)


def test_a_us_row_that_does_not_fit_the_header_is_refused() -> None:
    with pytest.raises(SystemExit, match="fit the header"):
        script.us_returns([",Mkt-RF,SMB,HML,RF", "197701,1,2,3"], (TWO[0], TWO[0]))


def test_another_first_column_is_refused() -> None:
    lines = ["Value-Weight Local Returns All 4 Data Items Not Reqd", "--", "High Low", "197701 1"]
    with pytest.raises(SystemExit, match="not the market"):
        script.country_lines(Archive(lines), "Japan", "Local", TWO)  # type: ignore[arg-type]


def test_a_file_without_the_tables_is_refused() -> None:
    empty = Archive(["note"])
    with pytest.raises(SystemExit, match="not found"):
        script.country_lines(empty, "Japan", "Local", TWO)  # type: ignore[arg-type]
    with pytest.raises(SystemExit, match="not found"):
        script.us_lines(empty, TWO)  # type: ignore[arg-type]
