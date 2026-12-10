"""ADR452 fixed historical pilot capture; no target access occurs on import.

The complete harness must pass independent final review before a real START.
"""

import csv
import gzip
import hashlib
import io
import json
import math
import os
import re
import subprocess
import tarfile
from collections.abc import Callable
from dataclasses import dataclass, fields, is_dataclass
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from typing import Any

import httpx
import numpy as np
import pandas as pd
from pydantic import BaseModel, TypeAdapter

from app.data.historical_original import (
    IndexIdentity,
    OriginalClaim,
    cover_admission_packet,
    extract_primary,
    verify_original_claim,
)

INDEX_DAY = date(2020, 3, 2)
INDEX_URL = "https://www.sec.gov/Archives/edgar/daily-index/2020/QTR1/master.20200302.idx"
SECOND_INDEX_URL = "https://www.sec.gov/Archives/edgar/full-index/2021/QTR1/master.idx"
IDENTITY_URL = "https://www.sec.gov/files/company_tickers_exchange.json"
ACTUAL_ROOT = Path("/tmp/qf-adr452-original-historical-2021-2022")
SEC_BODY_CAP = 32 * 1024**2
SEC_TOTAL_CAP = 256 * 1024**2
VENDOR_BODY_CAP = 32 * 1024**2
VENDOR_TOTAL_CAP = 128 * 1024**2
_PATH = re.compile(r"edgar/data/([1-9][0-9]*)/([0-9]{10}-[0-9]{2}-[0-9]{6})\.txt")


def parse_index(raw: bytes) -> list[dict[str, Any]]:
    """Retain original archive identity; never infer issuer from accession prefix."""
    records: list[dict[str, Any]] = []
    accessions: dict[tuple[int, str], dict[str, Any]] = {}
    for line in raw.decode("utf-8").splitlines():
        if "|" not in line or line.startswith("CIK|"):
            continue
        fields = line.split("|")
        if len(fields) != 5:
            raise ValueError("malformed index row")
        cik_text, name, form, filed_text, path = (v.strip() for v in fields)
        match = _PATH.fullmatch(path)
        if (
            not cik_text.isascii()
            or not cik_text.isdigit()
            or int(cik_text) <= 0
            or not name
            or not form
            or match is None
            or int(match[1]) != int(cik_text)
        ):
            raise ValueError("invalid index identity/path")
        filed = date.fromisoformat(filed_text)
        if filed.isoformat() != filed_text:
            raise ValueError("index date must be canonical ISO")
        record = {
            "cik": int(cik_text),
            "company_name": name,
            "form": form,
            "filed_date": filed_text,
            "accession": match[2],
            "archive_path": path,
        }
        key = (int(cik_text), match[2])
        prior = accessions.get(key)
        if prior is not None and prior != record:
            raise ValueError("contradictory duplicate accession")
        accessions[key] = record
        records.append(record)
    if not records:
        raise ValueError("index has no records")
    return records


def select_candidates(raw: bytes, protected_ciks: set[int]) -> list[dict[str, Any]]:
    """One first20 frame, before cover/financial/price/source-success filtering."""
    records = parse_index(raw)
    if any(r["filed_date"] != INDEX_DAY.isoformat() for r in records):
        raise ValueError("wrong dated daily index")
    ordered = sorted(
        (r for r in records if r["form"] == "10-K" and r["cik"] not in protected_ciks),
        key=lambda r: (r["cik"], r["accession"], r["archive_path"]),
    )
    unique = {r["cik"]: r for r in reversed(ordered)}
    result = sorted(unique.values(), key=lambda r: (r["cik"], r["accession"], r["archive_path"]))[
        :20
    ]
    if len(result) != 20:
        raise ValueError("fewer than20 nonprotected candidate issuers")
    return result


@dataclass(frozen=True)
class ClockReading:
    utc: datetime
    monotonic: float
    boot_id: str

    def validate(self) -> None:
        if self.utc.tzinfo is None or self.utc.utcoffset() is None:
            raise ValueError("clock must be aware")
        if not math.isfinite(self.monotonic) or self.monotonic < 0 or not self.boot_id:
            raise ValueError("valid monotonic/boot identity required")


@dataclass(frozen=True)
class Limits:
    started: ClockReading
    acquisition_end_utc: datetime
    acquisition_end_monotonic: float
    final_end_utc: datetime
    final_end_monotonic: float

    @classmethod
    def from_start(cls, start: ClockReading) -> "Limits":
        start.validate()
        now = start.utc.astimezone(UTC)
        midnight = datetime.combine(now.date() + timedelta(days=1), datetime.min.time(), UTC)
        return cls(
            start,
            min(now + timedelta(hours=3), midnight),
            start.monotonic + 10800,
            now + timedelta(hours=48),
            start.monotonic + 172800,
        )

    def check(
        self, reading: ClockReading, *, acquisition: bool, last_monotonic: float | None = None
    ) -> None:
        reading.validate()
        if reading.boot_id != self.started.boot_id:
            raise ValueError("boot identity changed; permanently INCOMPLETE")
        if reading.monotonic < max(self.started.monotonic, last_monotonic or 0):
            raise ValueError("monotonic lineage changed; permanently INCOMPLETE")
        if reading.utc < self.started.utc:
            raise ValueError("UTC clock moved before original START")
        end_utc = self.acquisition_end_utc if acquisition else self.final_end_utc
        end_monotonic = self.acquisition_end_monotonic if acquisition else self.final_end_monotonic
        if reading.utc >= end_utc or reading.monotonic >= end_monotonic:
            kind = "acquisition" if acquisition else "final economic"
            raise ValueError(f"{kind} deadline elapsed; no renewal")


def encode_json(value: Any) -> bytes:
    """Deterministic finite JSON; never stringify an unsupported object."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def durable_exclusive(path: Path, raw: bytes) -> str:
    """Observed errors propagate; the caller must not publish success afterward."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    descriptor = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    return digest(raw)


def _invalidate_success(path: Path, error: OSError) -> None:
    """Best effort only; preserve the candidate and disclose any cleanup failure."""
    if isinstance(error, FileExistsError):
        return
    try:
        path.unlink(missing_ok=True)
        descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as cleanup:
        error.add_note(f"Success metadata invalidation failed: {type(cleanup).__name__}: {cleanup}")


def _clock_dict(reading: ClockReading) -> dict[str, Any]:
    return {
        "utc": reading.utc.isoformat(),
        "monotonic": reading.monotonic,
        "boot_id": reading.boot_id,
    }


def _read_clock(value: dict[str, Any]) -> ClockReading:
    return ClockReading(
        datetime.fromisoformat(value["utc"]), float(value["monotonic"]), value["boot_id"]
    )


class SourceFailure(ValueError):
    """A received source cannot satisfy the frozen source policy."""


def _allowed_sec(url: str) -> bool:
    prefix = "https://www.sec.gov/Archives/"
    return url in (INDEX_URL, SECOND_INDEX_URL, IDENTITY_URL) or (
        url.startswith(prefix) and _PATH.fullmatch(url[len(prefix) :]) is not None
    )


def sec_client() -> httpx.Client:
    return httpx.Client(
        timeout=30,
        follow_redirects=False,
        trust_env=False,
        transport=httpx.HTTPTransport(retries=0),
        headers={"User-Agent": "QuantForge-research-bot", "Accept-Encoding": "identity"},
    )


class CaptureSession:
    """Exactly-once source ledger. Real construction is gated by the study driver.

    The public synthetic factory cannot create the registered root. Any unresolved
    marker or known storage error is absorbing; there is no request retry method.
    """

    def __init__(
        self,
        root: Path,
        start: dict[str, Any],
        *,
        read: Callable[[], ClockReading],
        sleep: Callable[[float], None],
    ) -> None:
        self.root = root
        self.start = start
        self.limits = Limits.from_start(_read_clock(start["clock"]))
        self.read = read
        self.sleep = sleep
        self.last_monotonic = self.limits.started.monotonic
        self.terminal: str | None = None
        self.phase = 1
        self.sec_count = 0
        self.sec_bytes = 0
        self.vendor_count = 0
        self.vendor_bytes = 0
        self.urls: set[str] = set()
        self.last_sec_start: float | None = None
        self.last_vendor_start: float | None = None

    @classmethod
    def create(
        cls,
        root: Path,
        manifest: dict[str, Any],
        *,
        read: Callable[[], ClockReading],
        sleep: Callable[[float], None],
    ) -> "CaptureSession":
        resolved = root.resolve()
        if (
            not manifest.get("synthetic")
            or resolved == ACTUAL_ROOT.resolve()
            or any(
                part.startswith(("qf-adr418", "qf-adr442", "qf-adr448", "qf-adr452"))
                for part in resolved.parts
            )
        ):
            raise ValueError("synthetic factory cannot create a registered root")
        reading = read()
        reading.validate()
        root.mkdir(parents=True, exist_ok=False)
        start = {"protocol": "ADR-452", "clock": _clock_dict(reading), "manifest": manifest}
        durable_exclusive(root / "START.json", encode_json(start))
        durable_exclusive(
            root / "stage1.started.json", encode_json({"start_sha256": digest(encode_json(start))})
        )
        return cls(root, start, read=read, sleep=sleep)

    @classmethod
    def continue_stage2(
        cls,
        root: Path,
        manifest: dict[str, Any],
        *,
        read: Callable[[], ClockReading],
        sleep: Callable[[float], None],
    ) -> "CaptureSession":
        if (root / "stage2.started.json").exists():
            raise ValueError("Stage2 already reserved; interruption is absorbing")
        if not (root / "ADMISSION_READY.json").is_file():
            raise ValueError("ADMISSION_READY is required")
        if not (root / "ROSTER.json").is_file():
            raise ValueError("sealed first-five ROSTER required before Stage2")
        if (root / "TERMINAL.json").exists():
            raise ValueError("terminal study cannot continue")
        start = json.loads((root / "START.json").read_bytes())
        if manifest != start["manifest"]:
            raise ValueError("original code/manifest must match; no repair")
        session = cls(root, start, read=read, sleep=sleep)
        ready = session.read_seal("ADMISSION_READY")
        session.read_seal("ROSTER")
        session._restore(ready)
        session.check(acquisition=True)
        durable_exclusive(
            root / "stage2.started.json",
            encode_json(
                {
                    "admission_sha256": digest((root / "ADMISSION_READY.json").read_bytes()),
                    "clock": _clock_dict(read()),
                }
            ),
        )
        session.phase = 2
        return session

    def _restore(self, packet: dict[str, Any]) -> None:
        ledger = packet["ledger"]
        for key in (
            "sec_count",
            "sec_bytes",
            "vendor_count",
            "vendor_bytes",
            "last_monotonic",
            "last_sec_start",
            "last_vendor_start",
        ):
            setattr(self, key, ledger[key])
        self.urls = set(ledger["urls"])
        for directory in ("sec", "vendor"):
            markers = list((self.root / directory).glob("*.started.json"))
            if any(
                not p.with_name(p.name.replace(".started.json", ".receipt.json")).is_file()
                for p in markers
            ):
                raise ValueError("unresolved request marker; permanently INCOMPLETE")

    def check(self, *, acquisition: bool) -> ClockReading:
        if self.terminal is not None or (self.root / "TERMINAL.json").exists():
            raise ValueError("terminal study")
        reading = self.read()
        try:
            self.limits.check(reading, acquisition=acquisition, last_monotonic=self.last_monotonic)
        except ValueError:
            self.terminal = "INCOMPLETE"
            raise
        self.last_monotonic = reading.monotonic
        return reading

    def check_audit(self) -> ClockReading:
        """An unfinished audit expiring yields no economics, hence UNEVALUABLE."""
        try:
            return self.check(acquisition=False)
        except ValueError as error:
            if (
                "final economic deadline elapsed" in str(error)
                and not (self.root / "CLAIMS.json").exists()
                and not (self.root / "evaluation.started.json").exists()
            ):
                self.refuse("financial audit expired before approved claim seal")
                raise SourceFailure("financial audit expired before approved claim seal") from error
            raise

    def seal(self, name: str, value: dict[str, Any]) -> str:
        if name not in ("ADMISSION_READY", "ROSTER", "ACQUISITION_COMPLETE", "CLAIMS"):
            raise ValueError("unsupported seal")
        acquisition = name != "CLAIMS"
        self.check_audit() if name == "CLAIMS" else self.check(acquisition=acquisition)
        packet = {
            "start_sha256": digest((self.root / "START.json").read_bytes()),
            "value": value,
            "ledger": {
                "sec_count": self.sec_count,
                "sec_bytes": self.sec_bytes,
                "vendor_count": self.vendor_count,
                "vendor_bytes": self.vendor_bytes,
                "urls": sorted(self.urls),
                "last_monotonic": self.last_monotonic,
                "last_sec_start": self.last_sec_start,
                "last_vendor_start": self.last_vendor_start,
            },
        }
        # Complete candidate durability precedes the post-write deadline decision.
        raw = encode_json(packet)
        candidate = self.root / f"{name}.candidate.json"
        try:
            sha = durable_exclusive(candidate, raw)
            decision = (
                self.check_audit() if name == "CLAIMS" else self.check(acquisition=acquisition)
            )
            return durable_exclusive(
                self.root / f"{name}.json",
                encode_json(
                    {
                        "candidate_sha256": sha,
                        "start_sha256": packet["start_sha256"],
                        "status": name,
                        "decision_clock": _clock_dict(decision),
                    }
                ),
            )
        except OSError as error:
            self.terminal = "INCOMPLETE"
            _invalidate_success(self.root / f"{name}.json", error)
            raise

    def read_seal(self, name: str) -> dict[str, Any]:
        receipt = json.loads((self.root / f"{name}.json").read_bytes())
        raw = (self.root / f"{name}.candidate.json").read_bytes()
        if (
            set(receipt) != {"candidate_sha256", "start_sha256", "status", "decision_clock"}
            or receipt["status"] != name
            or digest(raw) != receipt["candidate_sha256"]
            or receipt["start_sha256"] != digest((self.root / "START.json").read_bytes())
        ):
            raise ValueError("invalid phase seal identity")
        self.limits.check(_read_clock(receipt["decision_clock"]), acquisition=name != "CLAIMS")
        packet: dict[str, Any] = json.loads(raw)
        if packet["start_sha256"] != receipt["start_sha256"]:
            raise ValueError("candidate START identity mismatch")
        return packet

    def refuse(self, reason: str, *, incomplete: bool = False) -> None:
        self.terminal = "INCOMPLETE" if incomplete else "UNEVALUABLE"
        durable_exclusive(
            self.root / "TERMINAL.json",
            encode_json(
                {"status": self.terminal, "reason": reason, "clock": _clock_dict(self.read())}
            ),
        )

    def sec(self, url: str, client: httpx.Client) -> bytes:
        self.check(acquisition=True)
        if (self.root / "ACQUISITION_COMPLETE.json").exists():
            raise ValueError("no sources after sealed acquisition")
        if not _allowed_sec(url):
            raise ValueError("URL outside fixed SEC policy")
        if url in self.urls:
            raise ValueError("cannot repeat a source request")
        if self.sec_count >= (21 if self.phase == 1 else 28):
            raise ValueError("SEC request budget exhausted")
        if self.last_sec_start is not None:
            self.sleep(max(0, 0.5 - (self.read().monotonic - self.last_sec_start)))
        reading = self.check(acquisition=True)
        ordinal = self.sec_count
        self.sec_count += 1
        self.urls.add(url)
        self.last_sec_start = reading.monotonic
        prefix = self.root / "sec" / f"{ordinal:04d}"
        durable_exclusive(
            prefix.with_suffix(".started.json"),
            encode_json({"url": url, "clock": _clock_dict(reading), "phase": self.phase}),
        )
        body = bytearray()
        metadata: dict[str, Any] = {"url": url, "started": _clock_dict(reading)}
        failure: SourceFailure | None = None
        try:
            actual_start = self.check(acquisition=True)
            self.last_sec_start = actual_start.monotonic
            metadata["invocation_started"] = _clock_dict(actual_start)
            with client.stream(
                "GET",
                url,
                follow_redirects=False,
                timeout=30,
                headers={"User-Agent": "QuantForge-research-bot", "Accept-Encoding": "identity"},
            ) as response:
                metadata["status"] = response.status_code
                metadata["headers"] = {
                    k: response.headers[k]
                    for k in (
                        "content-type",
                        "content-encoding",
                        "content-length",
                        "etag",
                        "last-modified",
                        "date",
                    )
                    if k in response.headers
                }
                encoding = response.headers.get("content-encoding", "identity").lower().strip()
                if not 200 <= response.status_code < 300 or encoding not in ("", "identity"):
                    failure = SourceFailure("SEC non2xx/redirect/nonidentity content encoding")
                # Preserve received error payload, subject to the same finite caps.
                iterator = response.iter_raw(chunk_size=65536)
                while True:
                    self.check(acquisition=True)
                    try:
                        chunk = next(iterator)
                    except StopIteration:
                        break
                    body.extend(chunk)
                    self.sec_bytes += len(chunk)
                    if len(body) > SEC_BODY_CAP or self.sec_bytes > SEC_TOTAL_CAP:
                        failure = SourceFailure(
                            "SEC observed byte cap exceeded; retained chunk overshoot"
                        )
                        break
        except httpx.HTTPError as exc:
            failure = SourceFailure(f"SEC transport failure: {type(exc).__name__}")
        except ValueError:
            # Deadline/boot errors preserve bytes but cannot publish success.
            durable_exclusive(prefix.with_suffix(".body"), bytes(body))
            raise
        try:
            body_sha = durable_exclusive(prefix.with_suffix(".body"), bytes(body))
            self.check(acquisition=True)
            metadata.update(
                {
                    "length": len(body),
                    "sha256": body_sha,
                    "ended": _clock_dict(self.read()),
                    "failure": str(failure) if failure else None,
                }
            )
            durable_exclusive(prefix.with_suffix(".receipt.json"), encode_json(metadata))
            self.check(acquisition=True)
        except OSError:
            self.terminal = "INCOMPLETE"
            raise
        if failure is not None:
            self.refuse(str(failure))
            raise failure
        return bytes(body)


def _json_attrs(value: Any) -> Any:
    if value is None or type(value) in (str, bool, int):
        return value
    if type(value) is float and math.isfinite(value):
        return value
    if isinstance(value, list | tuple):
        return [_json_attrs(item) for item in value]
    if isinstance(value, dict) and all(type(key) is str for key in value):
        return {key: _json_attrs(item) for key, item in value.items()}
    raise SourceFailure("unsupported non-JSON vendor attrs; no repr fallback")


def serialize_vendor_table(frame: pd.DataFrame) -> bytes:
    if not isinstance(frame.index, pd.DatetimeIndex) or frame.index.tz is None:
        raise SourceFailure("vendor table needs original aware DatetimeIndex")
    if not all(type(column) is str for column in frame.columns) or not frame.columns.is_unique:
        raise SourceFailure("vendor columns must be unique original strings")

    def scalar(value: Any) -> dict[str, Any]:
        if isinstance(value, bool | np.bool_):
            return {"bool": bool(value)}
        if isinstance(value, int | np.integer):
            return {"int": str(value)}
        if isinstance(value, float | np.floating):
            number = float(value)
            if not math.isfinite(number):
                return {
                    "nonfinite": "nan" if math.isnan(number) else "+inf" if number > 0 else "-inf"
                }
            return {"float_hex": number.hex()}
        if value is None or type(value) is str:
            return {"json": value}
        raise SourceFailure("unsupported vendor scalar; no repr fallback")

    return encode_json(
        {
            "columns": list(frame.columns),
            "dtypes": [str(t) for t in frame.dtypes],
            "index_name": _json_attrs(frame.index.name),
            "index_dtype": str(frame.index.dtype),
            "timezone": str(frame.index.tz),
            "index": [t.isoformat() for t in frame.index],
            "data": [
                [scalar(frame[column].iloc[i]) for column in frame.columns]
                for i in range(len(frame))
            ],
            "attrs": _json_attrs(frame.attrs),
        }
    )


def build_protection(repo: Path) -> dict[str, Any]:
    """Read only immutable, identity-projected original cohorts; never current pools."""
    sources: dict[str, str] = {}
    ciks = {320193, 51143, 21344, 1065280, 909832, 104169}
    symbols = {"SPY", "AAPL", "IBM", "KO", "NFLX", "COST", "WMT"}

    def checked(path: str, expected: str) -> bytes:
        raw = (repo / path).read_bytes()
        if digest(raw) != expected:
            raise ValueError(f"original protection source hash changed: {path}")
        sources[path] = expected
        return raw

    for path, expected in (
        (
            "docs/evidence/ADR-418/cohort.json.gz",
            "2aaf841c39d5dfaae94d56c7a7ef2a312f34cb9a80bb7e36fbcc7d2622031f97",
        ),
        (
            "docs/evidence/ADR-442/cohort.json.gz",
            "7116e9e4c932e959699cccd2c79a3ee41d6214b73b661772d7a55d4c0735bbc1",
        ),
    ):
        cohort = json.loads(gzip.decompress(checked(path, expected)))
        for row in cohort["eligible_original_records"]:
            ciks.add(int(row["cik"]))
            symbols.add(row["symbol"].upper().replace(".", "-"))
    path = "docs/evidence/FINDING-351/adr417-receipts.tar.gz"
    checked(path, "c9a8f080aee87eec270896217a7b765095af6bba62222086e2fe8cd611955d78")
    with tarfile.open(repo / path) as archive:
        member = archive.extractfile("start.json")
        if member is None:
            raise ValueError("missing original417 registration")
        start_raw = member.read()
    if digest(start_raw) != "dbd1b4ccabff4e7f66738eb1ccf7144e008af4be2cc855e139ee358a4055cf46":
        raise ValueError("original417 START changed")
    start = json.loads(start_raw)
    eligible = set(start["selection"]["eligible"])
    rows = [row for row in start["context"]["eligible_scores"] if row["symbol"] in eligible]
    if {row["symbol"] for row in rows} != eligible:
        raise ValueError("unresolved417 registered identity")
    for row in rows:
        ciks.add(int(row["cik"]))
        symbols.add(row["symbol"].upper().replace(".", "-"))
    series = json.loads(
        gzip.decompress(
            checked(
                "docs/evidence/ADR-448/cohort-1.json.gz",
                "c1853e17c8e0b105072c363e001176564f1cfdae405c2df6bbe388a96140f384",
            )
        )
    )
    revision = "12073aeb83a3dddffc0011f4abc295b62576ffaa"
    raw = subprocess.check_output(
        ["git", "show", f"{revision}:data/fundamentals_pool.json"], cwd=repo
    )
    expected_pool = "ddc471b1763672114bed025629cca973f0565a7799d5d044e55d3f37af287fd2"
    if digest(raw) != expected_pool:
        raise ValueError("original448 input hash changed")
    sources[f"{revision}:data/fundamentals_pool.json"] = expected_pool
    eligible = set(series["selection"]["eligible"])
    identities: dict[str, set[int]] = {symbol: set() for symbol in eligible}
    for row in json.loads(raw):
        if row["symbol"] in identities:
            identities[row["symbol"]].add(int(row["cik"]))
    if any(len(values) != 1 for values in identities.values()):
        raise ValueError("ambiguous original448 identity mapping")
    for symbol, values in identities.items():
        ciks.update(values)
        symbols.add(symbol.upper().replace(".", "-"))
    identity = {"ciks": sorted(ciks), "symbols": sorted(symbols)}
    return {
        "projection": "Identity only; no scores, prices, ranks or returns",
        **identity,
        "sources": sources,
        "identity_sha256": digest(encode_json(identity)),
    }


def review_interval(review: dict[str, Any], minutes: int) -> tuple[datetime, datetime]:
    if "intervals" in review:
        intervals = [review_interval(interval, minutes) for interval in review["intervals"]]
        if not intervals or sum((b - a).total_seconds() for a, b in intervals) > minutes * 60:
            raise ValueError("cumulative independent review budget exhausted")
        if any(b > c for (_, b), (c, _) in pairwise(intervals)):
            raise ValueError("review intervals overlap or are unordered")
        return intervals[0][0], intervals[-1][1]
    start = datetime.fromisoformat(review["started_at"])
    end = datetime.fromisoformat(review["ended_at"])
    if (
        start.tzinfo is None
        or end.tzinfo is None
        or not 0 <= (end - start).total_seconds() <= minutes * 60
    ):
        raise ValueError("invalid or exhausted independent review interval")
    return start, end


def validate_review_schedule(
    review: dict[str, Any],
    minutes: int,
    available: datetime,
    now: datetime,
    deadline: datetime,
) -> None:
    start, end = review_interval(review, minutes)
    if start < available or end > now or end >= deadline:
        raise ValueError(
            "review must follow original packet availability and precede seal/deadline"
        )


def validate_eligible_cover(row: dict[str, Any], packet: dict[str, Any]) -> None:
    if row["cik"] != packet["cik"] or str(row["sic"]).strip() != str(packet["sic"]).strip():
        raise SourceFailure("eligible cover/header SIC identity contradiction")
    facts = packet["facts"]
    for symbol in (f for f in facts if f["concept"] == "TradingSymbol"):
        if symbol["value"].upper().replace(".", "-") != row["symbol"].upper().replace(".", "-"):
            continue
        context = symbol["reference"]["context_ref"]
        titles = [
            f
            for f in facts
            if f["concept"] == "Security12bTitle"
            and f["reference"]["context_ref"] == context
            and f["value"] == row.get("raw_title")
        ]
        exchanges = [
            f
            for f in facts
            if f["concept"] == "SecurityExchangeName"
            and f["reference"]["context_ref"] == context
            and f["value"].casefold() == row["exchange"].casefold()
        ]
        if len(titles) == 1 and len(exchanges) == 1:
            return
    raise SourceFailure("eligible review contradicts original cover ticker/title/exchange")


def cover_roster(
    reviews: list[dict[str, Any]],
    candidates: list[int],
    packet_sha256: str,
    protected_ciks: set[int],
    protected_symbols: set[str],
) -> list[dict[str, Any]]:
    if len(reviews) != 2 or {r["role"] for r in reviews} != {"research", "data"}:
        raise ValueError("two independent research/data cover reviews required")
    if len(candidates) != 20 or len(set(candidates)) != 20:
        raise ValueError("exact original20 candidates required")
    for review in reviews:
        review_interval(review, 60)
        if review["packet_sha256"] != packet_sha256:
            raise ValueError("cover review source packet changed")
        if [row["cik"] for row in review["rows"]] != candidates:
            raise ValueError("all20 original candidates must be reviewed in order")
    if reviews[0]["rows"] != reviews[1]["rows"]:
        raise ValueError("independent cover reviews disagree")
    eligible: list[dict[str, Any]] = []
    for row in reviews[0]["rows"]:
        if row["disposition"] == "UNSUPPORTED":
            raise ValueError("UNSUPPORTED candidate refuses whole admission")
        if row["disposition"] not in ("ELIGIBLE", "INELIGIBLE") or not row["citation"].strip():
            raise ValueError("complete cited cover dispositions required")
        if row["cik"] in protected_ciks:
            raise ValueError("protected CIK collision")
        if row["disposition"] == "ELIGIBLE":
            symbol = row["symbol"].upper().replace(".", "-")
            sic = str(row["sic"]).strip()
            if (
                not re.fullmatch(r"[0-9]{4}", sic)
                or sic.startswith("6")
                or not row["class_identity"].strip()
                or row["exchange"] not in ("NYSE", "NASDAQ", "NYSE American", "NYSE Arca")
            ):
                raise ValueError("eligible cover contradicts fixed scope")
            if symbol in protected_symbols:
                raise ValueError("protected symbol collision")
            if not re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)*", symbol):
                raise ValueError("invalid original ticker")
            eligible.append({**row, "symbol": symbol})
    if len(eligible) < 5:
        raise ValueError("fewer thanfive eligible; no refill")
    selected = eligible[:5]
    if len({r["symbol"] for r in selected}) != 5:
        raise ValueError("ambiguous duplicate selected ticker")
    return selected


def evidence(value: Any) -> Any:
    """Lossless supported result graph, with no invented source reprs."""
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if isinstance(value, type):
        raise TypeError("classes are not evidence")
    if is_dataclass(value):
        return {field.name: evidence(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, datetime | date):
        return value.isoformat()
    if isinstance(value, Decimal | Fraction):
        return str(value)
    if isinstance(value, dict):
        if any(type(k) is not str for k in value):
            raise TypeError("evidence keys must be strings")
        return {k: evidence(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [evidence(v) for v in value]
    if value is None or type(value) in (bool, int, str):
        return value
    if isinstance(value, float | np.floating) and math.isfinite(float(value)):
        return float(value)
    raise TypeError(f"unsupported evidence type: {type(value).__name__}")


def _identity(record: dict[str, Any]) -> IndexIdentity:
    return IndexIdentity(
        cik=record["cik"],
        form="10-K",
        filed_date=date.fromisoformat(record["filed_date"]),
        accession=record["accession"],
        archive_path=record["archive_path"],
    )


def capture_admission(
    session: CaptureSession,
    client: httpx.Client,
    protection: dict[str, Any],
) -> dict[str, Any]:
    """All twenty originals are captured before any cover admission decisions."""
    if session.phase != 1 or session.sec_count != 0:
        raise ValueError("Stage1 must begin exactly once from original START")
    raw = session.sec(INDEX_URL, client)
    candidates = select_candidates(raw, set(protection["ciks"]))
    durable_exclusive(session.root / "candidates.json", encode_json(candidates))
    originals = []
    for candidate in candidates:
        session.check(acquisition=True)
        originals.append(
            session.sec("https://www.sec.gov/Archives/" + candidate["archive_path"], client)
        )
    packets = []
    sources = []
    for ordinal, (candidate, raw) in enumerate(zip(candidates, originals, strict=True), 1):
        session.check(acquisition=True)
        identity = _identity(candidate)
        primary = extract_primary(raw, identity)
        packet = cover_admission_packet(raw, identity)
        packets.append(evidence(packet))
        sources.append(
            {
                "identity": identity.model_dump(mode="json"),
                "sec_ordinal": ordinal,
                "submission_sha256": digest(raw),
                "primary_sha256": primary.primary_sha256,
                "primary_start": primary.primary_start,
                "primary_end": primary.primary_end,
                "segments": evidence(primary.segments),
            }
        )
    packet_raw = encode_json(packets)
    packet_sha = durable_exclusive(session.root / "cover-only-packet.json", packet_raw)
    ready = {
        "candidates": candidates,
        "packets": packets,
        "packet_sha256": packet_sha,
        "sources": sources,
        "protection_sha256": digest(encode_json(protection)),
    }
    session.seal("ADMISSION_READY", ready)
    return ready


def seal_roster(
    session: CaptureSession,
    reviews: list[dict[str, Any]],
    protection: dict[str, Any],
) -> list[dict[str, Any]]:
    ready = session.read_seal("ADMISSION_READY")["value"]
    available = _read_clock(
        json.loads((session.root / "ADMISSION_READY.json").read_bytes())["decision_clock"]
    ).utc
    now = session.check(acquisition=True).utc
    for review in reviews:
        validate_review_schedule(review, 60, available, now, session.limits.acquisition_end_utc)
        for row, packet in zip(review["rows"], ready["packets"], strict=True):
            if row["disposition"] == "ELIGIBLE":
                validate_eligible_cover(row, packet)
    if ready["protection_sha256"] != digest(encode_json(protection)):
        raise ValueError("protected identity frame changed")
    roster = cover_roster(
        reviews,
        [r["cik"] for r in ready["candidates"]],
        ready["packet_sha256"],
        set(protection["ciks"]),
        set(protection["symbols"]),
    )
    session.seal(
        "ROSTER",
        {"rows": roster, "reviews": reviews, "cover_packet_sha256": ready["packet_sha256"]},
    )
    return roster


def current_identity(raw: bytes, roster: list[dict[str, Any]]) -> None:
    packet = json.loads(raw)
    expected = ["cik", "name", "ticker", "exchange"]
    if packet["fields"] != expected or not isinstance(packet["data"], list):
        raise SourceFailure("unsupported current identity schema")
    for selected in roster:
        matching = [row for row in packet["data"] if len(row) == 4 and row[0] == selected["cik"]]
        if len(matching) != 1 or matching[0][2].upper().replace(".", "-") != selected["symbol"]:
            raise SourceFailure("missing/contradictory current identity; survival conditional")
        # SEC's current exchange label is corroboration only, never historical admission.
        exchange = str(matching[0][3]).casefold()
        allowed = {"nyse", "nasdaq", "nyse american", "nyse arca"}
        if exchange not in allowed:
            raise SourceFailure("current identity exchange contradicts listed ordinary class")


def capture_vendor(
    session: CaptureSession,
    symbol: str,
    start: datetime,
    end: datetime,
    fetch: Callable[[str, datetime, datetime], pd.DataFrame],
) -> dict[str, Any]:
    session.check(acquisition=True)
    if session.phase != 2 or (session.root / "ACQUISITION_COMPLETE.json").exists():
        raise ValueError("vendor source only inside planned Stage2")
    if session.vendor_count >= 6:
        raise ValueError("vendor invocation budget exhausted")
    if session.last_vendor_start is not None:
        session.sleep(max(0, 2 - (session.read().monotonic - session.last_vendor_start)))
    reading = session.check(acquisition=True)
    ordinal = session.vendor_count
    session.vendor_count += 1
    session.last_vendor_start = reading.monotonic
    prefix = session.root / "vendor" / f"{ordinal:04d}"
    marker = {
        "symbol": symbol,
        "start": start.isoformat(),
        "end": end.isoformat(),
        "auto_adjust": False,
        "actions": True,
        "timeout": 30,
        "clock": _clock_dict(reading),
    }
    try:
        durable_exclusive(prefix.with_suffix(".started.json"), encode_json(marker))
        actual_start = session.check(acquisition=True)
        session.last_vendor_start = actual_start.monotonic
        marker["invocation_started"] = _clock_dict(actual_start)
        frame = fetch(symbol, start, end)
        # A late return is received evidence. Retain it before refusing; never
        # normalize it or invoke another provider after the elapsed deadline.
        raw = serialize_vendor_table(frame)
        sha = durable_exclusive(prefix.with_suffix(".table.json"), raw)
        session.vendor_bytes += len(raw)
        session.check(acquisition=True)
        if len(raw) > VENDOR_BODY_CAP or session.vendor_bytes > VENDOR_TOTAL_CAP:
            session.refuse("vendor decoded payload cap exceeded; original full table retained")
            raise SourceFailure("vendor decoded payload cap exceeded")
        record = {**marker, "sha256": sha, "length": len(raw), "ended": _clock_dict(session.read())}
        durable_exclusive(prefix.with_suffix(".receipt.json"), encode_json(record))
        session.check(acquisition=True)
        return record
    except OSError:
        session.terminal = "INCOMPLETE"
        raise


def capture_final_sources(
    session: CaptureSession,
    client: httpx.Client,
    vendor_fetch: Callable[[str, datetime, datetime], pd.DataFrame],
) -> dict[str, Any]:
    if session.phase != 2 or session.sec_count != 21 or session.vendor_count:
        raise ValueError("Stage2 cannot restart or reuse a source attempt")
    roster = session.read_seal("ROSTER")["value"]["rows"]
    current_identity(session.sec(IDENTITY_URL, client), roster)
    index = parse_index(session.sec(SECOND_INDEX_URL, client))
    updates = []
    for selected in roster:
        matches = sorted(
            (
                row
                for row in index
                if row["cik"] == selected["cik"]
                and row["form"] == "10-K"
                and "2021-01-01" <= row["filed_date"] <= "2021-03-31"
            ),
            key=lambda row: (row["filed_date"], row["accession"], row["archive_path"]),
        )
        if not matches:
            raise SourceFailure("frozen member has no original2021Q1 10-K")
        updates.append(matches[0])
    durable_exclusive(session.root / "updates.json", encode_json(updates))
    sources = []
    for ordinal, update in enumerate(updates, 23):
        raw = session.sec("https://www.sec.gov/Archives/" + update["archive_path"], client)
        identity = _identity(update)
        check_update_cover(raw, identity, roster[ordinal - 23])
        primary = extract_primary(raw, identity)
        sources.append(
            {
                "identity": _identity(update).model_dump(mode="json"),
                "sec_ordinal": ordinal,
                "submission_sha256": digest(raw),
                "primary_sha256": primary.primary_sha256,
                "primary_start": primary.primary_start,
                "primary_end": primary.primary_end,
                "segments": evidence(primary.segments),
            }
        )
    stock_start = datetime(2017, 1, 1, tzinfo=UTC)
    stock_end = datetime.combine(
        session.limits.started.utc.astimezone(UTC).date() + timedelta(days=1),
        datetime.min.time(),
        UTC,
    )
    vendors = [
        capture_vendor(session, row["symbol"], stock_start, stock_end, vendor_fetch)
        for row in roster
    ]
    vendors.append(
        capture_vendor(
            session,
            "SPY",
            datetime(2021, 1, 4, tzinfo=UTC),
            datetime(2023, 1, 4, tzinfo=UTC),
            vendor_fetch,
        )
    )
    result = {
        "updated_sources": sources,
        "vendors": vendors,
        "sec_attempts": session.sec_count,
        "vendor_invocations": session.vendor_count,
        "sec_bytes": session.sec_bytes,
        "vendor_bytes": session.vendor_bytes,
    }
    session.seal("ACQUISITION_COMPLETE", result)
    return result


def check_update_cover(raw: bytes, identity: IndexIdentity, selected: dict[str, Any]) -> None:
    packet = cover_admission_packet(raw, identity)
    facts = packet.facts
    symbols = [f for f in facts if f.concept == "TradingSymbol"]
    titles = [f for f in facts if f.concept == "Security12bTitle"]
    exchanges = [f for f in facts if f.concept == "SecurityExchangeName"]
    if len(symbols) != 1 or len(titles) != 1 or len(exchanges) != 1:
        raise SourceFailure("updated cover class identity unsupported/ambiguous")
    if (
        symbols[0].value.upper().replace(".", "-") != selected["symbol"]
        or titles[0].value != selected.get("raw_title")
        or exchanges[0].value.casefold() != selected["exchange"].casefold()
        or len({fact.reference.context_ref for fact in (symbols[0], titles[0], exchanges[0])}) != 1
    ):
        raise SourceFailure("updated cover contradicts original selected ticker/class/exchange")


def _captured_original(
    session: CaptureSession, source: dict[str, Any]
) -> tuple[bytes, IndexIdentity]:
    raw = (session.root / "sec" / f"{source['sec_ordinal']:04d}.body").read_bytes()
    if digest(raw) != source["submission_sha256"]:
        raise ValueError("captured original submission hash mismatch")
    identity = IndexIdentity.model_validate_json(encode_json(source["identity"]))
    primary = extract_primary(raw, identity)
    if (
        primary.primary_sha256 != source["primary_sha256"]
        or primary.primary_start != source["primary_start"]
        or primary.primary_end != source["primary_end"]
    ):
        raise ValueError("original primary byte slice changed")
    return primary.primary, identity


def _source_pairs(session: CaptureSession) -> list[tuple[dict[str, Any], dict[str, Any]]]:
    ready = session.read_seal("ADMISSION_READY")["value"]
    complete = session.read_seal("ACQUISITION_COMPLETE")["value"]
    roster = session.read_seal("ROSTER")["value"]["rows"]
    originals = {row["identity"]["cik"]: row for row in ready["sources"]}
    updates = complete["updated_sources"]
    if len(updates) != 5 or [row["identity"]["cik"] for row in updates] != [
        r["cik"] for r in roster
    ]:
        raise ValueError("updated original roster changed")
    return [(originals[row["cik"]], second) for row, second in zip(roster, updates, strict=True)]


def _vendor_frame(session: CaptureSession, ordinal: int) -> pd.DataFrame:
    from app.data.historical_vendor import deserialize_vendor_table

    record = session.read_seal("ACQUISITION_COMPLETE")["value"]["vendors"][ordinal]
    raw = (session.root / "vendor" / f"{ordinal:04d}.table.json").read_bytes()
    if digest(raw) != record["sha256"]:
        raise ValueError("sealed vendor payload changed")
    return deserialize_vendor_table(raw)


def prepare_blind_packet(session: CaptureSession) -> dict[str, Any]:
    """Separate review directory contains originals/identity/actions, never quotes."""
    from app.data.historical_vendor import blind_action_ledger

    session.check_audit()
    if (session.root / "financial-blind" / "packet.json").exists():
        raise ValueError("blind packet already prepared; use retained bytes")
    directory = session.root / "financial-blind"
    originals = []
    for pair in _source_pairs(session):
        for source in pair:
            raw = (session.root / "sec" / f"{source['sec_ordinal']:04d}.body").read_bytes()
            _captured_original(session, source)
            filename = f"original-{source['identity']['cik']}-{source['identity']['accession']}.txt"
            durable_exclusive(directory / filename, raw)
            originals.append({**source, "blind_filename": filename})
    identity_raw = (session.root / "sec/0021.body").read_bytes()
    durable_exclusive(directory / "current-identity.json", identity_raw)
    roster = session.read_seal("ROSTER")["value"]["rows"]
    actions = []
    for ordinal, row in enumerate(roster):
        ledger = evidence(blind_action_ledger(_vendor_frame(session, ordinal)))
        filename = f"actions-{row['cik']}.json"
        sha = durable_exclusive(directory / filename, encode_json(ledger))
        actions.append(
            {"symbol": row["symbol"], "cik": row["cik"], "sha256": sha, "blind_filename": filename}
        )
    packet = {
        "start_sha256": digest((session.root / "START.json").read_bytes()),
        "acquisition_sha256": digest((session.root / "ACQUISITION_COMPLETE.json").read_bytes()),
        "roster": roster,
        "originals": originals,
        "action_ledgers": actions,
        "current_identity_sha256": digest(identity_raw),
        "inventory_limit": "Two originals/current identity/vendor actions only; continuity/action completeness/price truth assumed, not proved",
        "financial_review_minutes_per_role": 180,
    }
    durable_exclusive(directory / "packet.json", encode_json(packet))
    available = session.check_audit()
    durable_exclusive(
        directory / "READY.json",
        encode_json(
            {"packet_sha256": digest(encode_json(packet)), "clock": _clock_dict(available)}
        ),
    )
    return packet


def seal_financial_claims(
    session: CaptureSession,
    claims: list[dict[str, Any]],
    reviews: list[dict[str, Any]],
) -> None:
    session.check_audit()
    if len(reviews) != 2 or {r["role"] for r in reviews} != {"research", "data"}:
        raise ValueError("two independent blind financial reviews required")
    packet_raw = (session.root / "financial-blind/packet.json").read_bytes()
    ready = json.loads((session.root / "financial-blind/READY.json").read_bytes())
    if ready["packet_sha256"] != digest(packet_raw):
        raise ValueError("blind packet changed")
    claims_raw = encode_json(claims)
    for review in reviews:
        validate_review_schedule(
            review,
            180,
            _read_clock(ready["clock"]).utc,
            session.check_audit().utc,
            session.limits.final_end_utc,
        )
        if (
            review["decision"] != "APPROVE"
            or review["packet_sha256"] != digest(packet_raw)
            or review["claims_sha256"] != digest(claims_raw)
            or not review["reference"].strip()
        ):
            raise ValueError("blind financial claim approval/source hash missing")
    sources = [source for pair in _source_pairs(session) for source in pair]
    if len(claims) != 10:
        raise ValueError("all ten original claims required before scoring")
    roster = session.read_seal("ROSTER")["value"]["rows"]
    for ordinal, (source, claim_data) in enumerate(zip(sources, claims, strict=True)):
        raw, identity = _captured_original(session, source)
        claim = OriginalClaim.model_validate_json(encode_json(claim_data))
        selected = roster[ordinal // 2]
        if (
            claim.symbol.replace(".", "-") != selected["symbol"]
            or claim.class_identity != selected["class_identity"]
        ):
            raise ValueError("audited class/ticker contradicts original sealed roster")
        verify_original_claim(raw, identity, claim)
        session.check_audit()
    session.seal(
        "CLAIMS", {"claims": claims, "reviews": reviews, "blind_packet_sha256": digest(packet_raw)}
    )


def evaluate_once(
    session: CaptureSession,
    calendar: tuple[datetime, ...],
    calendar_reference: str,
) -> dict[str, Any]:
    """Expose prices only after blind claim approval, and invoke the kernel once."""
    from app.data.historical_vendor import vendor_to_pilot_price
    from app.research.cross_sectional.historical_pilot import (
        PilotBundle,
        PilotSecurity,
        PilotSnapshot,
        evaluate_historical_pilot,
    )

    if (session.root / "evaluation.started.json").exists():
        raise ValueError("evaluation already reserved; no replay")
    claims_packet = session.read_seal("CLAIMS")["value"]
    sources = _source_pairs(session)
    roster = session.read_seal("ROSTER")["value"]["rows"]
    acquired = session.read_seal("ACQUISITION_COMPLETE")["value"]
    session.check(acquisition=False)
    durable_exclusive(
        session.root / "evaluation.started.json",
        encode_json(
            {
                "claims_sha256": digest((session.root / "CLAIMS.json").read_bytes()),
                "clock": _clock_dict(session.read()),
            }
        ),
    )
    revision = session.start["manifest"].get("git_revision", "0" * 40)
    vintage = session.limits.started.utc.astimezone(UTC).date()

    def prices(ordinal: int) -> Any:
        record = acquired["vendors"][ordinal]
        return vendor_to_pilot_price(
            _vendor_frame(session, ordinal),
            symbol=record["symbol"],
            request_start=datetime.fromisoformat(record["start"]),
            request_end=datetime.fromisoformat(record["end"]),
            basis_vintage=vintage,
            git_revision=revision,
            source_reference=f"vendor/{ordinal:04d}.table.json sha256:{record['sha256']}",
        )

    securities = []
    for ordinal, (row, pair) in enumerate(zip(roster, sources, strict=True)):
        snapshots = []
        for offset, source in enumerate(pair):
            raw, identity = _captured_original(session, source)
            claim = OriginalClaim.model_validate_json(
                encode_json(claims_packet["claims"][ordinal * 2 + offset])
            )
            snapshots.append(PilotSnapshot(raw, identity, claim))
        securities.append(
            PilotSecurity(
                symbol=row["symbol"],
                cik=row["cik"],
                sic_code=row["sic"],
                snapshots=tuple(snapshots),
                prices=prices(ordinal),
                class_continuity_assumption="Conditional continuity of original ordinary-common class between two originals and current SEC identity; not a complete event audit",
                vendor_continuity_assumption="Conditional vendor identity, complete action ledger and adjusted-price truth; not independently certified",
            )
        )
    result: dict[str, Any] = evidence(
        evaluate_historical_pilot(
            PilotBundle(calendar, tuple(securities), prices(5), calendar_reference)
        )
    )
    raw = encode_json(result)
    try:
        sha = durable_exclusive(session.root / "RESULT.candidate.json", raw)
        decision = session.check(acquisition=False)
        durable_exclusive(
            session.root / "RESULT.json",
            encode_json(
                {
                    "status": "COMPLETE",
                    "candidate_sha256": sha,
                    "claims_sha256": digest((session.root / "CLAIMS.json").read_bytes()),
                    "start_sha256": digest((session.root / "START.json").read_bytes()),
                    "decision_clock": _clock_dict(decision),
                }
            ),
        )
    except OSError as error:
        session.terminal = "INCOMPLETE"
        _invalidate_success(session.root / "RESULT.json", error)
        raise
    return result


def read_result(session: CaptureSession) -> dict[str, Any]:
    """Verify a structural success receipt; JSON cannot prove past filesystem health.

    Known I/O failures are permanently INCOMPLETE even when forensic bytes survive.
    This reader makes no independent claim about an unobserved historical fsync.
    """
    if session.terminal is not None or (session.root / "TERMINAL.json").exists():
        raise ValueError("terminal study has no accepted economics")
    receipt = json.loads((session.root / "RESULT.json").read_bytes())
    keys = {"status", "candidate_sha256", "claims_sha256", "start_sha256", "decision_clock"}
    if set(receipt) != keys or receipt["status"] != "COMPLETE":
        raise ValueError("invalid metadata-only result receipt")
    if receipt["start_sha256"] != digest((session.root / "START.json").read_bytes()) or receipt[
        "claims_sha256"
    ] != digest((session.root / "CLAIMS.json").read_bytes()):
        raise ValueError("result receipt source identity mismatch")
    claims = session.read_seal("CLAIMS")["value"]["claims"]
    ready = session.read_seal("ADMISSION_READY")["value"]
    roster = session.read_seal("ROSTER")["value"]["rows"]
    acquired = session.read_seal("ACQUISITION_COMPLETE")["value"]
    _verify_retained_inputs(session, ready, acquired)
    started = json.loads((session.root / "evaluation.started.json").read_bytes())
    if started["claims_sha256"] != receipt["claims_sha256"]:
        raise ValueError("evaluation marker/claims mismatch")
    clock = _read_clock(receipt["decision_clock"])
    beginning = _read_clock(started["clock"])
    session.limits.check(clock, acquisition=False, last_monotonic=beginning.monotonic)
    if clock.utc < beginning.utc:
        raise ValueError("result decision precedes evaluation")
    raw = (session.root / "RESULT.candidate.json").read_bytes()
    if digest(raw) != receipt["candidate_sha256"]:
        raise ValueError("economic candidate identity mismatch")
    candidate: dict[str, Any] = json.loads(raw)
    if (
        len(candidate["observations"]) != 10
        or len(candidate["segments"]) != 2
        or candidate["verdict"] not in {"SUPPORT", "NOT_SUPPORTED"}
    ):
        raise ValueError("incomplete economic candidate")
    _verify_result_shape(raw, candidate, roster, claims, acquired)
    return candidate


def _verify_retained_inputs(
    session: CaptureSession, ready: dict[str, Any], acquired: dict[str, Any]
) -> None:
    if (
        len(ready["sources"]) != 20
        or len(acquired["updated_sources"]) != 5
        or acquired["sec_attempts"] != 28
        or acquired["vendor_invocations"] != 6
    ):
        raise ValueError("incomplete retained source geometry")
    if digest((session.root / "cover-only-packet.json").read_bytes()) != ready["packet_sha256"]:
        raise ValueError("original cover packet changed")
    expected = [
        INDEX_URL,
        *["https://www.sec.gov/Archives/" + row["archive_path"] for row in ready["candidates"]],
        IDENTITY_URL,
        SECOND_INDEX_URL,
        *[
            "https://www.sec.gov/Archives/" + row["identity"]["archive_path"]
            for row in acquired["updated_sources"]
        ],
    ]
    source_hashes = {
        row["sec_ordinal"]: row["submission_sha256"]
        for row in [*ready["sources"], *acquired["updated_sources"]]
    }
    for ordinal, url in enumerate(expected):
        prefix = session.root / "sec" / f"{ordinal:04d}"
        body = prefix.with_suffix(".body").read_bytes()
        record = json.loads(prefix.with_suffix(".receipt.json").read_bytes())
        marker = json.loads(prefix.with_suffix(".started.json").read_bytes())
        if (
            marker["url"] != url
            or record["url"] != url
            or record["length"] != len(body)
            or record["sha256"] != digest(body)
            or not 200 <= record["status"] < 300
            or record["failure"] is not None
        ):
            raise ValueError("retained source receipt/body disagreement")
        if ordinal in source_hashes and digest(body) != source_hashes[ordinal]:
            raise ValueError("retained original source changed")
    if len(acquired["vendors"]) != 6:
        raise ValueError("incomplete decoded vendor evidence")
    for ordinal, record in enumerate(acquired["vendors"]):
        prefix = session.root / "vendor" / f"{ordinal:04d}"
        raw = prefix.with_suffix(".table.json").read_bytes()
        receipt = json.loads(prefix.with_suffix(".receipt.json").read_bytes())
        if receipt != record or digest(raw) != record["sha256"] or len(raw) != record["length"]:
            raise ValueError("retained decoded vendor source changed")


def _verify_result_shape(
    raw: bytes,
    candidate: dict[str, Any],
    roster: list[dict[str, Any]],
    claims: list[dict[str, Any]],
    acquired: dict[str, Any],
) -> None:
    """Read-only fixed-account audit; never select new source nodes or rescore."""
    from app.research.cross_sectional.historical_pilot import CUTOFF_DATES, PilotResult
    from app.research.cross_sectional.prospective_portfolio import exact_funded_screen
    from app.research.cross_sectional.published_portfolio import funded_hold

    result = TypeAdapter(PilotResult).validate_json(raw, strict=True)
    if set(candidate) != {field.name for field in fields(PilotResult)} or len(roster) != 5:
        raise ValueError("incomplete full typed result")
    encode_json(candidate)
    calendar_path = (
        Path(__file__).resolve().parents[4] / "docs/evidence/ADR-453/calendar/sessions.csv.gz"
    )
    calendar_raw = gzip.decompress(calendar_path.read_bytes())
    if digest(calendar_raw) != "0e02d8fe7498c185fe6268eb51172bd20595c1ed05db3ba797507ef9d38373a7":
        raise ValueError("reader calendar differs from sealed geometry")
    calendar = tuple(
        datetime.fromisoformat(row["close_utc"])
        for row in csv.DictReader(io.StringIO(calendar_raw.decode()))
    )
    sessions = tuple(t for t in calendar if t.date() >= date(2021, 1, 4))
    eligible = tuple(row["symbol"] for row in roster)
    if tuple(p.claim.symbol for p in result.validated_prices) != (*eligible, "SPY"):
        raise ValueError("result canonical cohort differs from sealed roster")
    prices = {}
    for ordinal, price in enumerate(result.validated_prices):
        canonical = "\n".join(bar.model_dump_json() for bar in price.claim.bars).encode()
        if (
            digest(canonical) != price.canonical_sha256
            or acquired["vendors"][ordinal]["sha256"] not in price.claim.source_reference
        ):
            raise ValueError("result canonical/source identity disagreement")
        prices[price.claim.symbol] = {
            bar.timestamp_utc.date(): bar.close for bar in price.claim.bars
        }
    for ordinal, observation in enumerate(result.observations):
        row = roster[ordinal // 2]
        if (
            observation.source_claim.model_dump(mode="json") != claims[ordinal]
            or (observation.symbol, observation.cik) != (row["symbol"], row["cik"])
            or observation.source_sha256 != observation.source_claim.primary_sha256
            or observation.record.symbol != row["symbol"]
            or observation.record.cik != row["cik"]
        ):
            raise ValueError("result observation/approved source claim disagreement")
    for ordinal, segment in enumerate(result.segments):
        held = sessions[ordinal * 252 : (ordinal + 1) * 252]
        if (
            segment.ordinal != ordinal + 1
            or segment.sessions != held
            or segment.eligible != eligible
        ):
            raise ValueError("result segment differs from fixed geometry/cohort")
        cutoff = next(t for t in calendar if t.date() == CUTOFF_DATES[ordinal])
        observations = [o for o in result.observations if o.information_cutoff == cutoff]
        if (
            len(observations) != 5
            or {o.symbol for o in observations} != set(eligible)
            or any(
                o.execution_time != held[0] or o.record.combined_score is None for o in observations
            )
        ):
            raise ValueError("incomplete causal score cells")
        ranked = sorted(
            observations, key=lambda o: (-float(o.record.combined_score or 0), o.cik, o.symbol)
        )
        if segment.selected != (ranked[0].symbol,):
            raise ValueError("reported rank differs from fixed score selection")
        endpoints = {
            symbol: (bars[held[0].date()], bars[held[-1].date()]) for symbol, bars in prices.items()
        }
        if segment.exact_screen != exact_funded_screen(
            endpoints, list(segment.selected), list(eligible)
        ):
            raise ValueError("reported exact screen disagrees with original endpoints")
        for account, names in (
            (segment.top_quintile, segment.selected),
            (segment.eligible_equalweight, eligible),
            (segment.spy, ("SPY",)),
        ):
            frame = pd.DataFrame(
                {symbol: [float(prices[symbol][t.date()]) for t in held] for symbol in names},
                index=pd.DatetimeIndex(held),
            )
            if (
                account.gross != funded_hold(frame, cost_rate=0.0)
                or account.net != funded_hold(frame, cost_rate=0.001)
                or account.exposure != (0.0, *((1.0,) * 252), 0.0)
            ):
                raise ValueError("reported funded marks/costs differ from fixed account")
        if segment.cash_equity != (1.0,) * 254:
            raise ValueError("cash comparison changed")
    expected_verdict = (
        "SUPPORT"
        if all(s.exact_screen["screen_passed"] for s in result.segments)
        else "NOT_SUPPORTED"
    )
    if (
        result.verdict != expected_verdict
        or result.financial_gates != "NOT MEASURED"
        or (result.economic_trials, result.source_attempts, result.related_episodes) != (1, 1, 2)
    ):
        raise ValueError("candidate verdict/trial accounting contradicts complete evidence")
