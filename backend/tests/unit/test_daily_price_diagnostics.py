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
