# Preflight RED trace excerpts

These are bounded excerpts transcribed from actual foreground tool outputs in
this agent's retained conversation. They are excerpts, not complete raw logs or
new test executions. Intervening traceback frames and marker-only blank lines
are omitted. Each failure was observed before its corresponding patch.
Elapsed pytest times below are copied from the result lines; wall-clock dates
are omitted because the retained outputs did not supply them. No target source
or provider was accessed to produce this record.

## Initial missing preflight module

Command observed:

```text
UV_CACHE_DIR=/tmp/qf-uv-cache uv run --directory backend pytest -q -x tests/unit/test_historical_preflight.py
```

Exact output excerpts:

```text
________ test_admission_refuses_outside_original_window_before_any_root ________

    def test_admission_refuses_outside_original_window_before_any_root(tmp_path, monkeypatch):
>       module = api()
                 ^^^^^

E   ModuleNotFoundError: No module named 'app.research.cross_sectional.historical_preflight'

FAILED tests/unit/test_historical_preflight.py::test_admission_refuses_outside_original_window_before_any_root
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed, 1 warning in 0.41s
```

## Durable decision clock versus earlier candidate ledger

Command observed:

```text
UV_CACHE_DIR=/tmp/qf-uv-cache uv run --directory backend pytest -q -x tests/unit/test_historical_preflight.py -k regress
```

Exact output excerpts:

```text
______ test_continuation_cannot_regress_below_durable_seal_decision_clock ______

        session.seal("ADMISSION_READY", {"constructed": True})
        regressed = module.ClockReading(reading.utc + timedelta(seconds=3), 101.5, "test-boot")
>       with pytest.raises(ValueError, match="monotonic"):
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       Failed: DID NOT RAISE ValueError

FAILED tests/unit/test_historical_preflight.py::test_continuation_cannot_regress_below_durable_seal_decision_clock
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed, 22 deselected, 1 warning in 1.29s
```

## Quarantined failure detail escaped through stdout

Command observed:

```text
UV_CACHE_DIR=/tmp/qf-uv-cache uv run --directory backend pytest -q -x tests/unit/test_historical_preflight.py -k source_os
```

Exact output excerpts:

```text
_ test_driver_records_source_os_and_method_failures_without_retry[source-UNEVALUABLE] _

        public_output = capsys.readouterr().out
>       assert "constructed unsupported source" not in public_output
E       assert 'constructed...orted source' not in '{"reason":"...VALUABLE"}\n'
E         'constructed unsupported source' is contained here:
E           {"reason":"SourceFailure: constructed unsupported source","status":"UNEVALUABLE"}
E         ?                           ++++++++++++++++++++++++++++++

FAILED tests/unit/test_historical_preflight.py::test_driver_records_source_os_and_method_failures_without_retry[source-UNEVALUABLE]
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed, 33 deselected, 1 warning in 1.43s
```

## Expired pre-claim audit reached the economic deadline check

Command observed:

```text
UV_CACHE_DIR=/tmp/qf-uv-cache uv run --directory backend pytest -q -x tests/unit/test_historical_preflight.py -k 'expired_offline_audit or audit_source_failure or vendor_cache'
```

Exact output excerpts:

```text
___________ test_expired_offline_audit_before_claims_is_unevaluable ____________

        expired = module.ClockReading(reading.utc + timedelta(hours=48), 172900.0, "test-boot")
        with pytest.raises(driver.capture.SourceFailure, match="audit"):
>           module.load_continuation(repo, acquisition=False, read=lambda: expired, sleep=lambda _: None)

app/research/cross_sectional/historical_preflight.py:320: in load_continuation
    session.check(acquisition=acquisition)

>           raise ValueError(f"{kind} deadline elapsed; no renewal")
E           ValueError: final economic deadline elapsed; no renewal

FAILED tests/unit/test_historical_preflight.py::test_expired_offline_audit_before_claims_is_unevaluable
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed, 36 deselected, 1 warning in 0.97s
```

The separate, pre-patch classification/cache command was also observed:

```text
UV_CACHE_DIR=/tmp/qf-uv-cache uv run --directory backend pytest -q tests/unit/test_historical_preflight.py -k 'audit_source_failure or vendor_cache'
```

Exact classification excerpt from that output:

```text
_ test_driver_audit_source_failure_does_not_become_incomplete_from_deadline_word _

        driver._failure(session, driver.capture.SourceFailure("audit deadline expired before claims approval"))
>       assert json.loads((root / "TERMINAL.json").read_bytes())["status"] == "UNEVALUABLE"
E       AssertionError: assert 'INCOMPLETE' == 'UNEVALUABLE'
E         - UNEVALUABLE
E         + INCOMPLETE

FAILED tests/unit/test_historical_preflight.py::test_driver_audit_source_failure_does_not_become_incomplete_from_deadline_word
FAILED tests/unit/test_historical_preflight.py::test_vendor_cache_is_quarantined_before_any_ticker_or_history
2 failed, 37 deselected, 1 warning in 0.98s
```

## Gzip-only fixture exposed the old raw-log requirement

Command observed:

```text
UV_CACHE_DIR=/tmp/qf-uv-cache uv run --directory backend pytest -q -x tests/unit/test_historical_preflight.py -k 'pins_reviewed_core'
```

Exact output excerpts:

```text
_______ test_admission_pins_reviewed_core_plus_exact_prerequisite_files ________

>       session = module.admit_actual(repo, read=lambda: reading, sleep=lambda _: None)
                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

app/research/cross_sectional/historical_preflight.py:220: in approved_manifest
    if log_path.is_symlink() or digest(log_path.read_bytes()) != receipt["log_sha256"]:
                                       ^^^^^^^^^^^^^^^^^^^^^

FAILED tests/unit/test_historical_preflight.py::test_admission_pins_reviewed_core_plus_exact_prerequisite_files
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed, 41 deselected, 1 warning in 7.40s
```

The same traceback's `self` value identified the obsolete raw filename; its
original temporary path is retained verbatim here:

```text
self = PosixPath('/private/var/folders/v9/33ly_cl50d90g4r3pr6pl_km0000gn/T/pytest-of-joefrasca/pytest-1496/test_admission_pins_reviewed_c0/docs/evidence/ADR-453/actual-preflight/conformance.log')
```

## Known vendor exception escaped the expected source-failure boundary

Command observed:

```text
UV_CACHE_DIR=/tmp/qf-uv-cache uv run --directory backend pytest -q -x tests/unit/test_historical_preflight.py -k 'known_vendor_boundary or installed_spy'
```

Exact output excerpts:

```text
_ test_known_vendor_boundary_failures_are_expected_source_failures[yf-ticker] __

        with pytest.raises(driver.capture.SourceFailure):
>           driver.vendor_fetch("CONSTRUCTED", reading.utc, reading.utc)

scripts/historical_original_portfolio_study.py:56: in vendor_fetch
    frame: pd.DataFrame = yf.Ticker(symbol).history(
                          ^^^^^^^^^^^^^^^^^

    def ticker(symbol):
        if site == "ticker":
>           raise exception
E           yfinance.exceptions.YFException: constructed

FAILED tests/unit/test_historical_preflight.py::test_known_vendor_boundary_failures_are_expected_source_failures[yf-ticker]
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed, 52 deselected, 1 warning in 4.41s
```

## Actual installed SPY lazy loader attempted current timezone bootstrap

Command observed:

```text
UV_CACHE_DIR=/tmp/qf-uv-cache uv run --directory backend pytest -q -x tests/unit/test_historical_preflight.py -k installed_spy
```

Exact output excerpts:

```text
__ test_installed_spy_lazy_history_never_bootstraps_current_timezone_or_info ___

        try:
>           assert driver.vendor_fetch("SPY", start, end) is frame
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

scripts/historical_original_portfolio_study.py:56: in vendor_fetch
    frame: pd.DataFrame = yf.Ticker(symbol).history(
.venv/lib/python3.12/site-packages/yfinance/utils.py:124: in wrapper
    result = func(*args, **kwargs)
             ^^^^^^^^^^^^^^^^^^^^^
.venv/lib/python3.12/site-packages/yfinance/base.py:156: in history
    return self._lazy_load_price_history().history(*args, **kwargs)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.venv/lib/python3.12/site-packages/yfinance/base.py:162: in _lazy_load_price_history
    self._price_history = PriceHistory(self._data, self.ticker, self._get_ticker_tz(timeout=10))
                                                                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
.venv/lib/python3.12/site-packages/yfinance/base.py:177: in _get_ticker_tz
    tz = self._fetch_ticker_tz(timeout)
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    def forbidden(*args, **kwargs):
>       pytest.fail("current SPY timezone chart/info bootstrap is forbidden")
E       Failed: current SPY timezone chart/info bootstrap is forbidden

FAILED tests/unit/test_historical_preflight.py::test_installed_spy_lazy_history_never_bootstraps_current_timezone_or_info
!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!
1 failed, 60 deselected, 1 warning in 2.39s
```

That test used the installed Ticker/lazy loader, forbade `_fetch_ticker_tz` and
`get_info`, and mocked `PriceHistory.history`. The forbidden intercept stopped
before HTTP. Its price frame was constructed, not downloaded. All other source
and classification witnesses above likewise used constructed/local fixtures.
