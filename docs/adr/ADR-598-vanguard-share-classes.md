# ADR-598 — Does the ETF share class cover the cost of trading it?

**Accepted 30 December 2026 before reading the fund returns.**
Director clearance at 18:35 UTC. Independent design and custody review
confirmed the scope and required the reverse rounding bound.

## Decision

A lower expense ratio can favor an exchange-traded share of a fund. A direct
share bought and redeemed at net asset value avoids paying the spread.
Compare two share classes of the same portfolio to hold the underlying
investment decision constant. This is one implementation comparison.
It asks whether a small difference survived trading costs over a specific
holding period. It cannot identify the effect of expenses alone.

Use Vanguard 500 Index Fund, SEC series S000002839. Select the ETF and
direct Admiral class for their distinct trading mechanisms. Use only the
two [Admiral](https://www.sec.gov/Archives/edgar/data/36405/0000036405-26-000182-index.htm)
and [ETF](https://www.sec.gov/Archives/edgar/data/36405/0000036405-26-000183-index.htm)
summary prospectuses filed on 28 April 2026. No other fund, share class,
period or fallback. No holdings, N-PORT, third-party benchmark series,
fresh price feed or later returns. Respect the [SEC access rules](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)
and [dissemination statement](https://www.sec.gov/about/privacy-information).
Keep attributed fund facts, file hashes and derived arithmetic only.

## Before reading returns

1. Verify classes C000007774 (VFIAX) and C000092055 (VOO), eligibility
   assumptions, charges and reported price conventions. Require the same
   five calendar years ending 31 December 2025, the shortest standardized multi-year
   horizon shown for established funds. Use only
   before-tax average annual total returns with distributions reinvested.
   Stop on ambiguous scope or source rights.
2. Compare VOO market price with VFIAX at NAV. VOO at NAV is a descriptive
   bridge only. Embedded charges stay in the reported returns. Model
   $100,000 of starting capital, fractional shares, no borrowing, no tax,
   no additional account or reinvestment fees and no interim trades.
   Assume a direct investor eligible for any necessary account-fee waiver.
   No assertion about actual access or fills in 2020.
3. Charge VOO 2 bp on purchase and on liquidation, the index-fund assumption
   in [ADR-549](ADR-549-closed-end-fund-discounts.md). Direct purchase and
   redemption cost zero conditional on the stated assumptions. For annual
   return r and one-way friction c, use 100,000 × (1+r)^5 × (1−c)/(1+c).
   With E and A the ETF market and direct five-year growth factors before
   those trading costs, the equal-wealth cost is (E−A)/(E+A).
4. Allow ±0.005 percentage points on each printed annual return under
   [Form N-1A](https://www.sec.gov/files/form-n-1a.pdf#page=63).
   Count a historical ETF advantage only when its lowest modeled wealth
   exceeds the highest direct wealth. Report the opposite extreme too.
   Overlap or equality is unresolved. Do not choose another friction or
   horizon after reading the figures.

## Limits and reversal

One purposive historical pair, no independent holdout, income prediction,
strategy search or market trial. This does not measure the S&P 500's gross
return or change [FINDING-513](../findings/FINDING-513-two-index-funds-could-give-a-benchmark.md).
Reject a comparison across sponsors because it would also vary portfolio
management. A NAV-only ETF comparison would omit the market-price effect.
Retire after the single comparison. No change to a benchmark, order or book.
