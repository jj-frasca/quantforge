# SPS Commerce (SPSC): 2026-12-23

**View: wait for proof that customers are still joining.** At $75.69 (close of 2026-12-21) the base case returns about 14.0 % a year for
three years, against an assumed 8 % for the index. That needs steady growth from a customer count that has stopped rising. If
spending per customer stalls too, the return is about −14 % a year. The shares have lost 18 % in a year.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

SPS Commerce runs a network that passes orders, shipping notices and invoices between retailers and their suppliers. Suppliers pay by
subscription. It has no debt.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 537 | 638 | 752 | 780 |
| Owner earnings, $M (operating cash − after-tax investment income − capital spending − stock pay) | 61 | 75 | 95 | 136 |
| Owner earnings, % of revenue | 11.4 | 11.7 | 12.7 | 17.4 |

- **The core customer count is flat.** It was about 46,900 in December 2025 and about 46,700 in September. The reported 15 % fall is
  mostly the sale of a business that recovered money for online sellers.
- **Reported spending per customer misleads.** It rose 22 % in the third quarter, largely because the sold business had about 8,050
  small customers.
- **Growth has slowed.** Third-quarter revenue grew 4 %. I estimate about 7 % without the sold business.
- **Past growth was partly bought.** The company spent $469M on acquisitions from 2021 to 2025, more than its owner earnings in most
  of those years. It has bought nothing in 2026.
- **One purchase went badly.** It bought Carbon6 in early 2025, sold part of it in June 2026 at a $23.5M loss, and will stop using
  some of its technology in 2027.
- **Costs are falling.** Third-quarter operating costs were flat, and operating profit rose 28 %.
- **Stock pay is rising.** Guidance is $69.5M for 2026, up from $53.7M.
- **Buybacks are large:** $147M in nine months, more than owner earnings.
- **Customers can leave quickly.** Most contracts can be cancelled with 30 to 90 days' notice.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −4 % | +6 % | +10 % |
| Final owner-earnings margin (17 % at the start) | 10 % | 19 % | 22 % |
| Exit multiple of owner earnings | 9 | 19.6 | 19.6 |
| Value per share in 2029 | $28.90 | $112.20 | $142.60 |
| **Return a year from $75.69** | **−27.4 %** | **+14.0 %** | **+23.5 %** |
| Highest price today that earns 10 % a year | $21.70 | $84.30 | $107.10 |

**The trend most likely to break the base case** is that spending per customer stops rising while the count stays flat. Revenue then
grows 1 % a year and the margin drops to 14 %:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Growth stalls, exit multiple 11 | −14.0 % | $36.20 |
| Growth stalls, exit multiple 19.6 | −0.5 % | $56.00 |
| Base business, exit multiple 12 | 0.0 % | $56.80 |
| Base growth, margin stays at 17 % (added after the first run) | +10.2 % | $76.10 |
| Base growth, margin falls to 13 % (added after the first run) | +1.7 % | $59.70 |

The first three are in `inputs-network.json`, written before any file was run. The last two are in `inputs-cash.json`.

- **Starting margin** is the last twelve months' cash, rounded down. It is well above last full year's 12.7 %. Part of the gain is
  lower tax payments under the 2025 US tax law, and part may be timing.
- **Revenue** starts at $785M, near this year's guidance.
- **Acquisitions** are set at zero in every case. If growth needs them, the base case is too high.
- **Cash** is $173M: September's cash and short-term investments less my estimate of October's buybacks.
- **Base multiple** is the company's own today, after cash.
- **Shares** are 36.9M: October's count plus my allowance for unvested stock.
- **Few similar companies did as well as the base case.** It needs yearly owner earnings to reach 1.3 times today's figure in three years. In the past, 29 % of companies with a similar starting margin managed that ([FINDING-414](../../findings/FINDING-414-dossier-case-base-rates.md)).

## What would change the view

**It earns a fresh valuation, and may be attractive, if** the February report shows the core customer count rising, 2027 guidance of at
least 6 % growth without acquisitions, and stock pay no higher than $70M. A price near $57 would also do it, since the base business
then earns 10 % even if the multiple falls to 12.

**The base case is broken if** any of these happens:
- the core customer count falls below 46,000;
- 2027 revenue guidance is below 5 % growth;
- the company makes another large acquisition;
- owner earnings for 2026 come in below 15 % of revenue.

**Next review:** late February 2027, with full-year results.

**Before using the new forecast:** SPS Commerce's adjusted profit a share beat the middle of its first forecast by 7 % or more in every year from 2019 to 2025 ([FINDING-628](../../findings/FINDING-628-how-far-first-forecasts-miss.md)). A result that only matches the forecast would be weak.

## Limits

- My 7 % growth estimate assumes the sold business had about the same revenue a year ago as the $10.5M the company removed from its
  second-half guidance.
- I cannot measure from the filings how much AI tools threaten or help the network.
- Growth, margins and multiples are my judgement. The price is a Yahoo close.

## Sources

SEC EDGAR, CIK 1092699 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001092699-26-000074; 10-Q: 0001092699-26-000075
- 10-K for 2025: 0001092699-26-000012
