import pytest

from app.research.cross_sectional.snapshot_members import SnapshotMembers, members_from_snapshot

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
    assert built.unknown_sic_share == pytest.approx(1 / 3)
    assert built.unpriced_share == pytest.approx(1 / 3)


def test_shares_use_the_original_snapshot_denominator() -> None:
    built = members_from_snapshot(ROWS, cik_map={}, sic_by_cik={}, dollar_volume={})
    assert built.unresolved_share == pytest.approx(0.5)
    assert built.unknown_sic_share == pytest.approx(0.5)
    assert built.unpriced_share == 0.0


def test_members_reject_duplicate_symbols() -> None:
    with pytest.raises(ValueError):
        members_from_snapshot(ROWS + ROWS[:1], cik_map={}, sic_by_cik={}, dollar_volume={})


@pytest.mark.parametrize("volume", [float("nan"), float("inf"), 0.0, -1.0])
def test_unusable_formation_volume_counts_as_unpriced(volume: float) -> None:
    built = members_from_snapshot(
        ROWS[:1],
        cik_map={},
        sic_by_cik={"0000000001": 3571},
        dollar_volume={"AAA": volume},
    )
    assert built.members == []
    assert built.unpriced == ["AAA"]


def _build(n: int, unresolved: int, unpriced: int, unknown_sic: int) -> SnapshotMembers:
    rows: list[dict[str, str | None]] = []
    sic: dict[str, int] = {}
    volume: dict[str, float] = {}
    for i in range(n):
        symbol, cik = f"S{i:03d}", f"{i + 1:010d}"
        if i < unresolved:
            rows.append({"symbol": symbol, "cik": None})
            continue
        rows.append({"symbol": symbol, "cik": cik})
        if i < unresolved + unknown_sic:
            continue
        sic[cik] = 2834
        if i >= unresolved + unknown_sic + unpriced:
            volume[symbol] = 1.0
    return members_from_snapshot(rows, cik_map={}, sic_by_cik=sic, dollar_volume=volume)


def test_limits_apply_per_category_not_to_the_total() -> None:
    built = _build(500, unresolved=8, unpriced=8, unknown_sic=3)
    assert built.unresolved_share + built.unpriced_share + built.unknown_sic_share > 0.02
    assert not built.breaches_input_limit


@pytest.mark.parametrize(
    ("unresolved", "unpriced", "breach"),
    [(10, 0, False), (0, 10, False), (11, 0, True), (0, 11, True)],
)
def test_two_percent_limit_is_strictly_greater_than(
    unresolved: int, unpriced: int, breach: bool
) -> None:
    assert _build(500, unresolved, unpriced, 0).breaches_input_limit is breach


@pytest.mark.parametrize(("unknown_sic", "breach"), [(10, False), (11, True)])
def test_unknown_sic_has_its_own_two_percent_limit(unknown_sic: int, breach: bool) -> None:
    # ADR-458 rule 4: stricter SIC timing must not silently enlarge the exclusion.
    assert _build(500, 0, 0, unknown_sic).breaches_input_limit is breach


def test_unknown_sic_reasons_default_to_no_record() -> None:
    built = members_from_snapshot(
        [*ROWS[:1], *ROWS[2:3], EXTRA],
        cik_map={},
        sic_by_cik={},
        dollar_volume={},
        sic_unknown_reason={"0000000003": "conflict", "0000000005": "lag_only"},
    )
    assert built.unknown_sic_reasons == {
        "AAA": "no_record",
        "CCC": "conflict",
        "EEE": "lag_only",
    }
