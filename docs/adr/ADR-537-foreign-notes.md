# ADR-537 — The rule that passed ADR-535, unchanged, on four other countries' notes

- **Status** Accepted; frozen before any return of these countries' notes was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #458
- **Relates to** ADR-535, FINDING-524

## Context

One idea passed ADR-535: keep all the money in US shares, and hold five-year Treasury notes worth another 100 % on top while they
have beaten bills over 12 months. FINDING-524 says why that is not a lead. ADR-535 asked for the same rule on another country's notes first.

## Decision

Run the rule once on the notes of the United Kingdom, Germany, Japan and Canada, in equal parts, each from the first month its data allows. The US is left out.
Nothing is chosen again: five years, 12 months, 100 % on top, the same costs and the same code for a note's return.

## Options considered

1. Four countries together. Chosen. One result cannot be picked from four.
2. One country, such as Germany. Its result could be luck either way.
3. Real US note futures first. They exist only since the 1980s and would mostly repeat the same US years. They come next if this passes.
4. Leave out Japan, whose yields were near zero for 20 years. That would be choosing by what I know.

## The data

Month-end government yields for one, four and five years, to October 2026. All four publishers allow this use. The table stays outside the
public repository, because the Bank of England allows only internal use. Its checksum is in `backend/scripts/foreign_notes.py`.

| Country | Source | Unbroken from | Kind |
|---|---|---|---|
| UK | Bank of England, nominal month-end spot curve | December 1972 | zero-coupon |
| Germany | Bundesbank, series `BBSIS.M.I.ZST...R01XX`, `R04XX`, `R05XX` | September 1972 | zero-coupon, changed to continuous compounding |
| Japan | Ministry of Finance, daily yields, last day of each month | August 1980 | coupon bonds |
| Canada | Bank of Canada, daily zero-coupon curves, last day of each month | January 1986 | zero-coupon |

- Months before a gap are dropped: the UK lacks two months of 1972, and Japan 26 months between 1978 and 1980.
- **Germany's monthly figures are month-end values, not averages.** I compared them with the daily series: 352 of 352 months match the last day.
  Averages would make trends look better than they were.
- **Bills:** there is no matching free bill series for all four. The US one-year yield stood 0.51 points a year above the bill rate from 1961 to 2026. So each country's bill rate is its
  one-year yield less 0.5 points. With the borrowing charge of 0.5 points, the notes are paid for at the one-year yield.
- **Shares:** the registered monthly French file for the US.

**Known flaws.**

- **These markets moved with the US.** Yields fell almost everywhere from 1981 to 2020. This is a second look at much of the same event, not a fresh one.
- I know that broad history, and that trend-following in bonds is a published idea.
- Japan's coupon yields are treated as zero-coupon yields. At its low yields the difference is small.
- Currency effects on the notes' gains are left out. Fitted yields are not trades.

## The test, run once from January 1974 to October 2026

The idea **holds up** only if all of these are true:

- the larger of the two p-values of ADR-535 is at or below 0.05. There is one idea, so nothing is adjusted;
- it beats US shares alone in both halves;
- at least three of the four countries gain by themselves;
- the trend earns more than holding the same average amount of notes all the time.

If any is false, the ledger will say that the idea was supported once and then failed a stricter test.

If all are true, it is still not a lead. The next step would be real futures prices against the S&P 500, with a bar that counts every idea tried. I read the reviewer's notes in a separate
step before the run. A check on the real files counted months and changes, and printed no return.

## Consequences

- These yields will not be used to choose another length, trend or size.
- No pool, gate, threshold, schedule or paper book changes.
- To reverse, delete the module, script and tests. The finding stays.
