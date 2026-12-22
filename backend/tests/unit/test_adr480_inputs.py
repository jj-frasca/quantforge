"""ADR-479 steps as a monthly total-return panel for ADR-454's account (ADR-480 §2)."""

import pandas as pd
import pytest

from app.data.total_returns import Step
from app.research.cross_sectional.adr480_inputs import month_end, total_return_panel


def _step(after: str, by: str, gross: float | None, *, ending: bool = False) -> Step:
    span = (int(by[:4]) - int(after[:4])) * 12 + int(by[5:]) - int(after[5:])
    flags = ("gap",) if span > 1 and not ending else ()
    return Step("k", after, by, span, gross, 1.0, 0.0, 0.0, ending, flags)


def test_steps_compound_into_a_total_return_index_from_one() -> None:
    panel = total_return_panel(
        {"k": [_step("2012-06", "2012-07", 0.1), _step("2012-07", "2012-08", -0.5)]}
    )
    assert panel.prices["k"].tolist() == pytest.approx([1.0, 1.1, 0.55])
    assert panel.prices.index[0] == month_end("2012-06")


def test_a_gap_is_carried_flat_and_booked_in_its_by_month() -> None:
    panel = total_return_panel({"k": [_step("2012-06", "2012-09", 0.2)]})
    assert panel.prices["k"].tolist() == pytest.approx([1.0, 1.0, 1.0, 1.2])
    assert panel.carried == {("k", 2013): 2}


def test_an_ending_inside_the_year_is_the_last_return_and_reinvested_that_month() -> None:
    steps = [_step("2012-06", "2012-07", 0.1), _step("2012-07", "2012-09", 0.05, ending=True)]
    panel = total_return_panel({"k": steps})
    event = panel.events["k"]
    # Carried flat through August, the ending is booked in September and reinvested then.
    assert event.last_close == month_end("2012-08")
    assert event.delisting_return == pytest.approx(0.05)
    assert panel.prices["k"].loc[month_end("2012-08")] == pytest.approx(1.1)
    assert panel.prices["k"].loc[month_end("2012-09") :].isna().all()
    assert panel.carried == {("k", 2013): 1}
    assert panel.fallbacks == []


def test_an_ending_after_the_years_june_falls_back_to_the_last_mark() -> None:
    """Coca-Cola Enterprises: last mark April 2016, valued July 2016, after the 2016 June."""
    steps = [_step("2016-03", "2016-04", 0.02), _step("2016-04", "2016-07", 0.3, ending=True)]
    panel = total_return_panel({"k": steps})
    event = panel.events["k"]
    assert event.last_close == month_end("2016-04")
    assert event.delisting_return is None
    assert panel.prices["k"].loc[month_end("2016-04")] == pytest.approx(1.02)
    assert panel.fallbacks == ["k"]
    # The month after the last mark earns an assumed zero, so it counts as carried (§2.6).
    assert panel.carried == {("k", 2016): 1}


def test_an_unpriced_ending_falls_back_to_the_last_mark() -> None:
    steps = [_step("2012-06", "2012-07", 0.1), _step("2012-07", "2012-08", None, ending=True)]
    panel = total_return_panel({"k": steps})
    assert panel.events["k"] == panel.events["k"].__class__(month_end("2012-07"), None)
    assert panel.prices["k"].loc[month_end("2012-07")] == pytest.approx(1.1)
    assert panel.fallbacks == ["k"]


def test_a_class_without_an_ending_has_no_event_so_the_account_refuses_its_missing_price() -> None:
    panel = total_return_panel(
        {"k": [_step("2012-06", "2012-07", 0.1)], "j": [_step("2012-06", "2012-09", 0.0)]}
    )
    assert "k" not in panel.events
    assert panel.prices["k"].loc[month_end("2012-08") :].isna().all()


def test_a_step_without_a_return_that_is_not_an_ending_refuses() -> None:
    with pytest.raises(ValueError, match="no computed return"):
        total_return_panel({"k": [_step("2012-06", "2012-07", None)]})


def test_the_index_is_every_month_end_in_order() -> None:
    panel = total_return_panel({"k": [_step("2012-11", "2013-02", 0.0)]})
    assert list(panel.prices.index) == [
        month_end(m) for m in ("2012-11", "2012-12", "2013-01", "2013-02")
    ]
    assert isinstance(panel.prices.index, pd.DatetimeIndex)


def test_a_fallback_never_removes_a_june_formation_price() -> None:
    steps = [_step("2012-05", "2012-06", 0.1), _step("2012-06", "2012-07", None, ending=True)]
    panel = total_return_panel({"k": steps})
    assert panel.prices["k"].loc[month_end("2012-06")] == pytest.approx(1.1)
    assert panel.events["k"] == panel.events["k"].__class__(month_end("2012-06"), None)
    assert panel.fallbacks == ["k"]


def test_the_panel_drives_adr454s_account_unchanged() -> None:
    from app.research.cross_sectional.preregistered_account import annual_buy_and_hold_returns

    steps = {
        "a": [_step("2012-06", "2012-07", 0.1), _step("2012-07", "2012-08", 0.2, ending=True)],
        "b": [
            _step("2012-06", "2012-07", 0.0),
            _step("2012-07", "2012-08", 0.0),
            _step("2012-08", "2012-09", 0.1),
        ],
    }
    panel = total_return_panel(steps)
    net = annual_buy_and_hold_returns(
        panel.prices,
        [(month_end("2012-06"), ["a", "b"])],
        cost_rate=0.0,
        terminal_events=panel.events,
    )
    assert net.tolist() == pytest.approx([0.0, 0.05, 1.1 / 2.1 * 0.2, 0.1])


def test_a_held_class_without_an_ending_refuses_in_the_account() -> None:
    from app.research.cross_sectional.preregistered_account import annual_buy_and_hold_returns

    steps = {"a": [_step("2012-06", "2012-07", 0.1)], "b": [_step("2012-06", "2012-08", 0.0)]}
    panel = total_return_panel(steps)
    with pytest.raises(ValueError, match="unexplained missing close"):
        annual_buy_and_hold_returns(
            panel.prices,
            [(month_end("2012-06"), ["a", "b"])],
            cost_rate=0.0,
            terminal_events=panel.events,
        )


def test_month_ends_can_be_the_last_session_of_each_month() -> None:
    """2012-06-30 was a Saturday, so ADR-454's June formation close is 2012-06-29."""
    sessions = pd.bdate_range("2012-06-01", "2012-08-31")
    panel = total_return_panel(
        {"k": [_step("2012-06", "2012-07", 0.1), _step("2012-07", "2012-08", 0.0)]}, sessions
    )
    assert list(panel.prices.index) == [
        pd.Timestamp("2012-06-29"),
        pd.Timestamp("2012-07-31"),
        pd.Timestamp("2012-08-31"),
    ]


def test_a_month_without_a_session_refuses() -> None:
    with pytest.raises(ValueError, match="no session"):
        total_return_panel(
            {"k": [_step("2012-06", "2012-07", 0.1)]}, pd.bdate_range("2012-06-01", "2012-06-30")
        )


def test_carried_share_is_carried_over_held_member_months_per_june_year() -> None:
    from app.research.cross_sectional.adr480_inputs import carried_shares

    steps = {
        "a": [_step("2012-06", "2012-09", 0.0)]
        + [_step(f"2012-{m:02d}", f"2012-{m + 1:02d}", 0.0) for m in range(9, 12)]
        + [_step("2012-12", "2013-06", 0.0)],
        "b": [_step("2012-06", "2012-07", 0.0), _step("2012-07", "2012-08", 0.0, ending=True)],
    }
    panel = total_return_panel(steps)
    shares = carried_shares(panel, [(month_end("2012-06"), ["a", "b"])])
    # a: 12 months held, 2 + 5 carried; b: held to its August ending, nothing carried.
    assert shares == {2013: pytest.approx(7 / (12 + 2))}


def test_a_pending_acquisition_falls_back_to_its_last_mark() -> None:
    """ADR-480 §2.5(b): El Paso has no ending step, but ADR-478 lists it as an acquisition."""
    steps = [_step("2012-03", "2012-04", 0.1), _step("2012-04", "2012-05", 0.02)]
    panel = total_return_panel({"k": steps}, pending_acquisitions={"k"})
    assert panel.events["k"].last_close == month_end("2012-05")
    assert panel.events["k"].delisting_return is None
    assert panel.fallbacks == ["k"]
    assert "k" not in total_return_panel({"k": steps}).events


def test_a_fallback_changes_nothing_at_or_before_its_last_mark() -> None:
    """Dot's paired worlds: a later ending must not change any price a decision could see."""
    path = [_step("2012-06", "2012-07", 0.1), _step("2012-07", "2012-08", -0.05)]
    going = total_return_panel({"k": [*path, _step("2012-08", "2012-09", 0.02)]})
    ending = total_return_panel({"k": [*path, _step("2012-08", "2012-09", None, ending=True)]})
    seen = slice(None, month_end("2012-08"))
    assert ending.prices["k"].loc[seen].tolist() == going.prices["k"].loc[seen].tolist()
    assert ending.events["k"].last_close == month_end("2012-08")


def test_flags_distinguish_booked_steps_from_late_fallback_provenance() -> None:
    def flagged(after: str, by: str, *flags: str, ending: bool = False) -> Step:
        import dataclasses

        return dataclasses.replace(_step(after, by, 0.1, ending=ending), flags=flags)

    first = flagged("2015-12", "2016-01", "large move", "split unconfirmed")
    second = flagged("2016-01", "2016-02", "large move")
    late = flagged("2016-02", "2016-07", "ending after effective month", ending=True)
    panel = total_return_panel({"k": [first, second, late]})
    assert panel.booked_flags == {("k", 2016): ["large move", "split unconfirmed", "large move"]}
    assert panel.fallback_flags == {("k", 2016): ["ending after effective month"]}
    usable = flagged("2016-02", "2016-06", "ending lower bound", ending=True)
    booked = total_return_panel({"k": [first, second, usable]})
    assert booked.booked_flags["k", 2016][-1] == "ending lower bound"
    assert booked.fallback_flags == {}
    pending = total_return_panel({"k": [first, second]}, pending_acquisitions={"k"})
    assert pending.fallbacks == ["k"]
    assert pending.fallback_flags == {}
