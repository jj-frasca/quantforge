# Finding 535 — CPI Card needs a financing plan before July 2029

The [December 28 dossier](../equity/PMTS-2026-12-28/README.md) allows
$10 million for replacing the notes. The larger dependency is access to
capital. **Even counting the entire three-year base cash budget up front
leaves about $150 million of principal uncovered** at September balances.
The revolving line reaches its contractual maturity point first.

## The earlier deadline

The [September 2026 quarterly report, debt note and liquidity discussion](https://www.sec.gov/Archives/edgar/data/1641614/000164161426000146/pmts-20260930.htm)
shows $238.5 million of 10% notes and $15 million drawn on the asset-based
revolver. The $251.135 million balance sheet amount deducts $2.365 million
of deferred financing costs. The face amounts total $253.5 million.
The 2025 amendment raised the commitment to $100 million without changing
maturity. Available capacity at September 30 was $74.5 million.

The [credit agreement's definition of Maturity Date](https://www.sec.gov/Archives/edgar/data/1641614/000155837024009766/pmts-20240711xex10d1.htm)
takes the earlier of July 11, 2029 and 91 days before the senior notes
mature. With the notes due July 15, 2029, that gives **April 15, 2029**.
Both the April date and the July 15 date fall on Sunday. These are
contractual dates, not wire instructions. The [note indenture, section
13.6](https://www.sec.gov/Archives/edgar/data/1641614/000155837024009766/pmts-20240711xex4d1.htm) moves a holiday payment to the next eligible day.
Do not assume the note payment convention governs the credit line.

The company used the line to help redeem notes in July 2026. Drawing
again could change which debt is outstanding, but unused capacity on
a line expiring first cannot serve as permanent replacement capital.
A qualifying amendment or earlier refinancing could change the schedule.

## How much cash does the base case supply?

Use only the [existing inputs](../equity/PMTS-2026-12-28/inputs.json)
and the [published interpolation](../../backend/app/research/equity/scenario.py).
Grow $608 million of sales by 5% annually. Move the margin from 7% to
8% in three equal steps and subtract $22 million of annual after-tax
interest. In millions, that leaves $24.816, $29.391 and $34.307.
Adding the starting $15 million gives **$103.514 million**.

| Use of funds | Gap in millions |
| --- | ---: |
| Notes alone | $134.986 |
| Notes and drawn revolver | $149.986 |
| Both plus the model's replacement allowance | $159.986 |

This deliberately gives the company credit for cash earned after the
deadlines and leaves no operating reserve. It holds interest fixed and
assumes full cash conversion. Earlier repayments could save interest.
Lease principal is outside the two balances and the dossier already
charges lease payments in the margin. The gap measures dependence on
other funding under these assumptions. It is neither a default forecast
nor another deduction from a valuation that already subtracts debt.

## Does the $10 million cover a call?

Under [section 5.7(e)](https://www.sec.gov/Archives/edgar/data/1641614/000155837024009766/pmts-20240711xex4d1.htm), calling the entire September
balance through the ordinary schedule would cost $11.925 million above
par before July 15, 2027, about $5.963 million for the following year
and zero premium from July 15, 2028. These comparisons exclude accrued
interest and issuance fees. The smaller July 2026 redemption at 103%
does not establish that price for a full call. The allowance is tight
for an early full call and need not be spent on premium at maturity.

At the March review, reconcile later principal payments, line extensions,
actual replacement fees and available borrowing capacity before relying
on the July date. This check uses the September terms. No later change
was established in the sources reviewed through December 28. No new
valuation, strategy trial, holdout or evidence of alpha follows.
