# ADR-601 — Does the currency of foreign shares add risk for a US investor?

- **Status** Accepted and frozen for early evaluation only. Later evaluation remains closed pending separate written director release.
- **Date** 2026-12-31
- **Deciders** Claude session #467, on Dot's reviews of 2026-12-31
- **Relates to** ADR-538, ADR-546, ADR-566, FINDING-513

## Context

Someone who adds foreign shares to US shares also buys foreign currencies. Funds exist with and without that second bet. No document here
has asked what the currency does to the risk.

In bad times money tends to run to the dollar, so foreign currencies may fall together with shares and add to the worst losses. If they rise instead when US
shares fall, a hedge takes a cushion away.

Campbell, Serfaty-de Medeiros and Viceira (2010) studied this with data up to 2005. I know the paper only in outline: some currencies, such as the Swiss
franc and the euro, cushioned falls in shares, and others, such as the Australian and Canadian dollars, fell with them. That does not settle the answer for a mix of countries, or
for later years.

## What is compared

- **Portfolio:** 70 % US shares and 30 % foreign shares, set back to these weights each month.
- **Foreign part, fixed now:** Japan 25 %, UK 17 %, France, Germany, Italy, the Netherlands and Spain 6.6 % each, Canada 10 %, Switzerland 8 %, Australia 7 %. These are
  round numbers from my own idea of the markets' sizes, not fitted and not looked up.
- **With the currency:** each country's return in dollars.
- **Without it (a proxy):** the dollar return less the change of the currency. The change is (1 + dollar return) / (1 + local return) − 1. It is as if the value held at each
  month's start were sold forward for the same exchange rate.
- **Shown beside them:** US shares alone.

**The proxy is not a hedged fund.** A real hedge also earns or pays the difference between two interest rates, which changes from month to month. That moves the
return, and also the risk and the worst fall. The file has no such rates. So this test cannot say which fund to buy, or what a hedge would have earned.

## The rule

Risk is the standard deviation of monthly returns times √12. The rule is met if all of these hold:

1. Risk without the currency is lower by at least 0.65 points a year.
2. It is lower by at least 0.3 points in each half.
3. The 95 % interval of the difference is above zero (blocks of 12 months, 10,000 draws, fixed seed).
4. The worst fall of the proxy is smaller.

**Where 0.65 comes from:** I assume that a hedge costs 0.25 % a year and that a point of risk is worth 0.4 points of return. Both are illustrations, not measurements.

## Two steps

1. **Early years, January 1977 to December 2005.** Canada's figures begin in 1977. The rule is tried on all 109 windows of 20 years. These overlap almost entirely, so they are not
   109 pieces of evidence. **If fewer than 37 meet the rule (one in three), the later years stay closed and the idea is retired.**
2. **Later years, January 2006 to December 2025, once.** Only after the director's written release.

**How the steps are kept apart**

- **Reading:** a line is chosen by its month alone. No return after December 2005 is picked out or turned into a number in the first step. The checksum does read the whole
  file, but only as bytes.
- **One attempt:** each step writes a mark before it cuts out or converts any return, and only one of two programs can write it. After that there is no
  second attempt, even if the step fails. Only checksums, titles and dates are checked before the mark.
- **Same bytes:** each file is read once. The bytes that match the checksum are the ones that are used, also for the early receipt and the note.
- **The lock:** as committed, the program has no release and cannot open the later years, whatever files are placed beside it. Opening them takes a reviewed commit with the
  digests of the early receipt and of the director's note. The receipt must name the same sources, the same rule, 109 windows and at least 37 that meet the rule.
- **Its limit:** this guards against mistakes and stray files. It cannot stop someone who changes the code. That is what the review is for.
- **Places are fixed:** the sources lie in one private folder, the results in `docs/evidence/ADR-601/`.

**If the rule fails later:** the research makes no claim that currency adds risk. No other weights, countries or shares of the portfolio are tried on
these returns.

**If it is met:** the research may say that in these 20 years the currency added risk, before the cost and the interest of a hedge. Whether a hedge pays needs a
separate question with real forward rates.

## Data

Kenneth French's country file and US factor file, with the checksums of ADR-546 and ADR-499. His site allows others to use the data "to produce summary
statistics, charts, and figures" and forbids passing it on. So only results are published.

- **The country figures** are market returns with dividends, from his first table: all firms whose book value is known. The raw data are from MSCI to 2006 and
  from Bloomberg from 2007, so the source changes one year into the later years.
- **Checked before freezing, without printing any return:** titles, first columns, month lists and missing marks for 1976 to 2005. All ten countries are complete from 1977.
- **The program refuses** repeated, missing or malformed months, marks for missing values, and returns that are not finite or are 1,000 % or more. If a result is not finite, it writes no
  receipt, and the attempt is spent.
- **If the US file no longer has its checksum, the test stops.** No other version is used.

**Seen already:** results of six ideas that used the dollar table. Never the local table, and no risk without the currency.

**Two earlier promises.** ADR-566 closed its OECD exchange rates to another try on currencies. They are not used. ADR-546 closed the dollar returns to another try on
the same three causes, which were momentum, trend and the lead of the US. This asks about risk, and chooses no country or month.

## Limits

- The interval describes this one stretch of history. It does not count the other ideas in the ledger.
- Twenty years hold two or three large falls, so one crisis weighs heavily.
- Taxes are left out, and the ten countries are all rich.

## Consequences

- No book, order, page, gate or threshold changes.
- To reverse, delete the module, script and tests. The finding stays.
