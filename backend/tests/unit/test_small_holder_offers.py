"""The list of new offers that mention holders of fewer than 100 shares, on made-up answers."""

import io
import json
import urllib.request
from typing import Any
from urllib.error import HTTPError

import pytest
from scripts import small_holder_offers as script


def _hit(number: str, name: str, form: str = "SC TO-I", day: str = "2026-12-14") -> dict[str, Any]:
    source = {
        "adsh": number,
        "file_date": day,
        "display_names": [name],
        "form": form,
        "ciks": ["0001819574"],
    }
    return {"_id": f"{number}:offer.htm", "_source": source}


def _answer(*hits: dict[str, Any], total: int | None = None) -> dict[str, Any]:
    return {"hits": {"total": {"value": len(hits) if total is None else total}, "hits": list(hits)}}


BARK = "Bark, Inc.  (BARK)  (CIK 0001819574)"


def test_keeps_new_offers_of_listed_companies_once_and_in_order() -> None:
    first = _hit("0001-26-1", BARK)
    answers = [
        _answer(
            first,
            first,
            _hit("0001-26-2", BARK, form="SC TO-I/A"),
            _hit("0001-26-3", "Ares Core Infrastructure Fund  (CIK 0002031750)"),
            _hit("0001-26-4", "GRAN TIERRA ENERGY INC.  (GTE)  (CIK 0001273441)", day="2026-12-01"),
        ),
        _answer(first),
    ]
    offers = script.listed_offers(answers)
    assert [(offer.day, offer.tickers) for offer in offers] == [
        ("2026-12-01", "GTE"),
        ("2026-12-14", "BARK"),
    ]
    assert offers[1].company == "Bark, Inc."
    assert offers[1].link == "https://www.sec.gov/Archives/edgar/data/1819574/0001261/offer.htm"


def test_an_incomplete_list_is_refused() -> None:
    with pytest.raises(ValueError, match="incomplete"):
        script.listed_offers([_answer(_hit("0001-26-1", BARK), total=101)])


def test_a_subsidiary_without_a_ticker_shows_its_latest_registration() -> None:
    first = _hit("0002-26-1", "Mobility (USA) Corp  (CIK 0002142558)", "S-4", "2026-10-05")
    latest = _hit("0002-26-2", "Mobility (USA) Corp  (CIK 0002142558)", "S-4/A", "2026-11-30")
    [coming] = script.coming_swaps(_answer(latest, first))
    assert (coming.day, coming.company) == ("2026-11-30", "Mobility (USA) Corp")
    assert coming.link.endswith("/0002262/offer.htm")
    with pytest.raises(ValueError, match="incomplete"):
        script.coming_swaps(_answer(first, total=101))


def test_asks_for_offers_and_registrations_from_the_given_day(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    asked: list[str] = []

    def fake(url: str) -> dict[str, Any]:
        asked.append(url)
        return _answer(_hit("0001-26-1", BARK))

    monkeypatch.setattr(script, "_fetch", fake)
    script.main(["2026-12-01"])
    assert all("startdt=2026-12-01" in url for url in asked)
    assert ["SC+TO-I" in url for url in asked] == [True, True, True, False]
    assert "q=%22odd+lots%22" in asked[0]
    assert "q=%22odd+lot%22" in asked[1]
    assert "q=%22exchange+offer%22" in asked[2]
    # Naming S-4/A as well makes the search drop the first filings.
    assert "forms=S-4%2CS-1%2CF-4" in asked[-1]
    assert "1 coming exchanges" in capsys.readouterr().out


def test_asks_again_when_the_search_fails(monkeypatch: pytest.MonkeyPatch) -> None:
    replies: list[Any] = [
        HTTPError("https://sec.example", 500, "error", {}, None),  # type: ignore[arg-type]
        io.BytesIO(b'{"message": "error"}'),
        io.BytesIO(json.dumps(_answer()).encode()),
    ]

    def fake(*_: Any, **__: Any) -> Any:
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    monkeypatch.setattr(script.time, "sleep", lambda _: None)
    monkeypatch.setattr(urllib.request, "urlopen", fake)
    assert script._fetch("https://sec.example") == _answer()
    replies.extend(io.BytesIO(b"{}") for _ in script.WAITS)
    with pytest.raises(SystemExit, match="try again later"):
        script._fetch("https://sec.example")


def test_parent_offer_can_omit_odd_lot_words(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from urllib.parse import parse_qs, urlsplit

    def fake(url: str) -> dict[str, Any]:
        query = parse_qs(urlsplit(url).query)
        if query["forms"] != ["SC TO-I"]:
            return _answer()
        if query["q"] == ['"exchange offer"']:
            parent = _hit("0001-26-2", "Parent plc  (PAR)  (CIK 0001819574)")
            fee = {**parent, "_id": "0001-26-2:fees.htm"}
            return _answer(_hit("0001-26-1", BARK), parent, fee)
        return _answer(_hit("0001-26-1", BARK))

    monkeypatch.setattr(script, "_fetch", fake)
    script.main(["2026-09-14"])
    lines = capsys.readouterr().out
    assert lines.count("Parent plc") == 1
    assert lines.count("Bark, Inc.") == 1
    assert "/0001262/offer.htm" in lines
    assert "2 offers since" in lines
