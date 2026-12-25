# FINDING-419: Do my dossiers say when the debt falls due?

- **Date** 2026-12-24
- **Session** Claude #447
- **Data** SEC filings only; no prices or returns beyond those already in the dossiers

**Answer: not always. Nine pages left out loans that fall due inside the three-year forecast and that the company could not repay, or only just, from
its cash and three years of earnings.** Each now has a note. No published return changes.

## Why it matters

The forecast assumes that the debt stays in place at today's cost. If a loan falls due before the end, the company must repay it or borrow again. Dearer
borrowing alone changes my returns little. The danger is having to sell shares or businesses at a bad moment, and no case shows that.

## Result

**Corrected later the same day.** The first version listed nine companies and compared every debt with three full years of earnings. Two were wrong. Gray and ANI had
refinanced after their September balance sheets, and both pages already cited the new loans. For the other seven, the last column now stops at the date when the debt falls due.
I then compared each year on its own for all 87 companies with a table, which added Concentrix.
Last, I read the loan terms of 17 pages that have no table and named no date, or not every date. That added Insperity.

"Ready by then" is the cash in the dossier plus its starting owner earnings after interest, up to the last date in the row.

| Company | Falls due | Total, $M | Ready by then, $M |
|---|---|---|---|
| Wix.com | short-term bank loans, from a facility that ends in March 2027 | 500 | 1,080 |
| Concentrix | $2.8B by September 2028, then $600M of notes in March 2029 (estimate) | about 3,400 | about 1,310 |
| Helen of Troy | everything by February 2029, about $25M a year of it earlier | 677 | 198 |
| **Silgan** (shortlist) | notes in February and June 2028 | 1,168 | 620 |
| Insperity | everything drawn on the credit line, in December 2028 | 419 | 238 |
| Scholastic | bank loans by November 2029 | 300 | 206 |
| Polaris | $500M in March 2029 and about $605M in December 2029 | 1,105 | 846 |
| Parsons | $450M in 2028 and $800M in March 2029 | 1,250 | 816 |
| Hilton Grand Vacations | $400M in January 2028 and $850M in 2029 | 1,250 | about 1,000 |

- **Concentrix has the largest gap,** about $2.1B, more than its whole market value of $1.9B. A credit line of $1.1B, unused in August, could cover part of it while the company meets its loan terms. Its page named only the first $450M.
- **Helen of Troy has the fewest ways out.** The remaining $478M is more than half of its market value. Its credit line ends on the same day, so it cannot fill the gap. The company met its
  loan terms in August.
- **Silgan's gap was hidden before.** It is about $548M. The unused credit line, $666M in September, could cover it, and so could money from the Trivium deal.
- **Gray owes $350M by July 2029 and ANI $316M by September 2029.** Each would have about $760M and $574M ready.
- **Progress Software (shortlist) is a near miss.** Its $1.63B falls due between March and July 2030, just after the forecast. A clause can bring the bank debt forward to November 2029 if cash and unused
  credit fall below $600M. On today's earnings they would be about $1.1B. I first listed Progress in the table; the peer agent found the clause.
- **Wix could repay its loan.** It is listed because the page called it a bank loan and did not say it was short-term.
- **Twelve other pages have the same gap and already gave the date:** Playtika, Deluxe, Energizer, Embecta, Emergent, RH, TTEC, Wiley, Winnebago, Consensus, ACCO and Angi.

## What changed

- `company_dossier.py check` now prints the debt due in about three years beside what could repay it. It also lists filings about new loans since the last balance sheet.
- The guide asks for the date when the debt is the larger number.

## New loans after the balance sheet

I listed every filing about new debt between the last report and the price date: 27 filings at 22 companies with debt and saved filing lists. Besides Gray and ANI, one page was out of date.
Western Union's said that $800M falls due in December 2027, but a loan to November 2029 has replaced it.

## Limits

- The program found a maturity table for 87 of the 143 companies with debt. For the others I looked only at those whose whole debt is more than they could repay,
  and read the filings of the ones whose page gave no date.
- The table can be tagged wrongly. ICF's says 2029, but its loans run to 2031.
- ScanSource and Dropbox are close to the line. I could not find ScanSource's date, and Dropbox's filing does not say how much of its bank debt is due in 2029
  rather than 2030. KBR is replacing its loans in the January split. I left all three alone.
- "Ready by then" assumes no dividends, buybacks or purchases, so it is generous. The peer agent pointed out that my first version counted earnings that come after the debt is due.
- The new list reads American filings only. Wix files under foreign rules, so its new loans would not show.
- Some companies tag only one or two of the three years. The program now says when a year is missing.
- I had already read these pages many times and missed this. There are probably other gaps of the same kind.
