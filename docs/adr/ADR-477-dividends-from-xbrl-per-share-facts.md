# ADR-477: Dividends from the per-share figures companies report in XBRL

- **Status:** Accepted (data derivation only; no run)
- **Date:** 2026-12-17
- **Deciders:** Autonomous Claude session 415 under standing autonomy
- **Revised:** 2026-12-29 (session #462), rules 10 and 11, after [FINDING-578](../findings/FINDING-578-dividend-repair.md)
- **Related:** ADR-474 (marks), ADR-475 (splits), ADR-476 (separations), ADR-454 (frozen, unrun)

## Context

A monthly total return needs the dividends paid between two marks. Vendor dividend histories do not
cover members that left the market. Companies report dividends per share in their 10-Q and 10-K filings,
and EDGAR publishes the tagged figures for every filer, departed or not.

The raw figures have defects. Measured on surviving members against yfinance before this decision:

- some filers tag a per-share amount in millions, so Rockwell's 0.97 appears as 970000;
- some tag a year-to-date amount as a quarter, so JPMorgan's two quarters of 0.56 appear as one of 1.12;
- the fourth quarter is never reported by itself;
- filers with several share classes often have no plain per-share tag at all;
- a figure filed after a split is on the new share basis, and one filed before it is on the old one.

Filings do not give the ex-dividend date in tagged form.

## Decision

1. **Sources, in order:** dividends declared per share, dividends paid per share, and last, cash dividends
   paid to common holders divided by average basic shares. For each period the first-filed figure is used.
   Facts filed more than six months after a class's last mark are ignored, because a later split would
   put them on an unknown basis. Quarters outside the class's marks are not reported, because a CIK can
   pass to another company.
2. **Units.** A per-share figure of 1,000 or more was filed in millions and is divided by 1,000,000. A
   quarterly dividend above the share price itself was filed in thousandths and is divided by 1,000.
3. **One basis.** Every figure is restated to the share basis after the last known split (ADR-475),
   using the date it was filed.
4. **The annual figure decides.** Each source's quarters, reported or derived from year-to-date figures,
   add up to a total for the year. The annual figure used is the one most of those totals and the tagged
   annual amounts support. An annual amount equal to one quarter's rate is ignored when quarters are
   known. The quarters used are the first set that adds up to it within 2 %. If three are known, the
   fourth is the remainder. If the known quarters already add up to it, the others are zero. Otherwise
   the annual figure is split evenly.
5. **One fiscal year.** An annual figure for a year that overlaps one ending in the filer's usual month is
   another company's (Amcor filed Berry Global's after their merger) and is ignored.
6. **Timing.** A quarter's dividend is spread evenly over its three months. The month is unknown, and a
   guess would put a false pattern into monthly returns.
7. **Bound.** The price is the highest mark of the quarter's last three months and the month before them,
   because a special dividend or a crash can halve it. A quarterly dividend above 5 % of that price is
   `review` unless the per-share tag and the cash figure both support it. A remainder supported by
   nothing but a year total is `review` above 2 %. A `review` quarter is not used.
8. **Filings.** `docs/evidence/ADR-477/reviewed.json` sets a quarter from a company filing on sec.gov.
   Without a `regular` amount the tagged figure is kept and must contain the filed special amount; with
   it, the quarter is the special plus the regular dividend. Specials paid partly in shares (Iron
   Mountain 2012 and 2014, Aimco 2020) are counted at their declared value.
9. **yfinance is a check, not an input.** It may show where to look. The amount comes from a filing.
10. **Rates tagged as totals (revision).** Some filers tag the quarter's rate for six, nine and twelve
    months too (Visa). A run of year-to-date figures is read as rates when its first quarter paid and a
    later figure equals both the quarter reported with it and the figure before it. The annual figure is
    then the last quarter's dividend. A quarter filed after the year-to-date figure does not count,
    because later reports repeat amounts under wrong dates (TechnipFMC).
11. **Whole periods from filings (revision).** The `periods` list in `reviewed.json` replaces every quarter
    from the first to the last it names. It is for companies whose tags are missing, are per share class,
    or whose cash total includes preferred dividends or minority holders. Each entry cites one filing.
    Where a report gives only the year, the year is divided by four, or by the rates that add up to it.

## What this ADR does NOT do

- It does not give ex-dividend dates, so it cannot support a daily return.
- It does not cover the value received when a class ended.
- It does not cover cash a separated company paid (CSRA's $8.25 in 2015).
- It does not compute a portfolio, unblock ADR-454, or change it.

## Alternatives considered

- **Read dividend announcements in 8-K filings.** They give dates, but there are about 40,000 of them in
  free text. The gain is the month within the quarter, which hardly matters for a holding period of a year.
- **Ignore dividends.** High-yield and low-yield stocks would then be compared wrongly, and profitability
  is related to payout.
- **yfinance for survivors.** It would measure survivors and departed members differently.

## Consequences

- Monthly returns carry small timing errors that cancel within a quarter.
- A company that paid a dividend and tagged nothing looks like one that paid none. The revision removed
  every such class-year found among surviving members. First Republic and Signature Bank remain: they
  filed with the FDIC, not the SEC.
- Dividend equivalents paid to option holders inflate the cash source slightly (TransDigm).

## How to reverse

Delete `backend/app/data/dividends.py`, its tests (`test_dividends.py`, `test_adr477_dividends.py`) and
`docs/evidence/ADR-477/`. Nothing else depends on them yet.
