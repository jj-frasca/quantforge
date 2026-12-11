import hashlib
from collections.abc import Mapping

import pytest

from app.research.cross_sectional.wikipedia_membership import (
    apply_overrides,
    parse_snapshot,
    read_pinned,
    resolve_ciks,
)


def _extra(symbol_cell: str) -> str:
    return f"|-\n{symbol_cell}\n|[[Cboe]]|| Financials || 2017-03-01 || 0000001234\n"


def _link_row(symbol: str, link: str, cell: str | None) -> str:
    tail = f" || 2016-12-02 || {cell}" if cell else ""
    return (
        f"|-\n|\t{{{{NyseSymbol|{symbol}}}}}\t||\t[[Co {symbol}]]\t||\t"
        f"[https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={link} reports]"
        f"\t||\tHealth Care{tail}\n"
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


def _core(row: Mapping[str, str | None]) -> dict[str, str | None]:
    return {k: row[k] for k in ("symbol", "cik", "name", "problem")}


def test_parse_snapshot_reads_ticker_and_cik_inside_the_component_section_only() -> None:
    rows = parse_snapshot(_page(SYMBOLS))
    assert len(rows) == 500
    assert _core(rows[0]) == {
        "symbol": "T000",
        "cik": "0000000001",
        "name": "Co T000",
        "problem": None,
    }
    assert rows[0]["venue"] == "NyseSymbol"
    assert rows[0]["token"] == "T000"
    assert {"ZZZ", "OLD"}.isdisjoint(r["symbol"] for r in rows)


def test_parse_snapshot_reads_nasdaq_template_and_missing_cik() -> None:
    rows = parse_snapshot(_page(SYMBOLS, cik=False, template="NasdaqSymbol"))
    assert _core(rows[0]) == {"symbol": "T000", "cik": None, "name": "Co T000", "problem": None}


def test_parse_snapshot_recognises_bzx_link_in_the_symbol_cell() -> None:
    page = _page(SYMBOLS[:499]).replace(
        "|}\n==Recent", _extra("|{{BZX link|CBOE}}") + "|}\n==Recent"
    )
    row = parse_snapshot(page)[-1]
    assert _core(row) == {"symbol": "CBOE", "cik": "0000001234", "name": "Cboe", "problem": None}
    assert row["venue"] == "BZX link"


def test_parse_snapshot_keeps_unknown_venue_markup_as_an_unresolved_row() -> None:
    page = _page(SYMBOLS[:499]).replace("|}\n==Recent", _extra("|{{Other|XYZ}}") + "|}\n==Recent")
    rows = parse_snapshot(page)
    assert len(rows) == 500
    assert _core(rows[-1]) == {
        "symbol": "UNPARSED:{{Other|XYZ}}",
        "cik": None,
        "name": "Cboe",
        "problem": "unknown symbol markup",
    }
    assert "XYZ" not in {r["symbol"] for r in rows}


def test_parse_snapshot_ignores_wikitext_comments_because_they_do_not_render() -> None:
    page = _page(SYMBOLS[:499]).replace(
        "|}\n==Recent",
        _extra("|{{NyseSymbol|BRK.B}} <!-- DO NOT CHANGE | 0000009999 -->") + "|}\n==Recent",
    )
    row = parse_snapshot(page)[-1]
    assert (row["symbol"], row["cik"], row["problem"]) == ("BRK.B", "0000001234", None)


def test_parse_snapshot_never_reads_a_template_outside_the_symbol_cell() -> None:
    page = _page(SYMBOLS[:499]).replace(
        "|}\n==Recent", "|-\n|plain text||{{NyseSymbol|XYZ}} || 0000001234\n|}\n==Recent"
    )
    rows = parse_snapshot(page)
    assert rows[-1]["symbol"] == "UNPARSED:plain text"
    assert rows[-1]["problem"] == "unknown symbol markup"
    assert "XYZ" not in {r["symbol"] for r in rows}


def test_parse_snapshot_ignores_templates_in_the_changes_table_only() -> None:
    page = _page(SYMBOLS).replace(
        "|{{NyseSymbol|OLD}}", "|{{NyseSymbol|OLD}}\n|-\n|{{BZX link|NEW}} || 0000000998"
    )
    symbols = {r["symbol"] for r in parse_snapshot(page)}
    assert {"OLD", "NEW"}.isdisjoint(symbols)


def test_parse_snapshot_skips_header_rows_and_separator_attributes() -> None:
    page = _page(SYMBOLS).replace(
        '{| class="wikitable"\n',
        '{| class="wikitable"\n|- class="is-sticky"\n![[Ticker symbol|Symbol]]\n! Security\n',
    )
    page = page.replace("|-\n|{{NyseSymbol|T001}}", '|- class="x"\n|{{NyseSymbol|T001}}')
    rows = parse_snapshot(page)
    assert len(rows) == 500
    assert rows[1]["symbol"] == "T001"


@pytest.mark.parametrize("token", ["BRKb", "brk", "1AB"])
def test_parse_snapshot_keeps_unrecognised_tokens_unresolved_without_uppercasing(
    token: str,
) -> None:
    page = _page(SYMBOLS[:499]).replace(
        "|}\n==Recent", _extra(f"|{{{{NyseSymbol|{token}}}}}") + "|}\n==Recent"
    )
    row = parse_snapshot(page)[-1]
    assert _core(row) == {
        "symbol": f"UNPARSED:{token}",
        "cik": None,
        "name": "Cboe",
        "problem": "unrecognised ticker token",
    }
    assert row["token"] == token
    assert row["cell_cik"] == "0000001234"


def test_parse_snapshot_keeps_both_cik_sources_and_unresolves_a_conflict() -> None:
    agree = _link_row("AGR", "0000000777", "0000000777")
    only_link = _link_row("LNK", "0000000777", None)
    conflict = _link_row("EVHC", "0001678531", "0000895930")
    page = _page(SYMBOLS[:497]).replace(
        "|}\n==Recent", agree + only_link + conflict + "|}\n==Recent"
    )
    rows = {r["symbol"]: r for r in parse_snapshot(page)}
    assert _core(rows["AGR"])["cik"] == "0000000777"
    assert rows["LNK"]["cik"] == "0000000777"
    assert (rows["LNK"]["link_cik"], rows["LNK"]["cell_cik"]) == ("0000000777", None)
    assert _core(rows["EVHC"]) == {
        "symbol": "EVHC",
        "cik": None,
        "name": "Co EVHC",
        "problem": "cik conflict",
    }
    assert (rows["EVHC"]["link_cik"], rows["EVHC"]["cell_cik"]) == ("0001678531", "0000895930")


def test_parse_snapshot_ticker_only_link_is_not_a_cik() -> None:
    page = _page(SYMBOLS[:499]).replace(
        "|}\n==Recent", _link_row("EVHC", "EVHC", "0000895930") + "|}\n==Recent"
    )
    row = parse_snapshot(page)[-1]
    assert (row["link_cik"], row["cell_cik"], row["cik"]) == (None, "0000895930", "0000895930")


def _override(token: str, symbol: str, cik: str, revid: int = 7) -> dict[str, str | int]:
    return {"year": 2011, "revid": revid, "token": token, "symbol": symbol, "cik": cik}


def test_apply_overrides_maps_a_dated_token_and_marks_it() -> None:
    page = _page(SYMBOLS[:499]).replace(
        "|}\n==Recent", _extra("|{{NyseSymbol|BRKb}}") + "|}\n==Recent"
    )
    rows = apply_overrides(
        parse_snapshot(page), revid=7, overrides=[_override("BRKb", "BRK.B", "0001067983")]
    )
    assert _core(rows[-1]) == {
        "symbol": "BRK.B",
        "cik": "0001067983",
        "name": "Cboe",
        "problem": None,
    }
    assert rows[-1]["override"] == "dated override"
    assert resolve_ciks(rows, [], {})["BRK.B"] == ("0001067983", "dated override")


def test_apply_overrides_resolves_a_cik_conflict() -> None:
    page = _page(SYMBOLS[:499]).replace(
        "|}\n==Recent", _link_row("EVHC", "0001678531", "0000895930") + "|}\n==Recent"
    )
    rows = apply_overrides(
        parse_snapshot(page), revid=7, overrides=[_override("EVHC", "EVHC", "0001678531")]
    )
    assert (rows[-1]["cik"], rows[-1]["problem"]) == ("0001678531", None)


def test_apply_overrides_refuses_wrong_revision_and_unmatched_token() -> None:
    rows = parse_snapshot(_page(SYMBOLS))
    with pytest.raises(ValueError, match="revision"):
        apply_overrides(rows, revid=8, overrides=[_override("T000", "T000", "0000000001")])
    with pytest.raises(ValueError, match="matches 0"):
        apply_overrides(rows, revid=7, overrides=[_override("NOPE", "NOPE", "0000000001")])


def test_resolve_ciks_never_fills_a_problem_row() -> None:
    rows = [
        {
            **_row("UNPARSED:BRKb", None, "Berkshire Hathaway"),
            "problem": "unrecognised ticker token",
        },
        {**_row("EVHC", None, "Envision"), "problem": "cik conflict"},
    ]
    rows_2014 = [_row("UNPARSED:BRKb", "0000000001", "Berkshire Hathaway")]
    hand = {"EVHC": "0000000002"}
    assert resolve_ciks(rows, rows_2014, hand) == {
        "UNPARSED:BRKb": (None, "unrecognised ticker token"),
        "EVHC": (None, "cik conflict"),
    }


def test_parse_snapshot_accepts_lowercase_heading_and_selected_changes() -> None:
    page = (
        _page(SYMBOLS)
        .replace("S&P 500 Component Stocks", "S&P 500 component stocks")
        .replace("Recent changes", "Selected changes")
    )
    assert len(parse_snapshot(page)) == 500


@pytest.mark.parametrize("n", [489, 511])
def test_parse_snapshot_refuses_counts_outside_490_to_510(n: int) -> None:
    with pytest.raises(ValueError, match="data rows"):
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
