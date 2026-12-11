from datetime import date

import pandas as pd
import pytest

from app.research.cross_sectional.edgar_delisting import (
    DelistingNotice,
    NoticeReview,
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
SEC = "0000038074:KRFT"
EVIDENCE = ("https://www.sec.gov/Archives/edgar/data/38074/a.htm",)


def _terminal(day: str, accession: str = "a", security: str = SEC) -> NoticeReview:
    return NoticeReview(accession, security, "terminal", date.fromisoformat(day), EVIDENCE)


def _reviews(*rows: NoticeReview) -> dict[tuple[str, str], NoticeReview]:
    return {(r.accession, r.security): r for r in rows}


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
    event = terminal_event_from_notices(
        NOTICES, pd.Timestamp(last_close), security=SEC, reviews=_reviews(_terminal(last_close))
    )
    assert (event is not None) is found
    if event is not None:
        assert event.last_close == pd.Timestamp(last_close)
        assert event.delisting_return is None


def test_terminal_event_without_notice_is_none() -> None:
    assert (
        terminal_event_from_notices([], pd.Timestamp("2014-07-01"), security=SEC, reviews={})
        is None
    )


def test_terminal_event_given_unreviewed_in_window_notice_refuses() -> None:
    with pytest.raises(ValueError, match="unreviewed"):
        terminal_event_from_notices(NOTICES, pd.Timestamp("2014-07-01"), security=SEC, reviews={})


def test_terminal_event_given_review_for_sibling_class_only_refuses() -> None:
    sibling = _terminal("2014-07-01", security="0000038074:KRFT.A")
    with pytest.raises(ValueError, match="unreviewed"):
        terminal_event_from_notices(
            NOTICES, pd.Timestamp("2014-07-01"), security=SEC, reviews=_reviews(sibling)
        )


def test_terminal_event_given_transfer_review_is_none() -> None:
    transfer = NoticeReview(
        "a", SEC, "transfer", date(2014, 7, 2), EVIDENCE, successor="NASDAQ:KRFT"
    )
    event = terminal_event_from_notices(
        NOTICES, pd.Timestamp("2014-07-01"), security=SEC, reviews=_reviews(transfer)
    )
    assert event is None


def test_terminal_event_given_other_class_review_is_none() -> None:
    other = NoticeReview("a", SEC, "other_class", date(2014, 7, 12), EVIDENCE)
    event = terminal_event_from_notices(
        NOTICES, pd.Timestamp("2014-07-01"), security=SEC, reviews=_reviews(other)
    )
    assert event is None


@pytest.mark.parametrize("reviewed_day", ["2014-06-30", "2014-07-02"])
def test_terminal_event_given_last_trading_day_off_by_one_refuses(reviewed_day: str) -> None:
    with pytest.raises(ValueError, match="last trading day"):
        terminal_event_from_notices(
            NOTICES,
            pd.Timestamp("2014-07-01"),
            security=SEC,
            reviews=_reviews(_terminal(reviewed_day)),
        )


def test_terminal_event_given_terminal_and_transfer_reviews_refuses() -> None:
    notices = [*NOTICES, DelistingNotice("0000038074", "25", date(2014, 6, 20), "b")]
    transfer = NoticeReview("b", SEC, "transfer", date(2014, 6, 30), EVIDENCE, successor="X:Y")
    with pytest.raises(ValueError, match="conflict"):
        terminal_event_from_notices(
            notices,
            pd.Timestamp("2014-07-01"),
            security=SEC,
            reviews=_reviews(_terminal("2014-07-01"), transfer),
        )


def test_terminal_event_ignores_reviews_of_out_of_window_notices() -> None:
    stale = DelistingNotice("0000038074", "25", date(2013, 1, 10), "old")
    event = terminal_event_from_notices(
        [stale, *NOTICES],
        pd.Timestamp("2014-07-01"),
        security=SEC,
        reviews=_reviews(_terminal("2014-07-01")),
    )
    assert event is not None


@pytest.mark.parametrize(
    ("kind", "successor", "evidence", "match"),
    [
        ("terminal", None, (), "evidence"),
        ("delisted", None, EVIDENCE, "kind"),
        ("transfer", None, EVIDENCE, "successor"),
        ("terminal", "NASDAQ:KRFT", EVIDENCE, "successor"),
    ],
)
def test_notice_review_given_malformed_fields_raises(
    kind: str, successor: str | None, evidence: tuple[str, ...], match: str
) -> None:
    with pytest.raises(ValueError, match=match):
        NoticeReview("a", SEC, kind, date(2014, 7, 1), evidence, successor=successor)  # type: ignore[arg-type]
