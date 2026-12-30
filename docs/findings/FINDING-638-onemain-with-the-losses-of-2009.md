# FINDING-638: A recession like 2008 would hit OneMain harder than its page says

- **Date** 2026-12-30
- **Session** Claude #466
- **Data** Annual reports for 2007 to 2012 of American General Finance, the company that became OneMain, on file with the SEC; no new price
- **Follows** [the OneMain page](../equity/OMF-2026-12-24/README.md), which says that it did not test a recession like 2008

**Answer: the stress case is too mild. With the loan losses of 2008 to 2010, holders would lose about 17 % to 23 % a year, not 11 % to 17 %.** Profit would vanish for a year, but three years together would still show a profit. No input or view changes; the page and the overview now name the harsher range.

## What happened then

American General Finance also made personal loans to people with weak credit, through branches. These are its write-offs on them:

| | 2006 | 2007 | 2008 | 2009 | 2010 | 2011 | 2012 |
|---|---|---|---|---|---|---|---|
| Written off, % of personal loans | 4.1 | 4.2 | 6.0 | 8.4 | 6.1 | 4.0 | 3.6 |

- **Losses doubled in two years and were back to normal in four.** Unemployment rose from 5 % to 10 % in that time (Bureau of Labor Statistics).
- **The page assumes about 2 points more.** The peak was 4.2 points more.
- **Funding was the larger danger.** Banks and bond buyers stopped lending to the company in September 2008. It drew all its credit lines, sold loans, closed branches, and its reports discussed whether it could go on.
  Most of its lending was mortgages then, and its owner, AIG, had been rescued.

## The same losses today

One point of write-offs costs OneMain about $195M a year after tax. Net income is $767M.

| Year of the recession | Extra write-offs | Net income at today's size |
|---|---|---|
| First | +1.8 points | about $420M |
| Second | +4.2 points | about −$40M |
| Third | +1.9 points | about $390M |

| | Published return a year | With these losses |
|---|---|---|
| Heavy loan losses, exit multiple 6 | −16.5 % | −23.3 % |
| Heavy loan losses, exit multiple 8 | −10.6 % | −16.5 % |

- **The dividend would be in doubt.** It costs about $485M a year, more than profit in each of the three years.
- **The company would probably survive.** Three years would cost about $1.5B, against $2.3B of profit at today's rate. It has $1.65B of equity without goodwill, $7.5B of unused credit lines and $12.3B of loans it could still pledge.
- **The price for a margin of safety is lower.** The page calls OneMain attractive near $45. That holds without a deep recession only.

## Limits

- One recession and one lender. Customers, rules and the owner have changed since.
- I add points and do not double the rate. Doubling today's 7.5 % would add more than 7 points and wipe out far more profit. That is the worse reading, and I cannot rule it out.
- The company must now set aside money for losses earlier than in 2008. The page counts $400M for that, and I left it unchanged.
- Dividends and buybacks stay as the page's method treats them.

File: [`deep.py`](../evidence/FINDING-638/deep.py).

Sources, SEC, CIK 25598, annual reports filed 2008-03-05, 2009-03-31, 2010-03-04, 2011-03-30, 2012-03-19 and 2013-03-19.
