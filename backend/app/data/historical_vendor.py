"""ADR452 pure decoded-table replay, blind actions and historical canonical slice.

Capture/transport is owned by historical_capture. These functions never acquire
sources, mutate a frame or inspect post-2023 quote operands. The retained table is
reserialized decoded provider data, not original HTTP or wire bytes.
"""

import json
import math
import re
from datetime import UTC, date, datetime, timedelta
from importlib.metadata import version
from numbers import Integral, Real
from typing import Any

import numpy as np
import pandas as pd

from app.data.normalizers.ohlcv import OHLCVNormalizer, RawBar
from app.research.cross_sectional.historical_pilot import PROCESSING_END, PilotPrice
from app.research.valuation.price_join import is_clean_split

_SCHEMA = {"columns", "dtypes", "index_name", "index_dtype", "timezone", "index", "data", "attrs"}
_QUOTES = ("Open", "High", "Low", "Close", "Adj Close", "Volume")
_ACTIONS = ("Dividends", "Stock Splits")
_KNOWN_COLUMNS = frozenset((*_QUOTES, *_ACTIONS, "Capital Gains"))


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate decoded-table JSON keys")
    return result


def _json_metadata(value: Any) -> Any:
    if value is None or type(value) in (str, bool, int):
        return value
    if type(value) is float and math.isfinite(value):
        return value
    if isinstance(value, list):
        return [_json_metadata(item) for item in value]
    if isinstance(value, dict) and all(type(key) is str for key in value):
        return {key: _json_metadata(item) for key, item in value.items()}
    raise ValueError("unsupported decoded vendor JSON metadata")


def _scalar(tagged: Any) -> Any:
    if not isinstance(tagged, dict) or len(tagged) != 1:
        raise ValueError("one known scalar tag required")
    tag, value = next(iter(tagged.items()))
    if tag == "bool" and type(value) is bool:
        return value
    if tag == "int" and type(value) is str and re.fullmatch(r"-?(?:0|[1-9][0-9]*)", value):
        number = int(value)
        if str(number) == value:
            return number
    elif tag == "float_hex" and type(value) is str:
        try:
            number_float = float.fromhex(value)
        except ValueError as error:
            raise ValueError("invalid float_hex scalar") from error
        if math.isfinite(number_float) and number_float.hex() == value:
            return number_float
    elif tag == "nonfinite" and type(value) is str and value in {"nan", "+inf", "-inf"}:
        return {"nan": float("nan"), "+inf": float("inf"), "-inf": -float("inf")}[value]
    elif tag == "json" and (value is None or type(value) is str):
        return value
    raise ValueError("unknown or malformed decoded vendor scalar tag")


def _retag(value: Any) -> dict[str, Any]:
    if isinstance(value, bool | np.bool_):
        return {"bool": bool(value)}
    if isinstance(value, int | np.integer):
        return {"int": str(value)}
    if isinstance(value, float | np.floating):
        number = float(value)
        if math.isfinite(number):
            return {"float_hex": number.hex()}
        return {"nonfinite": "nan" if math.isnan(number) else "+inf" if number > 0 else "-inf"}
    if value is None or type(value) is str:
        return {"json": value}
    raise ValueError("decoded dtype produced unsupported scalar")


def _dtype(name: Any) -> Any:
    if type(name) is not str:
        raise ValueError("original dtype string required")
    if name in {
        "str",
        "string",
        "boolean",
        "Int8",
        "Int16",
        "Int32",
        "Int64",
        "UInt8",
        "UInt16",
        "UInt32",
        "UInt64",
        "Float32",
        "Float64",
    }:
        return pd.api.types.pandas_dtype(name)
    try:
        dtype = np.dtype(name)
    except TypeError as error:
        raise ValueError("unsupported vendor dtype") from error
    if dtype.kind not in {"b", "i", "u", "f", "O"} or dtype.itemsize > 8:
        raise ValueError("unsupported decoded vendor dtype")
    return dtype


def deserialize_vendor_table(raw: bytes) -> pd.DataFrame:
    """Rehydrate the exact capture schema; reject dtype narrowing or invented values."""
    try:
        payload = json.loads(raw, object_pairs_hook=_pairs)
        if not isinstance(payload, dict) or set(payload) != _SCHEMA:
            raise ValueError("unknown decoded-table schema")
        columns, dtypes, stamps, data = (
            payload[key] for key in ("columns", "dtypes", "index", "data")
        )
        if (
            not isinstance(columns, list)
            or any(type(c) is not str for c in columns)
            or len(set(columns)) != len(columns)
        ):
            raise ValueError("unique original vendor columns required")
        if not isinstance(dtypes, list) or len(dtypes) != len(columns):
            raise ValueError("dtype inventory mismatch")
        if (
            not isinstance(stamps, list)
            or any(type(t) is not str for t in stamps)
            or not isinstance(data, list)
            or len(data) != len(stamps)
        ):
            raise ValueError("decoded index/data geometry mismatch")
        if any(not isinstance(row, list) or len(row) != len(columns) for row in data):
            raise ValueError("decoded column/data geometry mismatch")
        if type(payload["index_dtype"]) is not str or type(payload["timezone"]) is not str:
            raise ValueError("explicit original index dtype/timezone required")
        index_dtype = pd.DatetimeTZDtype.construct_from_string(payload["index_dtype"])
        if str(index_dtype.tz) != payload["timezone"]:
            raise ValueError("index dtype/timezone contradiction")
        index = (
            pd.DatetimeIndex(pd.to_datetime(stamps, utc=True, format="ISO8601"))
            .tz_convert(payload["timezone"])
            .as_unit(index_dtype.unit)
        )
        if (
            index.hasnans
            or [t.isoformat() for t in index] != stamps
            or str(index.dtype) != payload["index_dtype"]
        ):
            raise ValueError("native index/timezone precision changed")
        name = _json_metadata(payload["index_name"])

        def name_tuple(value: Any) -> Any:
            return tuple(name_tuple(item) for item in value) if isinstance(value, list) else value

        index.name = name_tuple(name)
        series = {}
        for j, column in enumerate(columns):
            series[column] = pd.Series(
                [_scalar(row[j]) for row in data], index=index, dtype=_dtype(dtypes[j])
            )
            if str(series[column].dtype) != dtypes[j] or any(
                _retag(series[column].iloc[i]) != data[i][j] for i in range(len(data))
            ):
                raise ValueError("decoded dtype coercion or narrowing changed original values")
        frame = pd.DataFrame(series, index=index, columns=columns)
        attrs = _json_metadata(payload["attrs"])
        if not isinstance(attrs, dict):
            raise ValueError("vendor attrs must be a JSON object")
        frame.attrs = attrs
        return frame
    except (KeyError, TypeError, OverflowError, UnicodeError) as error:
        raise ValueError("malformed decoded vendor table") from error


def _index(frame: pd.DataFrame) -> pd.DatetimeIndex:
    if (
        not isinstance(frame, pd.DataFrame)
        or not isinstance(frame.index, pd.DatetimeIndex)
        or frame.index.tz is None
        or frame.index.hasnans
    ):
        raise ValueError("original aware vendor DatetimeIndex required")
    if str(frame.index.tz) not in {"America/New_York", "US/Eastern"}:
        raise ValueError("supported native America/New_York daily labels required")
    if not frame.index.is_unique or not frame.index.is_monotonic_increasing:
        raise ValueError("original vendor labels must be unique and ordered")
    if not frame.columns.is_unique or any(type(c) is not str for c in frame.columns):
        raise ValueError("unique original vendor column names required")
    if set(frame.columns) - _KNOWN_COLUMNS:
        raise ValueError("unsupported vendor columns/action schema")
    if any(t.hour or t.minute or t.second or t.microsecond or t.nanosecond for t in frame.index):
        raise ValueError("native daily vendor midnight labels required")
    return frame.index


def _number(value: Any) -> float:
    if isinstance(value, bool | np.bool_) or not isinstance(value, Real):
        raise ValueError("original numeric vendor operand required")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError("finite vendor action/quote operand required")
    return result


def blind_action_ledger(frame: pd.DataFrame) -> tuple[dict[str, Any], ...]:
    """Only dates/dividends/splits, across the FULL capture, never price columns."""
    index = _index(frame)
    if not set(_ACTIONS) <= set(frame.columns):
        raise ValueError("complete vendor action columns required")
    columns = [*_ACTIONS, *(["Capital Gains"] if "Capital Gains" in frame.columns else [])]
    actions = frame.loc[:, columns]
    ledger = []
    for i, stamp in enumerate(index):
        dividend = _number(actions["Dividends"].iloc[i])
        split = _number(actions["Stock Splits"].iloc[i])
        if dividend < 0 or (split != 0 and not is_clean_split(split)):
            raise ValueError("unsupported observed dividend/split event")
        if "Capital Gains" in actions and _number(actions["Capital Gains"].iloc[i]) != 0:
            raise ValueError("unsupported capital-gain action event")
        if dividend != 0 or split != 0:
            ledger.append(
                {"date": stamp.date().isoformat(), "dividends": dividend, "stock_splits": split}
            )
    return tuple(ledger)


def vendor_to_pilot_price(
    frame: pd.DataFrame,
    *,
    symbol: str,
    request_start: datetime,
    request_end: datetime,
    basis_vintage: date,
    git_revision: str,
    source_reference: str,
) -> PilotPrice:
    """Normalize only the predeclared historical slice; full-span actions stay separate."""
    index = _index(frame)
    if not set(_QUOTES) <= set(frame.columns):
        raise ValueError("complete original vendor quote columns required")
    if (
        not source_reference.strip()
        or request_start.tzinfo is None
        or request_end.tzinfo is None
        or request_start >= request_end
    ):
        raise ValueError("actual aware ordered request bounds/source reference required")
    start = request_start.astimezone(UTC)
    end = request_end.astimezone(UTC)
    expected_start = (
        datetime(2021, 1, 4, tzinfo=UTC) if symbol == "SPY" else datetime(2017, 1, 1, tzinfo=UTC)
    )
    expected_end = (
        PROCESSING_END
        if symbol == "SPY"
        else datetime.combine(basis_vintage + timedelta(days=1), datetime.min.time(), tzinfo=UTC)
    )
    if start != expected_start or end != expected_end:
        raise ValueError("actual request differs from fixed issuer/SPY bounds")
    if any(not start <= stamp.to_pydatetime().astimezone(UTC) < end for stamp in index):
        raise ValueError("vendor labels outside actual request bounds")
    ledger = blind_action_ledger(frame)
    splits = tuple(
        (date.fromisoformat(event["date"]), event["stock_splits"])
        for event in ledger
        if event["stock_splits"] != 0
    )
    raw = []
    for i, stamp in enumerate(index):
        ts = stamp.to_pydatetime().astimezone(UTC)
        if ts >= PROCESSING_END:
            continue  # Do not inspect future quote VALUES, even NaN/inf.
        values = [_number(frame[column].iloc[i]) for column in _QUOTES[:-1]]
        volume_value = frame["Volume"].iloc[i]
        if isinstance(volume_value, bool | np.bool_) or not isinstance(volume_value, Real):
            raise ValueError("original integral volume required")
        if isinstance(volume_value, Integral):
            volume = int(volume_value)
        else:
            finite_volume = _number(volume_value)
            if not finite_volume.is_integer():
                raise ValueError("fractional vendor volume unsupported")
            volume = int(finite_volume)
        raw.append(
            RawBar(
                timestamp=ts,
                open=values[0],
                high=values[1],
                low=values[2],
                close=values[3],
                adj_close=values[4],
                volume=volume,
            )
        )
    try:
        bars = OHLCVNormalizer().normalize(raw, symbol, "yfinance")
    except (ArithmeticError, TypeError) as error:
        raise ValueError("unsupported historical canonical normalization") from error
    return PilotPrice(
        symbol,
        tuple(bars),
        splits,
        basis_vintage,
        source_reference,
        request_start,
        request_end,
        f"yfinance-{version('yfinance')}",
        git_revision,
        PROCESSING_END,
    )
