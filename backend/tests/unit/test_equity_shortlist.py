"""The generated shortlist of company dossiers (ADR-495)."""

import json
from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from app.research.equity.shortlist import Entry, read_entries, render, shortlisted

EQUITY = Path(__file__).resolve().parents[3] / "docs" / "equity"


def _entry(
    base: float,
    stress: float | None,
    bear: float = -0.2,
    symbol: str = "XYZ",
    halfway: float | None = None,
    corrected: tuple[float, float] | None = None,
) -> Entry:
    return Entry(
        symbol=symbol,
        folder=f"{symbol}-2026-12-23",
        name=symbol,
        price=10.0,
        base=base,
        stress=stress,
        bear=bear,
        ceiling=11.0,
        view="Watch",
        halfway=halfway,
        corrected=corrected,
    )


def _dossier(root: Path, folder: str, base: float, stress: list[float] | None) -> None:
    path = root / folder
    path.mkdir()
    symbol, day = folder.split("-", 1)

    def rows(values: list[float]) -> dict[str, Any]:
        return {
            k: {"annual_return": v, "price_for_required_return": 12.0}
            for k, v in zip(("bear", "base", "bull"), values, strict=True)
        }

    (path / "inputs.json").write_text(
        json.dumps({"symbol": symbol, "price": 10, "price_date": day})
    )
    (path / "result.json").write_text(json.dumps(rows([-0.3, base, 0.4])))
    if stress is not None:
        (path / "result-x.json").write_text(json.dumps(rows(stress)))
    index = root / "README.md"
    old = index.read_text() if index.exists() else "# Index\n\n"
    index.write_text(
        old + f"| [{symbol} Co]({folder}/README.md) | {day} | $10 | x | $12 | Wait; why | May |\n"
    )


def test_the_rule_needs_a_good_base_case_and_a_bearable_stress_case() -> None:
    kept = _entry(0.10, -0.10)
    assert shortlisted([kept]) == [kept]
    assert shortlisted([_entry(0.0999, 0.0)]) == []
    assert shortlisted([_entry(0.30, -0.1001)]) == []


def test_a_dossier_without_a_stress_file_is_left_out() -> None:
    assert shortlisted([_entry(0.30, None)]) == []


def test_the_smallest_loss_in_any_case_comes_first() -> None:
    a, b, c, d = (
        _entry(0.2, -0.02, bear=-1.0, symbol="A"),
        _entry(0.1, -0.08, bear=-0.05, symbol="B"),
        _entry(0.3, -0.05, bear=-0.08, symbol="C"),
        _entry(0.3, -0.05, bear=-0.3, symbol="D"),
    )
    assert [e.symbol for e in shortlisted([a, b, c, d])] == ["B", "C", "D", "A"]


@given(st.floats(-1, 1), st.none() | st.floats(-1, 1), st.floats(-1, 1))
def test_the_worst_case_is_no_better_than_any_case(
    base: float, stress: float | None, bear: float
) -> None:
    entry = _entry(base, stress, bear=bear)
    cases = [base, bear] if stress is None else [base, bear, stress]
    assert entry.worst in cases
    assert all(entry.worst <= case for case in cases)


@given(st.lists(st.tuples(st.floats(-1, 1), st.none() | st.floats(-1, 1)), max_size=20))
def test_every_kept_entry_meets_the_rule_and_every_dropped_one_fails_it(
    pairs: list[tuple[float, float | None]],
) -> None:
    entries = [_entry(b, s, symbol=f"S{i}") for i, (b, s) in enumerate(pairs)]
    kept = shortlisted(entries)
    for entry in entries:
        meets = entry.stress is not None and entry.base >= 0.10 and entry.stress >= -0.10
        assert (entry in kept) == meets


def test_reading_takes_the_worst_stress_return_and_the_index_view(tmp_path: Path) -> None:
    _dossier(tmp_path, "ABC-2026-12-23", 0.15, [-0.05, -0.09, 0.02])
    (entry,) = read_entries(tmp_path)
    assert (entry.base, entry.stress, entry.bear) == (0.15, -0.09, -0.3)
    assert (entry.name, entry.view, entry.ceiling) == ("ABC Co", "Wait; why", 12.0)


def test_only_the_latest_dossier_of_a_company_counts(tmp_path: Path) -> None:
    _dossier(tmp_path, "ABC-2026-12-23", 0.15, [-0.05, -0.05, 0.02])
    _dossier(tmp_path, "ABC-2027-02-20", 0.05, None)
    (entry,) = read_entries(tmp_path)
    assert (entry.folder, entry.stress) == ("ABC-2027-02-20", None)


def test_a_dossier_missing_from_the_index_is_an_error(tmp_path: Path) -> None:
    _dossier(tmp_path, "ABC-2026-12-23", 0.15, None)
    (tmp_path / "README.md").write_text("# Index\n")
    with pytest.raises(ValueError, match="ABC-2026-12-23"):
        read_entries(tmp_path)


def test_the_page_says_how_many_were_left_out_and_why() -> None:
    page = render(
        [_entry(0.2, -0.05), _entry(0.2, -0.5, symbol="B"), _entry(0.2, None, symbol="C")]
    )
    assert "1 of 3 companies" in page
    assert "1 has no stress case" in page
    assert (
        "| [XYZ](XYZ-2026-12-23/README.md) | $10.00 | +20.0 % | not known | not known | \N{MINUS SIGN}5.0 % "
        "| \N{MINUS SIGN}20.0 % | $11 | Watch |" in page
    )


def test_the_page_says_the_stress_test_leaves_out_the_bear_case() -> None:
    page = render([_entry(0.2, -0.05, bear=-0.07), _entry(0.2, -0.05, bear=-1.0, symbol="B")])
    assert "| Worst return in the stress file | Worst return in any case |" in page
    assert "The stress file does not include the bear case" in page
    assert "Only 1 of the 2 stays above" in page
    assert "| \N{MINUS SIGN}5.0 % | \N{MINUS SIGN}100.0 % |" in page


def test_reading_works_out_the_base_case_with_the_margin_halfway_to_its_average(
    tmp_path: Path,
) -> None:
    _dossier(tmp_path, "XYZ-2026-12-23", 0.2, [0.0, 0.1, 0.2])
    [entry] = read_entries(tmp_path)
    assert entry.halfway is None
    folder = tmp_path / "XYZ-2026-12-23"
    case = {
        "revenue_growth": 0.0,
        "final_margin": 0.3,
        "exit_multiple": 10,
        "claims": 0,
        "why": "x",
    }
    inputs = {
        "symbol": "XYZ", "price": 10, "price_date": "2026-12-23", "shares": 10, "cash": 0,
        "debt": 0, "after_tax_interest": 0, "revenue": 100, "current_margin": 0.2, "years": 3,
        "index_return": 0.08, "required_return": 0.1,
        "cases": dict.fromkeys(("bear", "base", "bull"), case),
    }  # fmt: skip
    (folder / "inputs.json").write_text(json.dumps(inputs))
    (folder / "margins.json").write_text(json.dumps({"annual": {}, "five_year_average": 0.1}))
    [entry] = read_entries(tmp_path)
    # Margin 20 % now, 10 % on average: it ends at 15 %. Value (150 + 18.33 + 16.67 + 15) / 10.
    assert entry.halfway == pytest.approx((20 / 10) ** (1 / 3) - 1)


def test_a_history_without_five_years_gives_no_halfway_figure(tmp_path: Path) -> None:
    _dossier(tmp_path, "XYZ-2026-12-23", 0.2, [0.0, 0.1, 0.2])
    saved = {"annual": {}, "five_year_average": None, "refused": "too few"}
    (tmp_path / "XYZ-2026-12-23" / "margins.json").write_text(json.dumps(saved))
    [entry] = read_entries(tmp_path)
    assert entry.halfway is None


def test_the_page_counts_the_base_cases_that_survive_the_companys_own_history() -> None:
    page = render(
        [
            _entry(0.2, 0.0, symbol="AAA", halfway=0.12),
            _entry(0.2, 0.0, symbol="BBB", halfway=0.03),
            _entry(0.2, 0.0, symbol="CCC"),
        ]
    )
    assert "1 of the 2" in page
    assert "| +12.0 % |" in page
    assert "| not known |" in page
    assert "FINDING-416" in page


def _full_dossier(root: Path, folder: str) -> None:
    _dossier(root, folder, 0.12, [-0.05, 0.05, 0.1])
    case = {"revenue_growth": 0.0, "final_margin": 0.2, "exit_multiple": 10.0, "claims": 0.0}
    inputs = {
        "symbol": folder.split("-")[0],
        "price": 10,
        "price_date": "2026-12-23",
        "shares": 10,
        "cash": 0,
        "debt": 0,
        "after_tax_interest": 0,
        "revenue": 50,
        "current_margin": 0.2,
        "years": 1,
        "index_return": 0.08,
        "required_return": 0.1,
    }
    for name, margin in (("inputs.json", 0.2), ("inputs-x.json", 0.1)):
        cases = {"base": case | {"final_margin": margin}}
        (root / folder / name).write_text(json.dumps(inputs | {"cases": cases}))


def test_corrections_and_the_faded_margin_count_together(tmp_path: Path) -> None:
    _full_dossier(tmp_path, "ABC-2026-12-23")
    [entry] = read_entries(tmp_path)
    assert entry.corrected is None
    folder = tmp_path / "ABC-2026-12-23"
    (folder / "corrections.json").write_text(json.dumps({"claims": 30, "why": "x"}))
    (folder / "margins.json").write_text(json.dumps({"five_year_average": 0.1}))
    [entry] = read_entries(tmp_path)
    assert entry.base == 0.12
    # Margin 20 % fades to 15 %: 75 of value + 7.5 earned - 30 owed; the stress case ends at 10 %.
    assert entry.corrected == pytest.approx((-0.475, -0.75))


def test_the_page_counts_who_still_passes_with_every_correction() -> None:
    page = render(
        [
            _entry(0.2, 0.0, symbol="AAA", halfway=0.12, corrected=(0.11, -0.05)),
            _entry(0.2, 0.0, symbol="BBB", halfway=0.12, corrected=(0.09, -0.05)),
            _entry(0.2, 0.0, symbol="CCC", halfway=0.12, corrected=(0.11, -0.12)),
            _entry(0.2, 0.0, symbol="DDD"),
        ]
    )
    assert "1 of the 3" in page
    assert "| +9.0 % / \N{MINUS SIGN}5.0 % |" in page
    assert "| **+11.0 % / \N{MINUS SIGN}5.0 %** |" in page
    assert "| +11.0 % / \N{MINUS SIGN}12.0 % |" in page
    assert page.count("not known") == 2


def test_the_page_compares_shares_with_a_treasury_note() -> None:
    page = render([_entry(0.2, -0.05)])
    assert "3-year Treasury note" in page
    assert "FINDING-604" in page


def test_the_committed_page_matches_the_dossiers() -> None:
    expected = render(read_entries(EQUITY))
    assert (EQUITY / "SHORTLIST.md").read_text() == expected, (
        "Run: PYTHONPATH=. uv run python scripts/company_dossier.py shortlist ../docs/equity"
    )
