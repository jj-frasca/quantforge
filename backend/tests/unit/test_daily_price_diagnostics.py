import sys
from decimal import InvalidOperation
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yfinance as yf
from scripts import shard_hunt

from app.data.sources.retry import RetryPolicy


@pytest.mark.parametrize(
    ("scenario", "category", "calls"),
    [
        ("provider_decimal", "source_or_decode/InvalidOperation", 2),
        ("nan_high", "normalize/InvalidOperation", 2),
        ("unavailable", "source_or_decode/OSError", 2),
        ("bad_volume", "source_or_decode/ValueError", 1),
        ("unknown", "source_or_decode/OtherError", 2),
        ("quality", "none", 1),
        ("healthy", "", 1),
        ("mixed", "", 3),
    ],
)
def test_daily_price_diagnostics(
    scenario: str,
    category: str,
    calls: int,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    requested = []
    payload = "token=SYNTHETIC_PRIVATE_PAYLOAD"

    def history(*args, **kwargs):
        requested.append(1)
        if scenario == "provider_decimal":
            raise InvalidOperation(payload)
        if scenario == "unavailable" or (scenario == "mixed" and len(requested) <= 2):
            raise OSError(payload) from ValueError("nested vendor detail")
        if scenario == "unknown":
            raise type("SyntheticPrivateClass", (Exception,), {})(payload)
        size = 600 if scenario in {"healthy", "mixed"} else 1
        price = 100 + np.sin(np.arange(size) / 8) + np.arange(size) / 100
        return pd.DataFrame(
            {
                "Open": price,
                "High": np.nan if scenario == "nan_high" else price + 1,
                "Low": price - 1,
                "Close": price,
                "Adj Close": price,
                "Volume": payload if scenario == "bad_volume" else 10000,
            },
            index=pd.bdate_range("2020-01-02", periods=size, tz="UTC"),
        )

    universe = tmp_path / "universe"
    universe.write_text("BAD\nSYN\n" if scenario == "mixed" else "SYN\n")
    pool = tmp_path / "pool.json"
    monkeypatch.setattr(sys, "argv", ["shard_hunt.py", "0", "1", str(universe), str(pool)])
    monkeypatch.setattr(shard_hunt, "POOL", tmp_path / "empty-prior")
    monkeypatch.setattr(shard_hunt, "CLOUD", RetryPolicy(attempts=2, base_delay=0))
    monkeypatch.setattr(shard_hunt, "STRATEGY_CATALOG", shard_hunt.STRATEGY_CATALOG[:1])
    monkeypatch.setattr(yf.Ticker, "history", history)
    monkeypatch.setattr(shard_hunt.SecEdgarFundamentalsSource, "fetch", lambda *args: None)
    if scenario in {"healthy", "mixed"}:
        shard_hunt.main()
        assert pool.is_file()
    else:
        with pytest.raises(SystemExit) as stopped:
            shard_hunt.main()
        assert stopped.value.code == 1
        assert not pool.exists()
    out, err = capsys.readouterr()
    assert len(requested) == calls
    assert payload not in out + err
    assert "SyntheticPrivateClass" not in out + err
    if scenario in {"healthy", "mixed"}:
        assert ("yield 50%" if scenario == "mixed" else "yield 100%") in out
        assert not err
    else:
        assert "yield 0% < 25% floor" in err
        counts = "none" if scenario == "quality" else f"{category}={calls}"
        assert err.rstrip().endswith(f"Observed price adapter failed attempts: {counts}")


def test_unrecognized_frame_preserves_exception_and_counts_unknown(monkeypatch):
    from datetime import UTC, datetime

    failure = ValueError("token=SYNTHETIC_PRIVATE_PAYLOAD")

    # Same function name as the provider boundary, different code identity.
    def _download_yf(*args):
        raise failure

    adapter = shard_hunt.DiscoveryPriceAdapter()
    monkeypatch.setattr(adapter, "_download", _download_yf)
    now = datetime.now(UTC)
    with pytest.raises(ValueError) as caught:
        adapter.fetch_price_bars("SYN", now, now)
    assert caught.value is failure
    assert adapter.failures == {("unknown", "ValueError"): 1}


# Each row is one independently injected field and its observed operation.
@pytest.mark.parametrize(
    ("field", "kind", "operation", "error", "calls"),
    [
        *(
            (f, "nan", "high_comparison", "InvalidOperation", 4)
            for f in ("Open", "High", "Close", "Adj Close")
        ),
        ("Low", "nan", "low_comparison", "InvalidOperation", 4),
        *(
            (f, k, "scale_quantize", "InvalidOperation", 4)
            for f in ("Open", "High", "Low")
            for k in ("inf", "-inf")
        ),
        ("Close", "inf", "bar_construction", "ValidationError", 1),
        ("Close", "-inf", "close_guard", "ValueError", 1),
        *(("Adj Close", k, "adjustment_factor", "InvalidOperation", 4) for k in ("inf", "-inf")),
        ("Volume", "nan", "", "ValueError", 1),
        *(("Volume", k, "", "OverflowError", 4) for k in ("inf", "-inf")),
        ("High", "1e100", "scale_quantize", "InvalidOperation", 4),
        ("context", "6", "adjustment_factor", "InvalidOperation", 4),
        ("Close", "0", "close_guard", "ValueError", 1),
        ("Close", "-1", "close_guard", "ValueError", 1),
        ("Volume", "-1", "bar_construction", "ValidationError", 1),
        ("frame", "empty", "", "", 1),
        *(("control", k, "", "", 1) for k in ("ordinary", "split", "dividend")),
        ("mixed", "nan", "high_comparison", "InvalidOperation", 4),
    ],
)
def test_operation_matrix(field, kind, operation, error, calls, monkeypatch, tmp_path, capsys):
    from dataclasses import replace
    from decimal import localcontext

    universe = tmp_path / "universe"
    universe.write_text("SYN\n")
    pool = tmp_path / "out"
    n = 600 if field == "control" else 1
    adj = 100 + np.sin(np.arange(n) / 8) + np.arange(n) / 100
    factor = np.ones(n)
    if kind in ("split", "dividend"):
        factor[:300] = 0.5 if kind == "split" else 0.98
    frame = pd.DataFrame(
        {
            "Open": adj / factor,
            "High": (adj + 1) / factor,
            "Low": (adj - 1) / factor,
            "Close": adj / factor,
            "Adj Close": adj,
            "Volume": 10000.0,
        },
        index=pd.bdate_range("2020-01-02", periods=n, tz="UTC"),
    )
    altered = ("Open", "Low") if field == "mixed" else (field,)
    for column in altered:
        if column in frame:
            frame.loc[frame.index[0], column] = float(kind)
    if kind == "empty":
        frame = frame.iloc[:0]
    from unittest.mock import Mock

    history = Mock(return_value=frame)
    monkeypatch.setattr(yf.Ticker, "history", history)
    monkeypatch.setattr(sys, "argv", ["shard_hunt.py", "0", "1", str(universe), str(pool)])
    monkeypatch.setattr(shard_hunt, "POOL", tmp_path / "prior")
    monkeypatch.setattr(
        shard_hunt, "CLOUD", replace(shard_hunt.CLOUD, base_delay=0, min_interval=0)
    )
    monkeypatch.setattr(shard_hunt, "STRATEGY_CATALOG", shard_hunt.STRATEGY_CATALOG[:1])
    monkeypatch.setattr(shard_hunt.SecEdgarFundamentalsSource, "fetch", lambda *_: None)
    with localcontext() as ctx:
        if field == "context":
            ctx.prec = 6
        if field == "control":
            shard_hunt.main()
        else:
            with pytest.raises(SystemExit) as stopped:
                shard_hunt.main()
            assert stopped.value.code == 1
    out, err = capsys.readouterr()
    assert history.call_count == calls
    assert pool.exists() == (field == "control")
    if field == "control":
        assert "yield 100%" in out and not err
        return
    assert "yield 0% < 25% floor" in err
    stage = "normalize" if operation else "source_or_decode"
    assert err.rstrip().endswith(f"{stage}/{error}={calls}" if error else "attempts: none")
    if operation:
        counts = []
        for col in frame.columns:
            name = col.lower().replace(" ", "_")
            classification = (
                "nonfinite" if col in altered and kind in ("nan", "inf", "-inf") else "finite"
            )
            counts.append(f"{name}/{classification}={calls}")
        assert err.splitlines()[0] == (
            f"Normalization operations: {operation}={calls}; row field classes: "
            + ", ".join(sorted(counts))
        )
    else:
        assert "Normalization operations" not in err


@pytest.mark.parametrize("fault", ["digest", "code", "observer"])
def test_unknown_mapping_and_observer_failure(monkeypatch, fault):
    from datetime import UTC, datetime
    from decimal import getcontext

    from app.data.normalizers.ohlcv import RawBar

    now = datetime.now(UTC)
    adapter = shard_hunt.DiscoveryPriceAdapter()
    monkeypatch.setattr(adapter, "_download", lambda *_: [RawBar(now, 1, 2, 1, 0, 1, 1)])

    def broken(*args):
        raise RuntimeError("SYNTHETIC_PRIVATE")

    shard_hunt._verified_codes.cache_clear()
    try:
        if fault == "digest":
            monkeypatch.setattr(shard_hunt, "_NORMALIZER_SHA256", "0" * 64)
        elif fault == "code":
            monkeypatch.setattr(shard_hunt.ohlcv, "_scaled", broken)
        else:
            monkeypatch.setattr(shard_hunt, "_row_detail", broken)
        before = getcontext().copy()
        with pytest.raises(ValueError, match="raw close must be > 0"):
            adapter.fetch_price_bars("SYN", now, now)
        assert getcontext().flags == before.flags
        assert getcontext().prec == before.prec
        assert adapter.failures == {("normalize", "ValueError"): 1}
        assert adapter.operations == {"unknown": 1}
        assert not adapter.row_fields
    finally:
        shard_hunt._verified_codes.cache_clear()


def test_observer_bug_never_masks_identical_original(monkeypatch):
    from datetime import UTC, datetime

    failure = ValueError("SYNTHETIC_PRIVATE")

    def fail(*args):
        raise failure

    def broken(*args):
        raise RuntimeError("observer")

    adapter = shard_hunt.DiscoveryPriceAdapter()
    monkeypatch.setattr(adapter, "_download", fail)
    monkeypatch.setattr(adapter, "_record_failure", broken)
    now = datetime.now(UTC)
    with pytest.raises(ValueError) as caught:
        adapter.fetch_price_bars("SYN", now, now)
    assert caught.value is failure


@pytest.mark.parametrize("subclass", [False, True])
def test_inert_field_observation_only(monkeypatch, subclass):
    from datetime import UTC, datetime

    from app.data.normalizers.ohlcv import RawBar

    class Trap:
        def __float__(self):
            pytest.fail("unsafe conversion")

        def __repr__(self):
            pytest.fail("unsafe representation")

    class Derived(RawBar):
        pass

    now = datetime.now(UTC)
    row = (Derived if subclass else RawBar)(now, Trap(), 2, 1, 0, 1, 1)
    adapter = shard_hunt.DiscoveryPriceAdapter()
    monkeypatch.setattr(adapter, "_download", lambda *_: [row])
    with pytest.raises(ValueError):
        adapter.fetch_price_bars("SYN", now, now)
    assert adapter.operations == {"close_guard": 1}
    if subclass:
        assert not adapter.row_fields
    else:
        assert adapter.row_fields["open/unknown"] == 1
        assert sum(adapter.row_fields.values()) == 6
