# FINDING-425: 26 calendar rules, and three go on to later data

- **Date** 2026-12-25
- **Session** Claude #452
- **Protocol** [ADR-502](../adr/ADR-502-calendar-batch.md), frozen in `6f2a43c54` before any rule's return was computed
- **Results** [screen.json](../evidence/FINDING-425/screen.json), stage 1, run once

**Stage 1 answer: three rules may be tested on data from 2000.** Nine ideas met the first limit on 1931 to 1999. Five places existed, and two of those five failed the allowance for the number of rules tried.

This is not yet a lead. ADR-502 expected month-end and holiday patterns to pass here, because they were published on much of this data.

## The five survivors, July 1931 to December 1999

The market returned 11.6 % a year. Gaps are average monthly differences times 12, after costs of 0.02 % per trade.

| Rule | Return | More than the market | More than the market at the same average share | Ratio | After the allowance |
|---|---|---|---|---|---|
| Hold half on a Monday after a falling Friday | 15.6 % | +3.5 points | +3.8 points | 1.20 | **+0.33** |
| Hold 150 % around month ends, holidays and New Year | 15.9 % | +4.4 points | +3.3 points | 1.06 | **+0.18** |
| Hold 150 % on the month's last session and first three | 15.1 % | +3.6 points | +2.7 points | 0.97 | **+0.10** |
| Hold 150 % on the session before a holiday | 12.6 % | +1.1 points | +0.9 points | 0.86 | −0.02 |
| Add or remove a quarter for each of seven patterns | 17.9 % | +5.6 points | +5.9 points | 0.85 | −0.03 |

Every p-value here is below 0.0001. The three in bold go on.

- **The Monday rule has a flaw I missed when I fixed the batch.** It uses Friday's return. ADR-502 left out rules based on yesterday's move, because old index returns continue partly through stale prices. This rule has the same problem, so its stage 1 result is probably too good. It stays in, because the list was fixed.
- **The month-end rule and the wider month-end rule are close relatives.** Two passes would not be two separate discoveries.

## What failed

- **Buying after a weak week lost 11 points a year.** Old index returns continued from week to week, and the rule trades often.
- **Betting on month-end rebalancing lost 1.5 points a year.** The market tended to continue its direction instead.
- **Options expiry, mid-month pay days, tax dates and elections showed nothing useful.** Neither did repeating the best calendar months of the past 20 years.

## Stage 2

It runs once, after this page is published. The benchmark is the S&P 500 with dividends, from January 2000 to October 2026.
