# FINDING-629 — Fund returns reported to two decimals cannot settle this cost comparison

**No demonstrated ETF advantage.** For the five years ending 31 December
2025, Vanguard reported the same 14.38% average annual return before tax
for its direct Admiral shares, its ETF at net asset value and its ETF at
market price. With $100,000 and the assumed trading costs, the ETF ends
$78.29 behind. Rounding alone permits a small lead or a larger shortfall.
The test does not establish a direct-class advantage either.

| One purchase and one liquidation | VFIAX direct | VOO market price |
| --- | ---: | ---: |
| Published annual return after fund charges | 14.38% | 14.38% |
| Assumed cost per trade | 0 bp | 2 bp |
| Modeled ending wealth | $195,771.95 | $195,693.65 |

[ADR-598](../adr/ADR-598-vanguard-share-classes.md) required the ETF's
lowest ending wealth to exceed the direct class's highest. The difference
ranges from **−$163.86 to +$7.27**, allowing each annualized return to
vary by half the last printed digit. This is a rounding range, not a
confidence interval. The current expense ratios in the two prospectuses
differ by one basis point, 0.03% for VOO and 0.04% for VFIAX. Subtracting
those expenses again would charge them twice. They do not establish a
constant fee gap over the five years.

## Reproduction from the published rates

Use annual decimal returns e and a for the ETF at market price and the
direct class. Set E = (1 + e)⁵ and A = (1 + a)⁵. Charge the ETF at entry
and exit. Buying with borrowed money to cover the entry fee is excluded.

- Dollar difference = 100,000 × [E × 0.9998 / 1.0002 − A].
- Break-even one-way cost in basis points = 10,000 × (E − A) / (E + A).
- At e = a = 0.1438, the break-even cost is zero. For the lower bound
  use e = 0.14375 and a = 0.14385. Reverse them for the upper bound.
  The corresponding break-even range is −2.186 to +2.186 bp per side.
  A negative cost would require a subsidy.

The ETF's NAV figure is descriptive only. It does not separate expenses
from differences in tracking or execution. This single historical pair
provides no independent holdout, index return, alpha evidence or reason
to change an account.

## What the investor could actually have earned is unresolved

The [Admiral summary prospectus](https://www.sec.gov/Archives/edgar/data/36405/000003640526000182/f44771d1.htm)
lists a general $3,000 minimum, no purchase or redemption fee, and a $25
annual service charge for certain balances below $5m. The calculation
assumes an eligible direct account without that charge. The balance alone
does not establish a waiver. The [ETF summary prospectus](https://www.sec.gov/Archives/edgar/data/36405/000003640526000183/f44783d1.htm)
describes secondary-market trading and possible broker charges. It labels
the market-price series but does not establish the close versus midpoint
convention throughout the period. Neither filing verifies the investor's
historical eligibility, spreads, commissions or reinvestment fills.

Use the reported returns with distributions reinvested under the
[Form N-1A total-return convention](https://www.sec.gov/files/form-n-1a.pdf#page=63).
Assume fractional investment, no additional reinvestment charges, no
interim trades and no taxes. These are conditional calculations on
printed returns. Independent arithmetic confirmed both wealth figures,
the rounding range and the decision. Retire the
comparison without another interval or share class.

## Source record

Both SEC filings dated 28 April 2026 identify series S000002839. Read
the five-year column of the before-tax tables through December 2025 on
30 December 2026. Only fund-specific figures enter the comparison.
SHA-256 of the original HTML and the protocol before retrieval follows.

- VFIAX C000007774, 0000036405-26-000182
  `a499c30ce1fe5804a2a4f8c3e843a8b5ad68e48c781c7caacdc65cc11d18de4a`
- VOO C000092055, 0000036405-26-000183
  `8a86bacab46101b90b8374c5c000ea0eb9d9f4642077da7b3a565e5d7bb53da7`
- ADR-598
  `41787eb4e12f0043a7ae5343e954be56a89c85a884c237bc3e75e78c267d4e84`
