# Innoviva (INVA): 2026-12-23

**View: wait; its largest investment is failing.** At $18.12 (close of 2026-12-21) the base case returns about 9.6 % a year for three
years, against an assumed 8 % for the index. If its royalties fall faster, the return is about −7 % a year. On paper the company
looks very cheap, but September's figure for its investments is out of date.

This is research, not an order or a signal (ADR-489). The cases are assumptions with no probabilities.

## What the filings say

Innoviva receives royalties from GSK on two inhalers, Breo and Anoro. It also sells hospital drugs, mostly for severe infections and
shock, and owns stakes in small drug companies.

| | 2023 | 2024 | 2025 | Year to September 2026 |
|---|---|---|---|---|
| Revenue, $M | 311 | 359 | 411 | 438 |
| Owner earnings before interest, $M (operating cash + after-tax interest paid − interest income − capital spending − stock pay) | 131 | 175 | 178 | 150 |
| Owner earnings, % of revenue | 42 | 49 | 43 | 34 |

- **Armata is the largest investment, and it is short of money.** In September Innoviva valued its shares, warrants and loans to
  Armata at $324M. Armata's own report says its $18M of cash will not last a year and raises doubt that it can continue. Its share price
  has since fallen by about half, to $1.68.
- **Innoviva keeps lending to it.** It lent $25M more in May. Loans and notes to Armata now total $140M.
- **Royalties are falling.** They dropped 8 % in the third quarter, to $58.1M. The results release calls them stable.
- **Medicare will pay less.** A government-negotiated price for Breo starts on 1 January 2027, and one for Anoro is expected in 2028.
- **Royalties end in the early 2030s.** They last until the final patent ends or 15 years after launch, whichever is later, country by
  country. The company's July presentation shows a key US patent protected into 2031.
- **Hospital drugs are growing.** US sales rose 45 % in the third quarter, to $43M.
- **Cash is large.** It holds $581M, against $261M of notes due in March 2028.
- **It is buying back shares:** $77M in nine months.

## Three cases to late 2029

| | Bear | Base | Bull |
|---|---|---|---|
| Revenue growth a year | −9 % | +2.5 % | +7 % |
| Final owner-earnings margin (35 % at the start) | 22 % | 36 % | 40 % |
| Exit multiple of owner earnings | 2.5 | 4.5 | 6.5 |
| Value of investments, $M (September: $536M) | 75 | 283 | 540 |
| Value per share in 2029 | $10.30 | $23.90 | $37.20 |
| **Return a year from $18.12** | **−17.3 %** | **+9.6 %** | **+27.1 %** |
| Highest price today that earns 10 % a year | $7.70 | $17.90 | $28.00 |

**The trend most likely to break the base case** is that royalties fall faster after the Medicare cuts. Revenue then falls 5 % a year, the
margin drops to 28 %, and Armata is worth nothing:

| | Return a year | Price that earns 10 % |
|---|---|---|
| Royalties fall faster, exit multiple 3.5 | −6.6 % | $11.10 |
| Royalties fall faster, today's own multiple of 5.3 | −1.4 % | $13.10 |
| Base business, but Armata worth nothing | +6.7 % | $16.50 |

They are in `inputs-royalty.json`, written before either file was run.

- **Exit multiple** follows the index's rule for patents that end near the end of the forecast. It is two to three years of royalties,
  plus ten times what the hospital drugs earn.
- **Armata at $135M** in the base case: shares at today's price, warrants at $8M, the convertible note at face value, and half the
  value of the loans. I value the other investments at 70 % of September's figure.
- **How investments enter the files:** `cash` includes them at $540M, and `claims` takes off the shortfall in each case.
- **Debt** of $341M is the notes, $61M owed in royalties on a hospital drug, and $19M of long-term tax.
- **Shares** are 72.5M: October's count plus my allowance for stock awards. The notes convert at $26.22, which would lower the bull
  case.

## What would change the view

**It earns a fresh valuation, and may be attractive, if** Armata finds outside money, and royalties fall less than 10 % in the first half
of 2027. A price near $13 would also do it, since the weaker business then earns 10 % at today's multiple.

**The base case is broken if** any of these happens:
- Innoviva lends Armata much more, or buys it;
- royalties fall more than 12 % in a quarter;
- US hospital-drug sales grow less than 15 % in 2027;
- a generic Breo is approved in the US.

**Next review:** late February 2027, with full-year results and the value of Armata.

## Limits

- The last twelve months' cash was cut by higher tax payments, so the 35 % start may be low.
- I could not value the private investments. The 30 % cut is a judgement.
- The royalty end date rests on the company's description, not on the GSK contract.
- Growth, margins and multiples are my judgement. Prices are Yahoo closes.

## Sources

SEC EDGAR, CIK 1080014 (`facts.json` holds annual figures with accession numbers):
- Results for the quarter to 2026-09-30: 0001193125-26-447366; 10-Q: 0001193125-26-447384
- 10-K for 2025: 0001193125-26-071776

Armata Pharmaceuticals 10-Q for the same quarter (CIK 921114): 0001104659-26-126277.
Patent date: Innoviva corporate presentation, July 2026, read through a search summary.
