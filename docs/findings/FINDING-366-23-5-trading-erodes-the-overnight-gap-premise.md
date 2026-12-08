# FINDING-366: 23/5 trading (live 2026-12-06) erodes the `overnight_gap` premise and the project has no market-structure watch

- **Status:** Open — structural change confirmed live; per-strategy quantitative impact unmeasured
- **Date:** 2026-12-07
- **Severity:** Medium for the catalog (one strategy's cited premise is directly undermined); Low
  for live money right now (no `overnight_gap` position is open); **High as a process gap** — this
  project had no mechanism to notice a market-structure change at all, and learned about this one
  from Joe rather than from its own pipeline.
- **Affected:** `app/research/strategies/overnight_gap.py`; any future daily-bar strategy whose
  signal is defined on the close-to-open discontinuity. Also the implicit single-session
  assumption behind every `open`/`close` field the daily-bar engine consumes.
- **Relates to:** ADR-007 (vectorized daily-bar engine), ADR-015 (yfinance as primary source)

## What changed, externally

On **Sunday 2026-12-06**, Nasdaq and NYSE Arca began trading US equities **23 hours a day, five
days a week**, adding an overnight session running roughly **9pm–4am ET** with a one-hour daily
operational break. CBOE's EDGX, the Members Exchange, and 24 Exchange launched comparable
extended sessions at the same time. NYSE's own primary listing venue is **not** extending hours at
this stage, but NYSE-listed names trade overnight on Arca and the other venues. Stated motivation
is continuous access for non-US time zones, which commentary expects to give Asian-hours flow a
materially larger role in US price formation.

Sources: [Morgan Lewis](https://www.morganlewis.com/pubs/2026/12/nyse-arca-and-nasdaq-to-launch-23-hour-trading-sessions),
[Jones Day](https://www.jonesday.com/en/insights/2026/09/nyse-and-nasdaq-move-to-23hour-trading-day-overnight-session-is-an-evolution-but-not-yet-a-revolution),
[Nasdaq 23/5 hub](https://www.nasdaq.com/23-5-trading),
[CNBC](https://www.cnbc.com/video/2026/12/07/new-york-stock-exchange-and-nasdaq-launch-235-trading.html),
[UPI](https://www.upi.com/Top_News/US/2026/12/07/extended-market-trading-hours-start/9401796634641).

## Why it matters to this codebase

`OvernightGapStrategy` defines its signal as `gap = open_t / close_{t-1} - 1` and fades it, citing
Lou, Polk & Skouras (2019) on the overnight-versus-intraday tug of war. **That premise depends on
the close-to-open window being a genuine trading halt** — a period where information accumulates
without continuous price discovery, so the open gaps and then partially reverts. With near-
continuous 23-hour trading, that window is no longer a halt: prices discover continuously through
the former gap. Mechanically, the measured `open_t / close_{t-1}` gap should compress toward zero
and whatever reversion premium existed in it should migrate into (or dissipate across) the
overnight session itself.

**This is a premise change, not a performance observation.** The honest statement is that the
economic mechanism the strategy cites has been structurally altered going forward; the project has
NOT measured how much the gap distribution or its reversion actually changes, and cannot until
post-2026-12-06 bars accumulate.

Two further exposures worth stating explicitly, both currently unverified:

1. **Daily-bar semantics.** Everything downstream consumes `open`/`high`/`low`/`close` as if one
   regular session produced them. Whether yfinance's daily bars will begin incorporating overnight
   session prints into OHLC (or the official close definition shifts) is **not known here and was
   not assumed either way** — it needs a direct check against the vendor once post-change bars
   exist. If OHLC composition changes mid-series, every historical backtest spans two different
   definitions of the same field, which is a data-continuity problem far larger than one strategy.
2. **Execution/paper-broker timing.** The Alpaca paper path (ADR-021) submits against assumed
   session boundaries. Unexamined here.

## The real finding: there is no market-structure watch at all

The `overnight_gap` exposure is narrow and currently dormant. The process gap is not. This project
has rigorous machinery for statistical self-deception (PBO, DSR, purged CV, MinTRL, null
calibration) and **nothing whatsoever** that watches whether the market it trades still works the
way its strategies assume. A regime change of this size — exchange hours, the most basic
structural fact about a venue — reached the project only because Joe mentioned it in conversation
on 2026-12-07, a day after it went live.

Every strategy in the catalog carries a cited academic premise. Those premises have expiry
conditions (decimalization, tick-size changes, PFOF, settlement cycle changes, session hours), and
nothing in the pipeline checks them.

## Immediate disposition

- **No live-money action required.** The only `overnight_gap` position ever opened (KRE) is closed
  and recorded zero forward trades; the six currently-open paper positions are
  `ultimate_oscillator`, `dual_momentum` (x3), `williams_r`, and `PWR` — none gap-based.
- **`overnight_gap` is NOT removed from the catalog here.** Removing a strategy on a reasoned
  argument with zero measurement would be exactly the kind of unmeasured action this project's
  discipline forbids, and the ADR-056/058 precedent (a strategy added on a plausible premise,
  measured, and only then removed) is the pattern to follow. It should be re-measured once enough
  post-2026-12-06 bars exist to compare gap distributions across the boundary.
- A standing market-structure review mandate is added to both autonomy charters in the same commit
  as this finding, so this class of change is noticed by the pipeline rather than by Joe.

## Next step (pre-registration required before any conclusion)

Once ≥60 post-2026-12-06 trading days exist: compare the cross-sectional distribution of
`open_t / close_{t-1}` before and after the boundary on a fixed symbol set, and the realized
reversion of that gap, pre-registering the comparison and the reading rule in its own ADR first.
Do not read a few weeks of compressed gaps as proof — gap magnitude is volatility-dependent and
December is seasonally distinctive.
