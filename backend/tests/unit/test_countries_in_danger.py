"""Countries in the news for danger (ADR-554), on made-up counts and returns."""

import numpy as np
import pandas as pd
import pytest

from app.research.lab.countries_in_danger import START, look, positions
from app.research.lab.countries_on_top import END, SIZE

MONTHS = pd.period_range("1985-01", END, freq="M")
RANDOM = np.random.default_rng(2)
NAMES = [f"C{number:02d}" for number in range(16)]
DANGER = pd.DataFrame(
    np.exp(RANDOM.normal(0.0, 0.1, (len(MONTHS), 16)).cumsum(axis=0)), index=MONTHS, columns=NAMES
)
BILLS = pd.Series(0.002, index=MONTHS)
MARKET = pd.Series(RANDOM.normal(0.008, 0.04, len(MONTHS)), index=MONTHS)


def _countries(edge: float) -> pd.DataFrame:
    """Countries that earn `edge` more after they were chosen, and less after they were owed."""
    noise = np.random.default_rng(9).normal(0.006, 0.04, DANGER.shape)
    return edge * np.sign(positions(DANGER).shift(1).fillna(0.0)) + noise


def test_the_third_with_the_largest_rise_is_held_and_the_smallest_owed() -> None:
    danger = pd.DataFrame(1.0, index=MONTHS, columns=NAMES)
    danger += np.arange(16) * 1e-6
    danger.loc["2000-06", NAMES[3]] = 5.0
    parts = positions(danger)
    # June's count is known in July.
    assert parts.loc["2000-07", NAMES[3]] == pytest.approx(SIZE / 10)
    changed = parts.loc["2000-07"].ne(parts.loc["2000-06"])
    assert changed[NAMES[3]] and not parts.loc["2000-06", NAMES[3]] > 0
    known = parts.loc[START - 1 :]
    np.testing.assert_allclose(known.sum(axis=1), 0.0, atol=1e-12)
    np.testing.assert_allclose(known.abs().sum(axis=1), SIZE)


def test_an_edge_is_found_and_noise_is_not() -> None:
    result = look(MARKET, BILLS, _countries(0.01), DANGER)
    assert (result.start, result.end) == (str(START), str(END))
    assert result.ideas["countries_in_danger"].supported
    noise = look(MARKET, BILLS, _countries(0.0), DANGER)
    assert not noise.ideas["countries_in_danger"].supported


def test_a_later_count_never_changes_an_earlier_choice() -> None:
    changed = DANGER.copy()
    changed.loc["2010":] *= np.arange(1, 17)
    before, after = (positions(data).loc[:"2010-01"] for data in (DANGER, changed))
    pd.testing.assert_frame_equal(before, after)


def test_bad_data_is_refused() -> None:
    returns = _countries(0.0)
    with pytest.raises(ValueError, match="differ"):
        look(MARKET, BILLS, returns[NAMES[::-1]], DANGER)
    with pytest.raises(ValueError, match="cover"):
        look(MARKET, BILLS, returns.drop(pd.Period("2001-05", "M")), DANGER)
    with pytest.raises(ValueError, match="no count"):
        look(MARKET, BILLS, returns, DANGER.loc["1990":])
    empty = DANGER.copy()
    empty.loc[:"1995", NAMES[0]] = 0.0
    with pytest.raises(ValueError, match="never"):
        look(MARKET, BILLS, returns, empty)
