import gzip
import json
from pathlib import Path

import pytest
from scripts import seal_exit_disclosure as script

SEALED_AT = "2026-12-08T08:15:24Z"


def _cohort(tmp_path: Path) -> Path:
    path = tmp_path / "cohort-1.json.gz"
    body = {
        "sealed_at": SEALED_AT,
        "input_revision": "rev",
        "selection": {"eligible": ["AAA", "BBB", "CCC", "DDD", "EEE"], "selected": []},
    }
    path.write_bytes(gzip.compress(json.dumps(body).encode()))
    return path


POOL = [
    {"symbol": "AAA", "cik": 1},
    {"symbol": "BBB", "cik": 2},
    {"symbol": "CCC", "cik": 3},
    {"symbol": "DDD", "cik": 4},
]
TICKERS = {
    "0": {"cik_str": 1, "ticker": "AAA"},
    "1": {"cik_str": 2, "ticker": "BBB"},
    "2": {"cik_str": 99, "ticker": "CCC"},
}


def _subs(cik: int, rows: list[tuple[str, str, str, str]]) -> dict[str, object]:
    return {
        "cik": cik,
        "filings": {
            "recent": {
                "form": [r[0] for r in rows],
                "items": [r[1] for r in rows],
                "acceptanceDateTime": [r[2] for r in rows],
                "accessionNumber": [r[3] for r in rows],
            }
        },
    }


class FakeSec:
    def __init__(self) -> None:
        self.urls: list[str] = []

    def __call__(self, url: str) -> bytes:
        self.urls.append(url)
        if url.endswith("company_tickers.json"):
            return json.dumps(TICKERS).encode()
        if "CIK0000000002" in url:
            rows = [("25-NSE", "", "2026-12-02T16:05:12.000Z", "0000000009-26-000001")]
            return json.dumps(_subs(2, rows)).encode()
        if "CIK" in url:
            return json.dumps(_subs(0, [])).encode()
        if url.endswith("/000000000926000001/primary_doc.xml"):
            return b"<x><descriptionClassSecurity>Common Stock</descriptionClassSecurity></x>"
        raise AssertionError(url)


def test_main_reports_each_category_and_reads_no_prices(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sec = FakeSec()
    code = script.main([str(_cohort(tmp_path))], fetch=sec, read_pool=lambda rev: POOL, pause=0.0)
    out = capsys.readouterr().out
    assert code == 0
    assert "BBB\t2\tequity_removal_filed\t25-NSE 0000000009-26-000001" in out
    assert "CCC\t3\tsame_symbol_successor" in out
    assert "DDD\t4\tunknown" in out
    assert "EEE\t-\tunknown\tno pool CIK" in out
    assert "AAA" not in out.split("counts:")[0]
    assert "counts: equity_removal_filed=1 none=1 same_symbol_successor=1 unknown=2" in out
    assert all("sec.gov" in u for u in sec.urls)


def test_main_marks_a_failed_fetch_unknown(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def broken(url: str) -> bytes:
        if url.endswith("company_tickers.json"):
            return json.dumps(TICKERS).encode()
        raise OSError("boom")

    script.main([str(_cohort(tmp_path))], fetch=broken, read_pool=lambda rev: POOL, pause=0.0)
    assert "AAA\t1\tunknown\tfetch failed: boom" in capsys.readouterr().out


def test_main_keeps_filings_when_a_removal_document_is_missing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    def no_doc(url: str) -> bytes:
        if url.endswith("primary_doc.xml"):
            raise OSError("HTTP Error 404: Not Found")
        return FakeSec()(url)

    script.main([str(_cohort(tmp_path))], fetch=no_doc, read_pool=lambda rev: POOL, pause=0.0)
    out = capsys.readouterr().out
    assert "BBB\t2\tunknown\t25-NSE 0000000009-26-000001 2026-12-02T16:05:12Z class unread" in out
