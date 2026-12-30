# FINDING-639: For lenders, my stress cases were about half as bad as 2008

- **Date** 2026-12-30
- **Session** Claude #466
- **Data** Annual reports of Sallie Mae and MGIC for 2007 to 2012, on file with the SEC; no new price
- **Follows** [FINDING-638](FINDING-638-onemain-with-the-losses-of-2009.md) on OneMain and [FINDING-637](FINDING-637-do-bear-cases-cover-a-recession.md) on the other companies

**Answer: bear cases for ordinary companies roughly match 2008, but the stress cases for lenders do not.** With the losses of that time, Sallie Mae's holders would lose about 13 % to 21 % a year instead of 6 % to 13 %. A mortgage insurer with
the losses of MGIC would lose all its capital. No input or view changes.

## Sallie Mae

| Better private student loans | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 |
|---|---|---|---|---|---|---|
| Written off, % of loans in repayment | 1.2 | 1.4 | 3.6 | 3.6 | 2.8 | 2.7 |

- **The rate tripled and did not come back for years.** At OneMain's predecessor it was normal again by 2011.
- I use only the loans that the company called traditional. On its weakest loans it wrote off 21 % in 2009, but it stopped making those.
- **The page assumes $80M a year more in write-offs,** about half a point. The rise of 2009 would be 2.4 points, or about $290M a year after tax. Without gains on loan sales the company earns about $233M a year, so it would make a loss.

| Return a year | Published | With these losses |
|---|---|---|
| Loan sales stay shut, exit multiple 6 | −12.7 % | −20.8 % |
| Loan sales stay shut, exit multiple 8 | −6.4 % | −13.3 % |

## National MI

[Its page](../equity/NMIH-2026-12-24/README.md) tests claims of 3 % and 6 % of the insured risk. From 2007 to 2009 MGIC lost 16 % of the risk it had insured at the end of 2007, and 25 % in six years. National MI's capital is 6.2 % of its insured risk before help from reinsurers.

- **That does not mean the same would happen again.** Many of MGIC's loans then were made without proof of income or to people with very poor credit. Such loans are gone.
- **Good loans suffered too.** The share of MGIC's prime loans in default rose from 3.7 % at the end of 2006 to 13.3 % at the end of 2009. I found no loss figure for prime loans alone.
- So 6 % is a bad outcome, not the worst one. [MGIC's page](../equity/MTG-2026-12-24/README.md) already says that the last crash was far worse than its cases.

## What it means

- **Lenders look safer in the tables than they are.** OneMain (+16.2 %) and Sallie Mae (+19.9 %) have high base returns partly because they could lose this much.
- **For a lender, a stress case should at least double the write-offs.** The README now says so for new pages.
- This ends the comparison with 2008. More pages would show the same thing.

## Limits

- One recession. Student loans and mortgages were at its centre, so another one may hit them less.
- Sallie Mae changed how it counts write-offs in 2009. The figures for 2007 and 2008 are the restated ones from the 2009 report.
- I take 24 % tax off the extra losses, and count the part that the stress case already holds only once. Reserves that must be built early would make a single year worse.

File: [`lenders.py`](../evidence/FINDING-639/lenders.py).

Sources, SEC annual reports: SLM (CIK 1032033) filed 2010-02-26, 2012-02-27 and 2013-02-26; MGIC (CIK 876437) filed 2008-02-29, 2011-03-01 and 2013-03-01.
