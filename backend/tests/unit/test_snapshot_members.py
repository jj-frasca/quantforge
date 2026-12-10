import pytest

from app.research.cross_sectional.snapshot_members import members_from_snapshot

ROWS: list[dict[str, str | None]] = [
    {"symbol": "AAA", "cik": "0000000001"},
    {"symbol": "BBB", "cik": None},
    {"symbol": "CCC", "cik": "0000000003"},
    {"symbol": "DDD", "cik": None},
]


def test_members_use_row_cik_then_map_and_attach_sic_and_volume() -> None:
    built = members_from_snapshot(
        ROWS,
        cik_map={"BBB": "0000000002"},
        sic_by_cik={"0000000001": 3571, "0000000002": 6022, "0000000003": 2834},
        dollar_volume={"AAA": 5.0, "BBB": 1.0, "CCC": 2.0},
    )
    assert [(m.symbol, m.cik, m.sic, m.dollar_volume) for m in built.members] == [
        ("AAA", "0000000001", 3571, 5.0),
        ("BBB", "0000000002", 6022, 1.0),
        ("CCC", "0000000003", 2834, 2.0),
    ]
    assert built.unresolved_cik == ["DDD"]
    assert built.unpriced == []
    assert built.unknown_sic == []


EXTRA: dict[str, str | None] = {"symbol": "EEE", "cik": "0000000005"}


def test_members_without_sic_or_formation_price_are_dropped_and_counted() -> None:
    built = members_from_snapshot(
        [*ROWS[:1], *ROWS[2:3], EXTRA],
        cik_map={},
        sic_by_cik={"0000000001": 3571, "0000000005": 1311},
        dollar_volume={"AAA": 5.0, "CCC": 1.0},
    )
    assert [m.symbol for m in built.members] == ["AAA"]
    assert built.unknown_sic == ["CCC"]
    assert built.unpriced == ["EEE"]
    assert built.dropped_share == pytest.approx(2 / 3)


def test_dropped_share_reports_fraction_of_snapshot() -> None:
    built = members_from_snapshot(ROWS, cik_map={}, sic_by_cik={}, dollar_volume={})
    assert built.dropped_share == pytest.approx(1.0)


def test_members_reject_duplicate_symbols() -> None:
    with pytest.raises(ValueError):
        members_from_snapshot(ROWS + ROWS[:1], cik_map={}, sic_by_cik={}, dollar_volume={})
