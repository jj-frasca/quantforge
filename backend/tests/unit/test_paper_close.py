"""Invented Alpaca-style daily labels and offline driver checks."""

from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from unittest.mock import Mock

import pandas as pd
import pytest
from scripts import paper

from app.data.models import DataQualityReport
from app.data.sources.alpaca import AlpacaDataAdapter
from app.research.dataset import ResearchDataset
from app.research.lab.history import RECENT_HISTORY_START
from app.research.lab.paper import JsonFilePaperPortfolio, PaperPosition, evaluate_forward
from app.research.lab.paper_close import (
    NY,
    initialization_start,
    require_bars,
    require_book,
    session,
)
from app.research.strategies.catalog import STRATEGY_CATALOG

NOW = datetime(2026, 12, 30, 22, tzinfo=UTC)
PRIOR = datetime(2026, 12, 23, 22, tzinfo=UTC)
LABEL = datetime(2026, 12, 30, 5, tzinfo=UTC)


def bars(now: datetime, defect: str = "", symbol: str = "LAAA") -> ResearchDataset:
    index = pd.bdate_range("2026-12-01", now.date(), tz=NY)
    if defect != "extra_holiday":
        index = index[index.day != 25]
    if defect == "stale":
        index = index[:-1]
    if defect == "gap":
        index = index[index.day != 24]  # early close is a session
    if defect == "old_gap":
        index = index[index.day != 22]
    if defect == "intraday":
        index += pd.Timedelta(hours=1)
    frame = pd.DataFrame({"close": [100.0 + i for i in range(len(index))]}, index=index)
    frame["volume"] = 1000
    if defect == "warmup_gap":
        frame = frame[frame.index.day != 14]
    if defect == "weekend_gap":
        frame = frame[frame.index.day != 18]
    if defect == "weekend_truncated":
        frame = frame[frame.index.day >= 21]
    if defect == "zero_volume":
        frame.iloc[-1, 1] = 0
    return ResearchDataset(
        frame=frame,
        quality_report=DataQualityReport(symbol=symbol, source="alpaca", checked_at=now),
        source="alpaca",
        adapter_version="fixture",
        start=RECENT_HISTORY_START,
        end=now,
        git_commit_hash="a" * 40,
    )


@pytest.mark.parametrize("defect", ["gap", "stale", "intraday", "extra_holiday", "zero_volume"])
def test_bars_are_complete_and_current(defect: str) -> None:
    with pytest.raises(ValueError):
        require_bars(bars(NOW, defect), LABEL, session(PRIOR))


def _offline(
    monkeypatch: pytest.MonkeyPatch, path: Path, fetch: Mock, fallback: bool = False
) -> None:
    monkeypatch.setattr(paper, "PORTFOLIO", path)
    monkeypatch.setattr(paper, "datetime", Mock(now=Mock(return_value=NOW)))
    monkeypatch.setattr(paper, "get_settings", Mock())
    adapter = Mock(source="yfinance" if fallback else "alpaca")
    monkeypatch.setattr(paper, "build_data_adapter", Mock(return_value=adapter))
    monkeypatch.setattr(paper, "current_git_revision", Mock(return_value="a" * 40))
    pool = Mock()
    pool.all.return_value = []
    monkeypatch.setattr(paper, "PartitionedExperimentStore", Mock(return_value=pool))
    monkeypatch.setattr(paper, "fetch_research_dataset", fetch)


@pytest.mark.parametrize(
    "defect",
    [
        "",
        "gap",
        "old_gap",
        "warmup_gap",
        "weekend_gap",
        "weekend_truncated",
        "vendor_bad_offset",
        "old_preclose",
        "vendor_zero_volume",
        "vendor_zero_trades",
        "vendor_naive",
        "stale",
        "intraday",
        "outage",
        "fallback",
        "extra_holiday",
        "zero_volume",
    ],
)
@pytest.mark.parametrize("unscored", [False, True])
def test_accrual_refuses_incomplete_and_repeated_publication(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, defect: str, unscored: bool
) -> None:
    path = tmp_path / "fixture.json"
    store = JsonFilePaperPortfolio(path)
    freeze = {"warmup_gap": 15, "weekend_gap": 19, "weekend_truncated": 19}.get(defect, 21)
    p = PaperPosition(
        symbol="LAAA",
        strategy_name="sma",
        parameters={"fast": 2, "slow": 4},
        frozen_at=datetime(2026, 12, freeze, 22, tzinfo=UTC),
    )
    anchor = PRIOR.replace(hour=15) if defect == "old_preclose" else PRIOR
    store.save(
        [p if unscored else p.model_copy(update={"score": evaluate_forward(p, bars(anchor))})]
    )
    before = path.read_bytes()
    fetch = Mock(return_value=bars(NOW, defect))
    if defect.startswith("vendor_"):
        row = {"t": "2026-12-30T05:00:00Z", "o": 10, "h": 11, "l": 9, "c": 10, "v": 20, "n": 5}
        defects: dict[str, dict[str, object]] = {
            "vendor_zero_volume": {"v": 0},
            "vendor_zero_trades": {"n": 0},
            "vendor_bad_offset": {"t": "2026-12-30T00:00:00-04:60"},
            "vendor_naive": {"t": "2026-12-30T05:00:00"},
        }
        row.update(defects[defect])

        def malformed(*args: object, **kwargs: object) -> ResearchDataset:
            vendor = AlpacaDataAdapter("fixture", "fixture", fetcher=lambda *_: [row])
            vendor.fetch_price_bars("LAAA", PRIOR, NOW)
            return bars(NOW)  # accepting a malformed vendor row would allow publication

        fetch.side_effect = malformed
    if defect == "outage":
        fetch.side_effect = OSError("invented outage")
    _offline(monkeypatch, path, fetch, fallback=defect == "fallback")
    if defect not in ("", "old_preclose"):
        with pytest.raises(ValueError):
            paper.main()
        assert path.read_bytes() == before
        return

    paper.main()
    first = path.read_bytes()
    assert first != before
    score = store.positions()[0].score
    assert score and score.as_of == LABEL and score.forward_bars == 6
    paper.main()
    assert path.read_bytes() == first
    fetch.assert_called_once()


def _position(symbol: str, now: datetime, defect: str = "") -> PaperPosition:
    p = PaperPosition(
        symbol=symbol,
        strategy_name="sma",
        parameters={"fast": 2, "slow": 4},
        frozen_at=datetime(2026, 12, 21, 22, tzinfo=UTC),
    )
    return p.model_copy(update={"score": evaluate_forward(p, bars(now, defect, symbol))})


@pytest.mark.parametrize(
    "case",
    [
        "missing",
        "empty",
        "mapping",
        "symlink",
        "duplicate_keys",
        "duplicate",
        "mixed",
        "preclose",
        "future",
        "same_day_gap",
        "same_day_extra",
        "stale_exit",
        "different_batch",
        "complete",
    ],
)
def test_starting_book_fails_closed_before_admission_or_vendor_access(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    path = tmp_path / "fixture.json"
    current = _position("LAAA", NOW)
    old = _position("LBBB", PRIOR)
    other = _position("LBBB", NOW)
    store = JsonFilePaperPortfolio(path)
    if case == "empty":
        store.save([])
    elif case == "mapping":
        path.write_text("{}")
    elif case == "symlink":
        other_path = tmp_path / "other.json"
        JsonFilePaperPortfolio(other_path).save([old])
        path.symlink_to(other_path)
    elif case == "duplicate_keys":
        store.save([old])
        path.write_text(path.read_text().replace('"symbol":', '"symbol": "LBBB", "symbol":', 1))
    elif case == "duplicate":
        store.save([old, old])
    elif case == "mixed":
        store.save([current, old])
    elif case == "preclose":
        store.save([_position("LAAA", NOW.replace(hour=15))])
    elif case == "future":
        store.save([_position("LAAA", NOW.replace(day=31))])
    elif case in ("same_day_gap", "same_day_extra"):
        store.save([_position("LAAA", NOW, "gap" if case == "same_day_gap" else "extra_holiday")])
    elif case == "stale_exit":
        store.save(
            [
                current,
                old.model_copy(
                    update={"status": "closed", "closed_at": NOW, "exit_reasons": ["fixture"]}
                ),
            ]
        )
    elif case == "different_batch":
        store.save([current, _position("LBBB", NOW.replace(hour=21, minute=30))])
    elif case == "complete":
        store.save([current, other])
    before = path.read_bytes() if path.exists() else None
    pool = Mock()
    pool.return_value.all.return_value = [Mock(symbol="LNEW", graduate=Mock(strategy_name="sma"))]
    monkeypatch.setattr(paper, "PORTFOLIO", path)
    monkeypatch.setattr(paper, "datetime", Mock(now=Mock(return_value=NOW)))
    monkeypatch.setattr(paper, "PartitionedExperimentStore", pool)
    settings, fetch = Mock(), Mock()
    monkeypatch.setattr(paper, "get_settings", settings)
    monkeypatch.setattr(paper, "fetch_research_dataset", fetch)
    if case == "complete":
        paper.main()
    else:
        with pytest.raises(ValueError):
            paper.main()
    assert (path.read_bytes() if path.exists() else None) == before
    pool.assert_not_called()
    fetch.assert_not_called()
    settings.assert_not_called()


@pytest.mark.parametrize("freeze,gap,count", [(15, 14, 10), (19, 18, 7)])
def test_equal_forward_counts_can_hide_a_different_first_return(
    freeze: int, gap: int, count: int
) -> None:
    p = PaperPosition(
        symbol="LAAA",
        strategy_name="sma",
        parameters={"fast": 2, "slow": 4},
        frozen_at=datetime(2026, 12, freeze, 22, tzinfo=UTC),
    )
    source = bars(NOW)
    frame = source.frame
    for day, price in {14: 102, 15: 108, 16: 111, 17: 117, 18: 118, 21: 121}.items():
        frame.loc[frame.index.day == day, "close"] = price
    full = replace(source, frame=frame)
    broken = replace(source, frame=frame[frame.index.day != gap])
    good, bad = (evaluate_forward(p, sample) for sample in (full, broken))
    assert good.forward_bars == bad.forward_bars == count
    a, b = good.forward_equity[0], bad.forward_equity[0]
    if freeze == 15:
        assert a.strategy_equity == pytest.approx(0.970222222)
        assert b.strategy_equity == pytest.approx(1.027777778)
    else:
        assert a.buy_and_hold_equity == pytest.approx(121 / 118)
        assert b.buy_and_hold_equity == pytest.approx(121 / 117)
    require_bars(full, LABEL, p.frozen_at)
    with pytest.raises(ValueError, match="anchor"):
        require_bars(broken, LABEL, p.frozen_at)


def test_exceptional_exchange_closure_and_preceding_anchor() -> None:
    source = bars(NOW)
    end = datetime(2025, 1, 10, 22, tzinfo=UTC)
    frame = source.frame.iloc[:2]
    frame.index = pd.DatetimeIndex(["2025-01-08", "2025-01-10"], tz=NY)
    data = replace(source, start=datetime(2025, 1, 7, tzinfo=UTC), end=end, frame=frame)
    label = datetime(2025, 1, 10, 5, tzinfo=UTC)
    require_bars(data, label, end.replace(day=9))
    with pytest.raises(ValueError, match="anchor"):
        require_bars(replace(data, frame=frame.iloc[1:]), label, end.replace(day=9))


@pytest.mark.parametrize("scored", [False, True])
@pytest.mark.parametrize("first,expected", [(10, 0.970222222), (11, 0.999), (14, 1.0)])
def test_contiguous_short_prefix_cannot_publish(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, scored: bool, first: int, expected: float
) -> None:
    p = PaperPosition(
        symbol="LAAA",
        strategy_name="sma",
        parameters={"fast": 2, "slow": 4},
        frozen_at=NOW.replace(day=15),
    )
    source = bars(NOW)
    frame = source.frame
    for day, price in {14: 102, 15: 108, 16: 111, 17: 117, 18: 118, 21: 121}.items():
        frame.loc[frame.index.day == day, "close"] = price
    data = replace(source, frame=frame[frame.index.day >= first])
    raw = evaluate_forward(p, data)
    assert raw.forward_bars == 10
    assert raw.forward_equity[0].strategy_equity == pytest.approx(expected)
    assert initialization_start(p, source.start) == LABEL.replace(day=10)
    path = tmp_path / "fixture.json"
    store = JsonFilePaperPortfolio(path)
    if scored:
        prior = replace(
            source,
            end=PRIOR,
            frame=frame[frame.index.day <= 23],
            quality_report=bars(PRIOR).quality_report,
        )
        p = p.model_copy(update={"score": evaluate_forward(p, prior)})
    store.save([p])
    before = path.read_bytes()
    fetch = Mock(return_value=data)
    _offline(monkeypatch, path, fetch)
    if first == 10:
        paper.main()
        assert store.positions()[0].score == raw
        paper.main()
    else:
        with pytest.raises(ValueError, match="warmup"):
            paper.main()
        assert path.read_bytes() == before
    fetch.assert_called_once()
    assert fetch.call_args.args[2] == source.start


@pytest.mark.parametrize(
    "strategy,params,count",
    [
        ("sma", {"fast": 2, "slow": 4}, 4),
        ("triple_ma_alignment", {"fast": 1, "medium": 2, "slow": 6}, 6),
        ("momentum", {"lookback": 3, "skip": 2}, 6),
        ("mean_reversion", {"window": 6}, 6),
        ("rsi_mean_reversion", {"window": 4}, 5),
        ("narrow_range_breakout", {"window": 5}, 6),
        ("residual_momentum", {"mean_window": 3, "lookback": 4, "skip": 1}, 8),
        ("stochastic_oscillator", {"k_window": 4, "d_window": 3}, 6),
        ("coppock_curve", {"roc_short": 2, "roc_long": 3, "wma_window": 4}, 7),
        ("vol_targeted_sma", {"fast": 2, "slow": 4, "vol_window": 5}, 6),
        ("vol_managed_momentum", {"lookback": 6, "vol_window": 5}, 7),
        ("dual_momentum", {"lookback": 3, "trend_window": 6}, 6),
        ("trend_filtered_mean_reversion", {"z_window": 3, "trend_window": 6}, 6),
        ("overnight_gap", {}, 2),
    ],
)
def test_exact_rolling_inputs_include_preceding_close(
    strategy: str, params: dict[str, int | float], count: int
) -> None:
    # Saturday after Christmas. The last eligible close is Thursday's early close.
    p = PaperPosition(
        symbol="LAAA", strategy_name=strategy, parameters=params, frozen_at=NOW.replace(day=26)
    )
    sessions = [15, 16, 17, 18, 21, 22, 23, 24]
    needed = LABEL.replace(day=sessions[-count])
    assert initialization_start(p, RECENT_HISTORY_START) == needed
    assert initialization_start(p, needed) == needed
    with pytest.raises(ValueError, match="cannot initialize"):
        initialization_start(p, needed.replace(minute=1))


@pytest.mark.parametrize(
    "strategy,params",
    [
        ("macd_crossover", {"fast": 2, "slow": 4, "signal": 3}),
        ("donchian_breakout", {"lookback": 4}),
        ("squeeze_breakout", {"window": 4}),
    ],
)
@pytest.mark.parametrize("late", [True, False])
def test_recursive_or_carried_state_needs_requested_origin(
    strategy: str,
    params: dict[str, int | float],
    late: bool,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Request begins on a Saturday. The first eligible label is Monday Dec 7.
    start = NOW.replace(day=5)
    p = PaperPosition(
        symbol="LAAA", strategy_name=strategy, parameters=params, frozen_at=NOW.replace(day=21)
    )
    assert initialization_start(p, start) == LABEL.replace(day=7)
    source = bars(NOW)
    frame = source.frame
    frame["high"], frame["low"] = frame["close"] + 1, frame["close"] - 1
    data = replace(source, start=start, frame=frame[frame.index.day >= (8 if late else 7)])
    monkeypatch.setattr(paper, "RECENT_HISTORY_START", start)
    path = tmp_path / "fixture.json"
    store = JsonFilePaperPortfolio(path)
    store.save([p])
    before = path.read_bytes()
    _offline(monkeypatch, path, Mock(return_value=data))
    if late:
        with pytest.raises(ValueError, match="warmup"):
            paper.main()
        assert path.read_bytes() == before
    else:
        paper.main()
        assert store.positions()[0].score == evaluate_forward(p, data)


def test_supported_catalog_defaults_and_unknown_strategy() -> None:
    for strategy in STRATEGY_CATALOG:
        p = PaperPosition(symbol="LAAA", strategy_name=strategy.name, parameters={}, frozen_at=NOW)
        assert initialization_start(p, RECENT_HISTORY_START) <= LABEL
    unknown = PaperPosition(symbol="LAAA", strategy_name="unreviewed", parameters={}, frozen_at=NOW)
    with pytest.raises(ValueError):
        initialization_start(unknown, RECENT_HISTORY_START)


def test_stateful_origin_does_not_waive_rolling_minimum() -> None:
    p = PaperPosition(
        symbol="LAAA",
        strategy_name="donchian_breakout",
        parameters={"lookback": 4},
        frozen_at=NOW.replace(day=15),
    )
    with pytest.raises(ValueError, match="cannot initialize"):
        initialization_start(p, LABEL.replace(day=10))


@pytest.mark.parametrize("closed", [True, False])
def test_exit_and_new_admission_need_verified_history(closed: bool) -> None:
    p = PaperPosition(
        symbol="LAAA",
        strategy_name="sma",
        parameters={"fast": 2, "slow": 4},
        frozen_at=NOW.replace(day=15) if closed else NOW,
    )
    data = bars(NOW)
    p = p.model_copy(update={"score": evaluate_forward(p, data)})
    if closed:
        p = p.model_copy(update={"status": "closed", "closed_at": NOW, "exit_reasons": ["fixture"]})
    needed = LABEL.replace(day=10 if closed else 24)
    require_book([p], LABEL, NOW, requested_start=data.start, first_bars={p.symbol: needed})
    for incomplete in ({}, {p.symbol: LABEL.replace(day=11 if closed else 28)}):
        with pytest.raises(ValueError, match="warmup"):
            require_book([p], LABEL, NOW, requested_start=data.start, first_bars=incomplete)
    with pytest.raises(ValueError, match="evidence"):
        require_book([p], LABEL, NOW, requested_start=needed, first_bars={p.symbol: needed})


@pytest.mark.parametrize("short_first", [True, False])
def test_every_fetch_for_one_symbol_must_meet_longest_window(
    short_first: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    p = PaperPosition(
        symbol="LAAA",
        strategy_name="sma",
        parameters={"fast": 2, "slow": 4},
        frozen_at=NOW.replace(day=15),
    )
    shorter = PaperPosition(
        symbol=p.symbol,
        strategy_name="momentum",
        parameters={"lookback": 1, "skip": 0},
        frozen_at=p.frozen_at,
    )
    source = bars(NOW)
    frame = source.frame
    short = replace(source, frame=frame[frame.index.day >= 11])
    path = tmp_path / "fixture.json"
    JsonFilePaperPortfolio(path).save([p, shorter])
    before = path.read_bytes()
    fetch = Mock(side_effect=[short, source] if short_first else [source, short])
    _offline(monkeypatch, path, fetch)
    with pytest.raises(ValueError, match="warmup"):
        paper.main()
    assert path.read_bytes() == before
