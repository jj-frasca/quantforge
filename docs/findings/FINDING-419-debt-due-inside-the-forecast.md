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

"Could repay" is the cash in the dossier plus three years of its starting owner earnings after interest.

| Company | Falls due | Could repay, $M |
|---|---|---|
| Wix.com | $500M of short-term bank loans, from a facility that ends in March 2027 | 1,436 |
| Helen of Troy | all $677M by February 2029, about $25M a year of it earlier | 267 |
| **Silgan** (shortlist) | $1,168M of notes in February and June 2028, then the credit line in November 2029 | 1,287 |
| Gray Media | $739M in December 2028 and $350M in July 2029 | 872 |
| Scholastic | $300M of bank loans in the year to November 2029 | 207 |
| ANI Pharmaceuticals | all $917M by September 2029 | 606 |
| Polaris | $500M in March 2029 and about $605M in December 2029 | 850 |
| Parsons | $450M in 2028 and $800M in March 2029 | 1,029 |
| Hilton Grand Vacations | $400M in 2028 and $850M in 2029 | 1,232 |

- **Helen of Troy is the most exposed.** The loan ends about ten months before the forecast does, so only about $198M could be ready in time. The remaining $478M is more than half of its
  market value. Its credit line ends on the same day, so it cannot fill the gap. The company met its loan terms in August.
- **Wix could repay its loan.** It is listed because the page called it a bank loan and did not say it was short-term.
- **Twelve other pages have the same gap and already gave the date:** Playtika, Deluxe, Energizer, Embecta, Emergent, RH, TTEC, Wiley, Winnebago, Consensus, ACCO and Angi.

## What changed

- `company_dossier.py check` now prints the debt due in about three years beside what could repay it.
- The guide asks for the date when the debt is the larger number.

## Limits

- The program found a maturity table for 87 of the 143 companies with debt. For the others I looked only at those whose whole debt is more than they could repay,
  and read the filings of the ones whose page gave no date.
- The table can be tagged wrongly. ICF's says 2029, but its loans run to 2031.
- ScanSource and Dropbox are close to the line. I could not find ScanSource's date, and Dropbox's filing does not say how much of its bank debt is due in 2029
  rather than 2030. KBR is replacing its loans in the January split. I left all three alone.
- "Could repay" assumes no dividends, buybacks or purchases, and it counts three full years even when the debt is due sooner. It is generous. The peer agent worked out the shorter
  figure for Helen of Troy.
- Some companies tag only one or two of the three years. The program now says when a year is missing.
- I had already read these pages many times and missed this. There are probably other gaps of the same kind.
