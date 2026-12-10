from datetime import date

import pandas as pd
import pytest

from app.research.cross_sectional.edgar_delisting import (
    DelistingNotice,
    delisting_notices,
    terminal_event_from_notices,
)


def _subs(forms: list[str], dates: list[str], cik: int = 38074) -> dict[str, object]:
    return {
        "cik": str(cik),
        "filings": {
            "recent": {
                "form": forms,
                "filingDate": dates,
                "accessionNumber": [f"0000000000-14-{i:06d}" for i in range(len(forms))],
            }
        },
    }


def test_delisting_notices_keep_form_25_and_25_nse_only() -> None:
    subs = _subs(
        ["10-K", "25-NSE", "15-12B", "25", "25-NSE/A"],
        ["2014-02-01", "2014-07-02", "2014-07-15", "2013-01-10", "2014-07-09"],
    )
    notices = delisting_notices(subs)
    assert notices == [
        DelistingNotice("0000038074", "25", date(2013, 1, 10), "0000000000-14-000003"),
        DelistingNotice("0000038074", "25-NSE", date(2014, 7, 2), "0000000000-14-000001"),
    ]


def test_delisting_notices_empty_submissions_give_none() -> None:
    assert delisting_notices({}) == []
    assert delisting_notices(_subs([], [])) == []


def test_delisting_notices_reject_misaligned_columns() -> None:
    subs = _subs(["25"], ["2014-07-02"])
    subs["filings"]["recent"]["form"].append("25-NSE")  # type: ignore[index]
    with pytest.raises(ValueError, match="aligned"):
        delisting_notices(subs)


NOTICES = [DelistingNotice("0000038074", "25-NSE", date(2014, 7, 2), "a")]


@pytest.mark.parametrize(
    ("last_close", "found"),
    [
        ("2014-07-01", True),  # exchange notice the next day
        ("2014-06-25", True),  # +7 days, inclusive
        ("2014-06-24", False),  # +8 days
        ("2014-08-01", True),  # issuer notice 30 days before, inclusive
        ("2014-08-02", False),
    ],
)
def test_terminal_event_window_is_minus_30_to_plus_7_days(last_close: str, found: bool) -> None:
    event = terminal_event_from_notices(NOTICES, pd.Timestamp(last_close))
    assert (event is not None) is found
    if event is not None:
        assert event.last_close == pd.Timestamp(last_close)
        assert event.delisting_return is None


def test_terminal_event_without_notice_is_none() -> None:
    assert terminal_event_from_notices([], pd.Timestamp("2014-07-01")) is None
