"""Look at the risk of foreign currencies next to US shares (ADR-601).

Usage: PYTHONPATH=. uv run python scripts/currency_hedge.py early
       PYTHONPATH=. uv run python scripts/currency_hedge.py later

Each stage has one attempt, reserved before any return is read as a number; a failed one is not
repeated.
`early` picks out the months to December 2005 by date and never touches a later return. `later` is
shut until a reviewed commit fills in RELEASE with the digests of the early receipt and of the
director's written note. The two files are from Kenneth French's data library, which forbids passing
the data on, so they stay in a private folder.
"""

import argparse
import hashlib
import io
import json
import math
import zipfile
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict

from app.research.lab import currency_hedge
from app.research.lab.currency_hedge import EARLY, LATER, WEIGHTS, EarlyLook, early_look, look

SOURCES = Path.home() / "quantforge-drafts/hedge-01/private"
RESULTS = Path(__file__).resolve().parents[2] / "docs/evidence/ADR-601"
COUNTRIES, FACTORS = "F-F_International_Countries.zip", "F-F_Research_Data_Factors_CSV.zip"
SHA256 = {
    COUNTRIES: "6041ff104726d6aadfea76c4ef25af35594e799b90064b76b6bb83bd4acb0091",
    FACTORS: "f1a8f8fbe751f733e5d4382744cbf0732160a288f10af8aba400867d8fa029ba",
}
WINDOWS, WINDOWS_NEEDED = 109, 37
LOWEST, HIGHEST = -99.0, 1000.0

Span = tuple[pd.Period, pd.Period]


class Release(BaseModel):
    """Digests of `early.json` and of the director's note, saved word for word as `release.md`."""

    model_config = ConfigDict(frozen=True)

    early_sha256: str
    note_sha256: str


RELEASE: Release | None = None


class EarlyReceipt(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    sources: dict[str, str]
    module_sha256: str
    result: EarlyLook


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def rule_digest() -> str:
    return digest(Path(currency_hedge.__file__).read_bytes())


def source(name: str) -> zipfile.ZipFile:
    """The registered archive, opened from the very bytes that were checked."""
    content = (SOURCES / name).read_bytes()
    if digest(content) != SHA256[name]:
        raise SystemExit(f"{name} is not the registered file")
    return zipfile.ZipFile(io.BytesIO(content))


def months_of(span: Span) -> list[str]:
    return [month.strftime("%Y%m") for month in pd.period_range(*span, freq="M")]


def select(lines: Iterable[str], span: Span) -> list[str]:
    """Whole lines of the months of `span`, chosen by their first six characters alone.

    `lines` starts at a table's first month. The table ends at the first line without a month.
    """
    wanted = months_of(span)
    chosen = []
    for line in lines:
        month = line.lstrip()[:6]
        if len(month) < 6 or not (month.isascii() and month.isdigit()):
            break
        if not "01" <= month[4:] <= "12":
            raise SystemExit("a date is not a month")
        if wanted[0] <= month <= wanted[-1]:
            chosen.append(line.strip())
    if [line[:6] for line in chosen] != wanted:
        raise SystemExit("months are missing, repeated or out of order")
    return chosen


def returns(texts: list[str], span: Span) -> pd.Series:
    """Percent texts as returns. Marks for missing values and impossible numbers are refused."""
    values = []
    for text in texts:
        try:
            value = float(text)
        except ValueError:
            raise SystemExit("a return is not a number") from None
        if not (math.isfinite(value) and LOWEST < value < HIGHEST):
            raise SystemExit("a return is missing or impossible")
        values.append(value / 100.0)
    return pd.Series(values, index=pd.period_range(*span, freq="M"))


def us_lines(archive: zipfile.ZipFile, span: Span) -> list[str]:
    """The header and the chosen months of the US file, as uncut lines."""
    lines = archive.read(archive.namelist()[0]).decode("latin1").splitlines()
    for number, line in enumerate(lines):
        if line.lstrip().startswith(",") and "Mkt-RF" in line:
            return [line, *select(lines[number + 1 :], span)]
    raise SystemExit("the US table was not found")


def country_lines(archive: zipfile.ZipFile, name: str, currency: str, span: Span) -> list[str]:
    """The chosen months of a country's first table with this title, as uncut lines.

    That table holds every firm whose book value is known. Its first column must be the market.
    """
    title = f"Value-Weight {currency} Returns All 4 Data Items Not Reqd"
    lines = archive.read(f"{name}.Dat").decode("latin1").splitlines()
    for number, line in enumerate(lines):
        if line.lstrip().startswith("Value-Weight") and " ".join(line.split()) == title:
            if not lines[number + 2].lstrip().startswith("Mkt "):
                raise SystemExit("the first column is not the market")
            return select(lines[number + 3 :], span)
    raise SystemExit("the country table was not found")


def cells(lines: list[str], comma: bool) -> list[list[str]]:
    rows = [line.split(",") if comma else line.split() for line in lines]
    if any(len(row) != len(rows[0]) or len(row[0].strip()) != 6 for row in rows) or not rows[0][1:]:
        raise SystemExit("the rows do not fit together")
    return rows


def us_returns(lines: list[str], span: Span) -> pd.Series:
    """Monthly total return of all US shares."""
    header = [cell.strip() for cell in lines[0].split(",")]
    rows = cells(lines[1:], comma=True)
    if len(rows[0]) != len(header):
        raise SystemExit("the rows do not fit the header")
    excess, bills = (
        returns([row[header.index(name)] for row in rows], span) for name in ("Mkt-RF", "RF")
    )
    return excess + bills


def country_returns(tables: dict[str, list[str]], span: Span) -> pd.DataFrame:
    """Each country's market return with dividends."""
    return pd.DataFrame(
        {
            name: returns([row[1] for row in cells(lines, comma=False)], span)
            for name, lines in tables.items()
        }
    )


def finite(answer: BaseModel) -> BaseModel:
    def numbers(value: object) -> Iterable[float]:
        if isinstance(value, dict):
            for part in value.values():
                yield from numbers(part)
        elif isinstance(value, float):
            yield value

    if not all(map(math.isfinite, numbers(answer.model_dump()))):
        raise SystemExit("a result is not a finite number")
    return answer


def write_new(path: Path, text: str) -> None:
    """Create the file or fail; the system lets only one of two writers succeed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x") as handle:
            handle.write(text + "\n")
    except FileExistsError:
        raise SystemExit(f"{path.name} exists; this stage has had its one attempt") from None


def check_release() -> None:
    """The later years open only for the exact early receipt that the director released."""
    if RELEASE is None:
        raise SystemExit("the later years are not released")
    try:
        early = (RESULTS / "early.json").read_bytes()
        note = (RESULTS / "release.md").read_bytes()
    except OSError:
        raise SystemExit("the early receipt or the director's note is missing") from None
    if digest(early) != RELEASE.early_sha256 or digest(note) != RELEASE.note_sha256:
        raise SystemExit("the early receipt or the director's note is not the released one")
    receipt = EarlyReceipt.model_validate_json(early)
    if receipt.sources != SHA256 or receipt.module_sha256 != rule_digest():
        raise SystemExit("the sources or the rule changed after the early years")
    result = receipt.result
    span = (result.whole.first, result.whole.last)
    if span != tuple(map(str, EARLY)) or result.windows != WINDOWS:
        raise SystemExit("the early receipt covers other months")
    if not (result.go_on and WINDOWS_NEEDED <= result.windows_met <= WINDOWS):
        raise SystemExit("the early years did not say to go on")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("early", "later"))
    stage = parser.parse_args(argv).stage
    if stage == "later":
        check_release()
    span = EARLY if stage == "early" else LATER
    countries, factors = source(COUNTRIES), source(FACTORS)
    us_text = us_lines(factors, span)
    dollar_text, local_text = (
        {name: country_lines(countries, name, currency, span) for name in WEIGHTS}
        for currency in ("Dollar", "Local")
    )
    facts = {"sources": SHA256, "module_sha256": rule_digest()}
    script = digest(Path(__file__).read_bytes())
    attempt = facts | {"script_sha256": script, "at": str(datetime.now(UTC))}
    write_new(RESULTS / f"{stage}-attempt.json", json.dumps(attempt, indent=2))

    us = us_returns(us_text, span)
    dollar, local = country_returns(dollar_text, span), country_returns(local_text, span)
    judge = early_look if stage == "early" else look
    try:
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            answer = finite(judge(us, dollar, local))
    except FloatingPointError:
        raise SystemExit("a result is not a finite number") from None
    if stage == "early":
        answer = EarlyReceipt.model_validate(facts | {"result": answer})
    write_new(RESULTS / f"{stage}.json", answer.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
