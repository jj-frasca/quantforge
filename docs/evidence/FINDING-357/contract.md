# FINDING-357 pre-registered premise check (ADR-429 review requirement)

Frozen and committed before any fetch for this study (autonomous Claude session #370,
2026-12-07). The runner is `runner.py` beside this file.

## Question

ADR-429 assumes that EDGAR per-share facts are in the split basis as of their filing
date: a 10-K restates EPS for splits effective before it is filed, and not for later ones.
Its pre-implementation review required this to be checked on real filings first. The check:
for the same fiscal period, does EPS reported in a 10-K filed **before** a split's ex-date
differ from EPS for that period in a 10-K filed **on or after** it by the split ratio?

## Sample (fixed)

The 36 symbols with at least one split in `docs/evidence/FINDING-356/result.json`. No ADR-418
roster issuer is among them, because FINDING-356 excluded them.

## Procedure

Per symbol: SEC companyfacts (generic client UA). Use the first of `EarningsPerShareDiluted`
and `EarningsPerShareBasic` that has annual (300-400 day) 10-K-family `USD/shares` rows. Fetch yfinance `Ticker.history(start=
earliest fact end, auto_adjust=False, actions=True)` and take its `Stock Splits` events
`(ex-date e, ratio r = new/old)`.

For each split `(e, r)` and each annual duration period `(start, end)` (300-400 days) with `end < e`, among
10-K-family rows (`form` starts with `10-K`) for that exact `(start, end)`:
- `before` = the latest-filed row with `filed < e`;
- `after` = the earliest-filed row with `filed >= e`.
When both exist and `|after.val| >= 0.05` and both values are nonzero and the same sign,
it is an **evaluable pair**. Its expected ratio `R` is the product of the ratios of every
split with ex-date in `(before.filed, after.filed]` (it equals `r` unless the two filings
straddle more than one split; every yfinance split counts here, including ones under the
0.1 cutoff). With `bv = before.val`, `av = after.val`, rounding-aware (EPS is reported to
the cent):
- **restated** if `|bv − R·av| <= 0.005·(1+R) + 0.01·|bv|`;
- **unrestated** if `|bv − av| <= 0.01 + 0.01·|bv|`;
- **other** otherwise (**ambiguous** if both hold).

Only splits with `|r - 1| > 0.1` are evaluated. That excludes small stock dividends that
can't be told apart from rounding.

## Pre-stated reading

Pair-level counts (each `(symbol, period, before accession, after accession)` counted once,
even if it straddles several splits) and split-level counts are reported (a split is classified by the majority of its
pairs; a tie is **mixed**). Every non-restated pair is listed with its `after.filed − e`
gap in days. Fetch failures are reported and not counted. **INCONCLUSIVE** if there are fewer than 20 evaluable pairs or fewer than 10 evaluable
splits. Otherwise **SUPPORTED** if at least 80% of pairs are `restated`, at most 10% are
`unrestated`, and at least 80% of evaluable splits are `restated`; else **NOT_SUPPORTED**. Unless SUPPORTED, ADR-429 is not implemented as written. This is a property
of the filings, not an economic trial: zero returns, trials or gates.

## Review

Pre-run research review: APPROVE WITH CHANGES (multi-split product R and pair dedup,
rounding-aware classification, INCONCLUSIVE floor and split-level criterion, commit before
running). All applied before the freeze commit; `result.json` records the repo HEAD.
