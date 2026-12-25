"""Downloads of one SEC item for all companies (ADR-492, ADR-496). No network."""

import io
import urllib.error
import urllib.request
from email.message import Message
from pathlib import Path

import pytest

from app.research.equity import sec_frames


def _serve(monkeypatch: pytest.MonkeyPatch, answer: bytes | int) -> list[str]:
    asked: list[str] = []

    def urlopen(request: urllib.request.Request, timeout: float) -> io.BytesIO:
        asked.append(request.full_url)
        if isinstance(answer, int):
            raise urllib.error.HTTPError(request.full_url, answer, "refused", Message(), None)
        return io.BytesIO(answer)

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(sec_frames.time, "sleep", lambda _seconds: None)
    return asked


def test_the_answer_is_saved_as_sent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    asked = _serve(monkeypatch, b'{"data": [1]}')
    sec_frames.fetch_frame(tmp_path, "Revenues", 2020)
    sec_frames.fetch_frame(tmp_path, "RealEstateInvestmentPropertyNet", 2020)
    assert (tmp_path / "Revenues_2020.json").read_bytes() == b'{"data": [1]}'
    assert [url.rsplit("/", 1)[1] for url in asked] == ["CY2020.json", "CY2020Q4I.json"]


def test_an_unused_tag_is_saved_as_empty(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _serve(monkeypatch, 404)
    sec_frames.fetch_frame(tmp_path, "Revenues", 2020)
    assert (tmp_path / "Revenues_2020.json").read_bytes() == b'{"data": []}'


def test_any_other_refusal_stops_the_download(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _serve(monkeypatch, 429)
    with pytest.raises(urllib.error.HTTPError):
        sec_frames.fetch_frame(tmp_path, "Revenues", 2020)
    assert list(tmp_path.iterdir()) == []
