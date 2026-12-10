"""ADR452 decoded vendor source replay, constructed frames only."""

import importlib
import json
from datetime import UTC, date, datetime
from typing import Any

import numpy as np
import pandas as pd
import pytest
import pytz
from hypothesis import given, settings
from hypothesis import strategies as st


def api() -> Any:
    return importlib.import_module("app.data.historical_vendor")


@pytest.mark.parametrize("zone", ["Asia/Tokyo", "UTC"])
def test_projection_refuses_unbound_daily_timezone(zone):
    frame = constructed_vendor_frame()
    frame.index = frame.index.tz_localize(None).tz_localize(zone)
    with pytest.raises(ValueError, match="New_York"):
        _convert(frame)


def test_projection_preserves_us_eastern_alias():
    frame = constructed_vendor_frame()
    # Minimal IANA installations may omit backward aliases; yfinance already
    # supplies pytz, whose explicit alias object preserves the same native zone.
    frame.index = frame.index.tz_convert(pytz.timezone("US/Eastern"))
    result = _convert(frame)
    assert [b.timestamp_utc.hour for b in result.bars] == [5, 4, 5]


def constructed_vendor_frame() -> pd.DataFrame:
    index = pd.DatetimeIndex(
        ["2017-01-03", "2021-03-15", "2023-01-03", "2026-12-09"], tz="America/New_York", name="Date"
    )
    frame = pd.DataFrame(
        {
            "Open": [200.0, 200.0, 200.0, np.nan],
            "High": [200.0, 200.0, 200.0, np.inf],
            "Low": [200.0, 200.0, 200.0, -np.inf],
            "Close": [200.0, 200.0, 200.0, np.nan],
            "Adj Close": [100.0, 100.0, 100.0, np.nan],
            "Volume": [1000, 1000, 1000, 1000],
            "Dividends": [0.0, 0.0, 0.0, 1.25],
            "Stock Splits": [0.0, 0.0, 0.0, 2.0],
        },
        index=index,
    )
    frame.attrs = {"source": "CONSTRUCTED", "nested": {"literal": [None, True, 1, "a"]}}
    return frame


def _convert(frame: pd.DataFrame, **updates: Any) -> Any:
    args = {
        "symbol": "QFSYN",
        "request_start": datetime(2017, 1, 1, tzinfo=UTC),
        "request_end": datetime(2026, 12, 10, tzinfo=UTC),
        "basis_vintage": date(2026, 12, 9),
        "git_revision": "a" * 40,
        "source_reference": "CONSTRUCTED sealed decoded source",
    }
    args.update(updates)
    return api().vendor_to_pilot_price(frame, **args)


def test_historical_slice_is_normalized_without_inspecting_post2023_quotes() -> None:
    frame = constructed_vendor_frame()
    before = frame.copy(deep=True)
    price = _convert(frame)
    assert len(price.bars) == 3 and price.bars[-1].timestamp_utc.date() == date(2023, 1, 3)
    assert price.bars[0].close == 100 and price.bars[0].adj_factor == 0.5
    assert price.bars[1].timestamp_utc.hour == 4
    assert price.splits == ((date(2026, 12, 9), 2.0),)
    assert price.historical_processing_end == datetime(2023, 1, 4, tzinfo=UTC)
    assert price.request_end == datetime(2026, 12, 10, tzinfo=UTC)
    pd.testing.assert_frame_equal(frame, before, check_exact=True)


def test_decoded_table_roundtrip_matches_complete_capture_bytes() -> None:
    from app.research.cross_sectional.historical_capture import serialize_vendor_table

    frame = constructed_vendor_frame()
    raw = serialize_vendor_table(frame)
    restored = api().deserialize_vendor_table(raw)
    pd.testing.assert_frame_equal(restored, frame, check_exact=True)
    assert serialize_vendor_table(restored) == raw


def test_blind_ledger_contains_full_span_actions_but_no_price_fields() -> None:
    frame = constructed_vendor_frame()
    assert api().blind_action_ledger(frame) == (
        {"date": "2026-12-09", "dividends": 1.25, "stock_splits": 2.0},
    )


@pytest.mark.parametrize(
    "column,value",
    [
        ("Stock Splits", float("nan")),
        ("Stock Splits", float("inf")),
        ("Stock Splits", -2.0),
        ("Stock Splits", 1.01),
        ("Stock Splits", 1.0),
        ("Dividends", float("nan")),
        ("Dividends", -1.0),
    ],
)
def test_invalid_full_span_actions_refuse_even_when_future_quotes_are_unread(
    column: str, value: float
) -> None:
    frame = constructed_vendor_frame()
    frame.loc[frame.index[-1], column] = value
    with pytest.raises(ValueError):
        api().blind_action_ledger(frame)
    with pytest.raises(ValueError):
        _convert(frame)


def test_dividends_and_splits_are_complete_actions_without_quote_access() -> None:
    frame = constructed_vendor_frame()
    frame.loc[frame.index[1], "Dividends"] = 0.25
    ledger = api().blind_action_ledger(frame)
    assert ledger == (
        {"date": "2021-03-15", "dividends": 0.25, "stock_splits": 0.0},
        {"date": "2026-12-09", "dividends": 1.25, "stock_splits": 2.0},
    )
    assert not any(set(row) & {"Open", "Close", "Adj Close", "Volume"} for row in ledger)


@pytest.mark.parametrize(
    "damage",
    [
        "naive",
        "intraday",
        "duplicate",
        "reverse",
        "missing-actions",
        "missing-quotes",
        "unknown-action",
        "capital-gain",
    ],
)
def test_unsupported_frame_geometry_and_action_schema_refuse(damage: str) -> None:
    frame = constructed_vendor_frame()
    if damage == "naive":
        frame.index = frame.index.tz_localize(None)
    elif damage == "intraday":
        frame.index = frame.index + pd.Timedelta(hours=1)
    elif damage == "duplicate":
        frame.index = pd.DatetimeIndex([frame.index[0], frame.index[0], *frame.index[2:]])
    elif damage == "reverse":
        frame = frame.iloc[::-1]
    elif damage == "missing-actions":
        frame = frame.drop(columns=["Stock Splits"])
    elif damage == "missing-quotes":
        frame = frame.drop(columns=["Adj Close"])
    elif damage == "unknown-action":
        frame["Stock Dividend"] = 0.0
    else:
        frame["Capital Gains"] = [0.0, 0.0, 0.0, 1.0]
    with pytest.raises(ValueError):
        _convert(frame)


@pytest.mark.parametrize(
    "column,value",
    [
        ("Open", float("nan")),
        ("Close", 0.0),
        ("Adj Close", float("inf")),
        ("Volume", -1),
        ("Volume", 1.5),
    ],
)
def test_invalid_historical_quote_operand_refuses(column: str, value: float) -> None:
    frame = constructed_vendor_frame()
    frame[column] = frame[column].astype(float)
    frame.loc[frame.index[0], column] = value
    with pytest.raises(ValueError):
        _convert(frame)


def test_spy_has_only_original_historical_request_bounds() -> None:
    frame = constructed_vendor_frame().iloc[1:3].copy()
    frame["Stock Splits"] = 0.0
    frame["Dividends"] = 0.0
    price = _convert(
        frame,
        symbol="SPY",
        request_start=datetime(2021, 1, 4, tzinfo=UTC),
        request_end=datetime(2023, 1, 4, tzinfo=UTC),
    )
    assert len(price.bars) == 2 and price.request_end == datetime(2023, 1, 4, tzinfo=UTC)
    with pytest.raises(ValueError, match="bounds"):
        _convert(constructed_vendor_frame(), symbol="SPY")
    with pytest.raises(ValueError, match="outside"):
        _convert(
            constructed_vendor_frame(),
            symbol="SPY",
            request_start=datetime(2021, 1, 4, tzinfo=UTC),
            request_end=datetime(2023, 1, 4, tzinfo=UTC),
        )


def test_object_scalar_tags_negative_zero_and_integer_roundtrip() -> None:
    from app.research.cross_sectional.historical_capture import serialize_vendor_table

    index = pd.DatetimeIndex(
        ["2021-01-04", "2021-01-05", "2021-01-06", "2021-01-07", "2021-01-08", "2021-01-11"],
        tz="America/New_York",
        name=("original", "index"),
    )
    frame = pd.DataFrame(
        {
            "Scalar": pd.Series(
                [True, 2**80, -0.0, None, "text", float("nan")], index=index, dtype=object
            )
        }
    )
    frame.attrs = {"tuple-encoded-as-json-array": ("a", 1)}
    raw = serialize_vendor_table(frame)
    restored = api().deserialize_vendor_table(raw)
    assert serialize_vendor_table(restored) == raw
    assert restored.index.name == frame.index.name
    assert restored["Scalar"].iloc[2].hex() == "-0x0.0p+0"


@pytest.mark.parametrize(
    "damage",
    [
        "unknown-top",
        "unknown-tag",
        "multiple-tags",
        "malformed-float",
        "nonfinite-float-tag",
        "bad-int",
        "bad-bool",
        "bad-json",
        "narrow-int",
        "narrow-float",
        "tag-coercion",
        "bad-dtype",
        "index-zone",
        "index-naive",
        "row-length",
        "column-duplicate",
        "nonfinite-attrs",
    ],
)
def test_decoder_rejects_schema_unknown_tags_or_narrow_coercion(damage: str) -> None:
    from app.research.cross_sectional.historical_capture import serialize_vendor_table

    payload = json.loads(serialize_vendor_table(constructed_vendor_frame()))
    if damage == "unknown-top":
        payload["other"] = 1
    elif damage == "unknown-tag":
        payload["data"][0][0] = {"pickle": "no"}
    elif damage == "multiple-tags":
        payload["data"][0][0] = {"int": "1", "bool": True}
    elif damage == "malformed-float":
        payload["data"][0][0] = {"float_hex": "junk"}
    elif damage == "nonfinite-float-tag":
        payload["data"][0][0] = {"float_hex": "nan"}
    elif damage == "bad-int":
        payload["data"][0][5] = {"int": "1.5"}
    elif damage == "bad-bool":
        payload["data"][0][0] = {"bool": 1}
    elif damage == "bad-json":
        payload["data"][0][0] = {"json": 2.0}
    elif damage == "narrow-int":
        payload["dtypes"][5] = "int8"
    elif damage == "narrow-float":
        payload["dtypes"][0] = "float32"
        payload["data"][0][0] = {"float_hex": (0.1).hex()}
    elif damage == "tag-coercion":
        payload["dtypes"][0] = "int64"
    elif damage == "bad-dtype":
        payload["dtypes"][0] = "arbitrary-object-parser"
    elif damage == "index-zone":
        payload["timezone"] = "UTC"
    elif damage == "index-naive":
        payload["index"][0] = "2017-01-03T00:00:00"
    elif damage == "row-length":
        payload["data"][0].pop()
    elif damage == "column-duplicate":
        payload["columns"][1] = payload["columns"][0]
    else:
        payload["attrs"]["invalid"] = float("nan")
    with pytest.raises(ValueError):
        api().deserialize_vendor_table(json.dumps(payload).encode())


def test_decoder_rejects_duplicate_json_keys_and_invalid_json() -> None:
    for raw in (b'{"columns":[],"columns":[]}', b"not-json"):
        with pytest.raises(ValueError):
            api().deserialize_vendor_table(raw)


@given(price=st.integers(min_value=1, max_value=100000))
@settings(max_examples=16, deadline=None)
def test_half_adjustment_preserves_normalized_units_property(price: int) -> None:
    frame = constructed_vendor_frame()
    for column in ("Open", "High", "Low", "Close"):
        frame.loc[frame.index[:-1], column] = 2.0 * price
    frame.loc[frame.index[:-1], "Adj Close"] = float(price)
    converted = _convert(frame)
    assert all(bar.close == price and bar.adj_factor == 0.5 for bar in converted.bars)
    assert converted.splits == ((date(2026, 12, 9), 2.0),)
    assert converted.bars[1].timestamp_utc.hour == 4
