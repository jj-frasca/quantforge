"""ADR-449 §2: one source per name, identity by adjusted-close ratio, coverage-based choice."""

from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.research.cross_sectional import cohort_sources as cs

LABELS = ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17"]


def _rows(*pairs: tuple[str, float | None]) -> list[dict[str, Any]]:
    return [{"date": d, "close": v, "adj_close": v, "div": 0.0, "split": 0.0} for d, v in pairs]


def test_align_given_full_rows_returns_label_ordered_adj_closes() -> None:
    rows = _rows(
        ("2026-12-15", 11.0), ("2026-12-14", 10.0), ("2026-12-16", 12.0), ("2026-12-17", 13.0)
    )
    assert cs.align(rows, LABELS) == [10.0, 11.0, 12.0, 13.0]


def test_align_given_missing_labels_pads_with_none() -> None:
    rows = _rows(("2026-12-14", 10.0), ("2026-12-16", 12.0))
    assert cs.align(rows, LABELS) == [10.0, None, 12.0, None]


def test_align_given_nan_or_null_adj_close_maps_to_none() -> None:
    rows = _rows(("2026-12-14", 10.0), ("2026-12-15", float("nan")), ("2026-12-16", None))
    assert cs.align(rows, LABELS) == [10.0, None, None, None]


def test_align_given_first_bar_after_entry_counts_as_no_rows() -> None:
    assert cs.align(_rows(("2026-12-15", 11.0), ("2026-12-16", 12.0)), LABELS) is None
    assert cs.align([], LABELS) is None
    assert cs.align(_rows(("2026-12-14", None), ("2026-12-15", 11.0)), LABELS) is None


def test_align_given_bar_off_the_sealed_labels_rejects_the_source() -> None:
    assert cs.align(_rows(("2026-12-14", 10.0), ("2026-12-19", 12.0)), LABELS) is None


def test_align_given_non_positive_price_rejects_the_source() -> None:
    assert cs.align(_rows(("2026-12-14", 10.0), ("2026-12-15", 0.0)), LABELS) is None


def test_identity_ok_given_uniform_rescale_from_split_or_dividend_passes() -> None:
    ref = [10.0, 11.0, 12.0, None]
    split_adjusted = [10.0 / 3, 11.0 / 3, 12.0 / 3, 4.1]
    assert cs.identity_ok(ref, split_adjusted)


def test_identity_ok_given_reused_ticker_path_fails() -> None:
    assert not cs.identity_ok([10.0, 11.0, 12.0, 13.0], [10.0, 11.0, 30.0, 31.0])


def test_identity_ok_boundary_is_two_percent() -> None:
    assert cs.identity_ok([10.0, 10.0], [10.0, 10.2])
    assert not cs.identity_ok([10.0, 10.0], [10.0, 10.21])


def test_choose_given_no_sources_returns_none_for_cash_from_entry() -> None:
    assert cs.choose(None, [None, None]).series is None


def test_choose_given_no_custody_accepts_window_on_first_bar_rule() -> None:
    window = [10.0, 11.0, 12.0, 13.0]
    assert cs.choose(window, []).series == window


def test_choose_prefers_latest_last_label_over_window() -> None:
    custody = [10.0, 11.0, 12.0, 13.0]
    window = [10.0, 11.0, None, None]
    assert cs.choose(window, [None, custody]).series == custody


def test_choose_ties_go_to_window_then_later_custody() -> None:
    early = [10.0, 11.0, None, None]
    late = [10.0, 11.0, 11.5, None]
    window = [20.0, 22.0, 23.0, None]
    assert cs.choose(window, [early, late]).series is window
    late_b = [5.0, 5.5, 5.75, None]
    assert cs.choose(None, [early, late, late_b]).series is late_b


def test_choose_reference_is_earliest_custody_and_rejects_inconsistent_window() -> None:
    ref = [10.0, 11.0, 12.0, None]
    window = [10.0, 11.0, 30.0, 31.0]
    assert cs.choose(window, [ref]).series == ref


def test_choose_rejects_later_custody_that_fails_identity_against_reference() -> None:
    ref = [10.0, 11.0, None, None]
    impostor = [10.0, 25.0, 26.0, 27.0]
    assert cs.choose(None, [ref, impostor]).series == ref


def test_choose_given_window_failed_and_custody_shows_stopped_trading_uses_custody() -> None:
    custody = [10.0, 11.0, None, None]
    assert cs.choose(None, [custody], window_failed=True, custody_last_label=2).series == custody


def test_choose_given_window_failed_and_name_live_in_custody_returns_stale_custody() -> None:
    custody = [10.0, 11.0, 12.0, None]
    choice = cs.choose(None, [custody], window_failed=True, custody_last_label=2)
    assert choice == cs.Choice(custody, "stale-custody", 2)


def test_choose_given_window_failed_and_no_custody_rows_is_cash_from_entry() -> None:
    assert cs.choose(None, [None], window_failed=True, custody_last_label=2) == cs.Choice(
        None, "cash-from-entry", None
    )
    assert (
        cs.choose(None, [], window_failed=True, custody_last_label=None).kind == "cash-from-entry"
    )


def test_choose_kinds_for_window_and_custody() -> None:
    window = [10.0, 11.0, 12.0, 13.0]
    assert cs.choose(window, []) == cs.Choice(window, "window", 3)
    custody = [10.0, 11.0, None, None]
    assert cs.choose(None, [custody], window_failed=True, custody_last_label=2) == cs.Choice(
        custody, "custody", 1
    )
    assert cs.choose(None, [None, None]) == cs.Choice(None, "cash-from-entry", None)


def test_identity_spread_reports_max_over_min_ratio_or_none() -> None:
    assert cs.identity_spread([10.0, 10.0], [10.0, 10.5]) == pytest.approx(1.05)
    assert cs.identity_spread([10.0, None], [None, 10.0]) is None


def test_cohort_unevaluable_thresholds() -> None:
    assert not cs.cohort_unevaluable(cash_selected=2, cash_eligible=5)
    assert cs.cohort_unevaluable(cash_selected=3, cash_eligible=3)
    assert cs.cohort_unevaluable(cash_selected=0, cash_eligible=6)


def test_choose_selection_never_depends_on_price_level() -> None:
    a = [10.0, 11.0, 12.0, None]
    b = [100.0, 110.0, 120.0, None]
    assert cs.choose(b, [a]).series is b
    assert cs.choose(a, [b]).series is a


@settings(max_examples=60, deadline=None)
@given(
    base=st.lists(st.floats(min_value=1.0, max_value=500.0), min_size=2, max_size=8),
    scale=st.floats(min_value=0.01, max_value=100.0),
)
def test_identity_ok_is_invariant_to_any_uniform_rescale(base: list[float], scale: float) -> None:
    scaled: list[float | None] = [v * scale for v in base]
    original: list[float | None] = list(base)
    assert cs.identity_ok(original, scaled)


def test_choose_custody_chosen_over_identity_failed_window_for_live_name_is_stale() -> None:
    custody = [10.0, 11.0, 12.0, None]
    impostor_window = [10.0, 30.0, 31.0, 32.0]
    choice = cs.choose(impostor_window, [custody], custody_last_label=2)
    assert choice == cs.Choice(custody, "stale-custody", 2)
    stopped = [10.0, 11.0, None, None]
    assert cs.choose(impostor_window, [stopped], custody_last_label=2).kind == "custody"
