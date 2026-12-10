import hashlib

import pytest

from app.research.cross_sectional.wikipedia_membership import (
    parse_snapshot,
    read_pinned,
    resolve_ciks,
)


def _page(symbols: list[str], *, cik: bool = True, template: str = "NyseSymbol") -> str:
    rows = "".join(
        f"|-\n|{{{{{template}|{s}}}}}\n|[[Co {s}]]||Industrials"
        + (f" || 2016-05-13 || {i + 1:010d} || 1985\n" if cik else "\n")
        for i, s in enumerate(symbols)
    )
    return (
        'intro {{NyseSymbol|ZZZ}}\n==S&P 500 Component Stocks ==\n{| class="wikitable"\n'
        + rows
        + "|}\n==Recent changes to the list of S&P 500 Components==\n"
        "|-\n|{{NyseSymbol|OLD}} || 0000000999\n"
    )


SYMBOLS = [f"T{i:03d}" for i in range(500)]


def test_parse_snapshot_reads_ticker_and_cik_inside_the_component_section_only() -> None:
    rows = parse_snapshot(_page(SYMBOLS))
    assert len(rows) == 500
    assert rows[0] == {"symbol": "T000", "cik": "0000000001", "name": "Co T000"}
    assert {"ZZZ", "OLD"}.isdisjoint(r["symbol"] for r in rows)


def test_parse_snapshot_reads_nasdaq_template_and_missing_cik() -> None:
    rows = parse_snapshot(_page(SYMBOLS, cik=False, template="NasdaqSymbol"))
    assert rows[0] == {"symbol": "T000", "cik": None, "name": "Co T000"}


def test_parse_snapshot_ignores_other_templates() -> None:
    page = _page(SYMBOLS[:495]) + ""
    page = page.replace("|}\n==Recent", "|-\n|{{Other|XYZ}}\n|}\n==Recent")
    assert "XYZ" not in {r["symbol"] for r in parse_snapshot(page)}


def test_parse_snapshot_accepts_lowercase_heading_and_selected_changes() -> None:
    page = (
        _page(SYMBOLS)
        .replace("S&P 500 Component Stocks", "S&P 500 component stocks")
        .replace("Recent changes", "Selected changes")
    )
    assert len(parse_snapshot(page)) == 500


@pytest.mark.parametrize("n", [489, 511])
def test_parse_snapshot_refuses_counts_outside_490_to_510(n: int) -> None:
    with pytest.raises(ValueError, match="distinct tickers"):
        parse_snapshot(_page([f"T{i:03d}" for i in range(n)]))


@pytest.mark.parametrize("n", [490, 510])
def test_parse_snapshot_accepts_count_bounds(n: int) -> None:
    assert len(parse_snapshot(_page([f"T{i:03d}" for i in range(n)]))) == n


def test_parse_snapshot_refuses_duplicate_ticker() -> None:
    with pytest.raises(ValueError, match="duplicate"):
        parse_snapshot(_page([*SYMBOLS[:499], "T000"]))


def test_parse_snapshot_refuses_page_without_section() -> None:
    with pytest.raises(ValueError, match="section"):
        parse_snapshot("no table here")


def test_read_pinned_checks_sha256() -> None:
    raw = _page(SYMBOLS).encode()
    assert len(read_pinned(raw, hashlib.sha256(raw).hexdigest())) == 500
    with pytest.raises(ValueError, match="SHA-256"):
        read_pinned(raw, "0" * 64)


def test_parse_snapshot_name_uses_link_display_text() -> None:
    page = _page(SYMBOLS).replace("[[Co T001]]", "[[Some Article|Display Co]]")
    assert parse_snapshot(page)[1]["name"] == "Display Co"


def _row(symbol: str, cik: str | None, name: str) -> dict[str, str | None]:
    return {"symbol": symbol, "cik": cik, "name": name}


def test_resolve_ciks_prefers_own_then_2014_on_name_agreement_then_hand_map() -> None:
    early = [
        _row("OWN", "0000000001", "Own Co"),
        _row("SAME", None, "Same Co., Inc."),
        _row("RENAMED", None, "Old Name Corp"),
        _row("GONE", None, "Gone Inc"),
        _row("NONE", None, "Nobody"),
    ]
    rows_2014 = [
        _row("SAME", "0000000002", "same co inc"),
        _row("RENAMED", "0000000003", "New Name plc"),
    ]
    hand = {"RENAMED": "0000000033", "GONE": "0000000044"}
    resolved = resolve_ciks(early, rows_2014, hand)
    assert resolved == {
        "OWN": ("0000000001", "row"),
        "SAME": ("0000000002", "2014 snapshot, same name"),
        "RENAMED": ("0000000033", "hand map"),
        "GONE": ("0000000044", "hand map"),
        "NONE": (None, "unresolved"),
    }


def test_resolve_ciks_never_borrows_2014_cik_when_names_differ() -> None:
    resolved = resolve_ciks(
        [_row("GAS", None, "NICOR Inc.")], [_row("GAS", "0001004155", "AGL Resources Inc.")], {}
    )
    assert resolved == {"GAS": (None, "unresolved")}
