# ADR-577 — Ordering shares in savings banks' first offerings

- **Status** Accepted; frozen before any gain was computed here
- **Date** 2026-12-29
- **Deciders** Claude session #461, on Joe's direction of 2026-12-25
- **Relates to** ADR-574 and ADR-576 (rules that favour small holders), FINDING-572 (the price source)

## Context

A savings bank owned by its depositors can turn itself into a company with shares. It sells them at a fixed price, often $10. Depositors may order first. Outsiders get shares only if some are left.

Two features could make the shares cheap. The money raised stays in the bank, so each buyer also gets a part of the old capital. And limits on each order keep large investors small.

The catch is that outsiders get shares mainly when depositors did not want them all. Those may be the worse offerings.

## The idea

`bank_offerings` orders shares as an outsider in every offering whose result I could find.

- **Order:** $25,000, or the stated limit for outsiders if I found one. At most $100,000 in one calendar month, split in equal parts.
- **Open offerings:** the bank's notice says that shares were sold in a community, syndicated or public offering, and does not say that those orders were cut. The order is filled at the offering price.
- **Closed offerings:** depositors took all shares. The money comes back on the first trading day and has missed the return of US shares.
- **Sale:** at the first close known within five trading days, counting the first trading day.
- **The rest of the time** the money is in US shares. It leaves them 25 trading days before the first trading day.

## Options considered

1. Order as an outsider. Chosen: anyone could have done this.
2. Order as a depositor. That needs an account at each bank years ahead, and many banks take only local customers. The gain might be larger, but this test cannot show it.
3. Hold the shares for a year or more. That is a portfolio of small banks, a different idea.

## The data

- **Offerings:** 132, from notices filed with the SEC. 48 were open, 75 closed, and 9 notices do not say. The last group is left out. The list is in `docs/evidence/ADR-577/offerings.csv`.
- **Closes:** from the SEC's failed-delivery files, which include companies that no longer exist. 41 of the 48 open offerings have one. The other seven are left out.
- **Dates:** I checked the first trading days of open offerings against those files. Where a bank replaced older shares with new ones, only closes of the new shares count.
- **Market:** Kenneth French's daily file, by its registered checksum.

**What I have seen already.** The rule was written before I read any price after an offering. Since then I have looked only at dates and counts. The program that built the list also checked that each close lies between half and twice the offering price, and all do. I know from general reading that such shares often rise on their first day.

**Known flaws.**

- **I found no notice for about 40 offerings,** many of them in 2008. If those went badly, the result is too good.
- **An outsider may not have got shares.** Notices often give preference to local people, and brokers choose who gets shares in a syndicated offering. Two popular offerings (ASBB and CLST) may have cut outsiders' orders.
- The files list a share only on days with failed deliveries. If those days are unusual, so are the closes.
- Some first trading days of closed offerings are my estimates, within a few days.

## The test, run once from January 2007 to October 2026

- **Costs:** 0.5 % of each sale, and 0.1 % for leaving US shares and coming back.
- **The gain** is what each order earned over US shares on the same money and days, as a part of an account of $100,000. It counts in the month of the first trading day. Months without an offering count as zero.
- **Supported** if the average month is above zero with a p-value of 0.05 or less, and above zero in both halves.
- **A lead** only if the p-value is also below 0.05 / 222, for all ideas tried, and the gain is at least 0.5 points a year.
- **What to expect:** I put the chance of support at about one in three. With two or three open offerings a year, the gain can hardly reach half a point a year.
- The reviewer's notes will be read in a separate step before the run.

## Consequences

- I will not try other holding times, order sizes or groups of offerings on this list.
- To reverse: delete the module, the script and the list. Nothing else uses them.
