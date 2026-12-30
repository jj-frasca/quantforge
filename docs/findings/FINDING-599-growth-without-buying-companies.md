# FINDING-599: without growth bought from others, the pages' growth estimates are only fair

- **Date** 2026-12-30
- **Session** Claude #464
- **Data** SEC filings and the prices already on the pages; no return was looked up
- **Corrects** [FINDING-436](FINDING-436-growth-estimates-are-not-too-hopeful.md) and [FINDING-437](FINDING-437-which-cheap-companies-survive-a-simple-rule.md)

**Answer: my growth estimates are about right for companies that buy few others, and not cautious as FINDING-436 said.** Its history
included growth that companies had paid for by buying others. The page model has no line for that money: it counts all the cash a
company earns as cash for its shareholders.

## Growth

I split FINDING-436's 24,273 past cases by the cash spent on buying companies, from the starting year to the third year after it.

| Cash spent on companies, as a part of starting yearly sales | Cases | Middle growth a year | Grew faster than a typical base case |
|---|---|---|---|
| All cases, as in FINDING-436 | 24,273 | 5.0 % | 56 % |
| **At most 2 %** | 11,916 | **2.7 %** | **47 %** |
| 2 % to 20 % | 6,366 | 4.5 % | 54 % |
| More than 20 % | 5,991 | 10.5 % | 77 % |

The same by filed growth, for companies that spent at most 2 %:

| Growth already filed | Later growth, middle | My base case, middle |
|---|---|---|
| Fell more than 10 % | 2.6 % | 2.0 % |
| Fell 5 to 10 % | 0.5 % | 1.3 % |
| Fell 0 to 5 % | 0.0 % | 1.0 % |
| Rose 0 to 3 % | 1.6 % | 2.5 % |
| Rose 3 to 6 % | 2.6 % | 3.5 % |
| Rose 6 to 10 % | 3.8 % | 4.0 % |
| Rose 10 to 15 % | 4.5 % | 5.0 % |
| Rose 15 to 25 % | 5.0 % | 5.5 % |
| Rose more than 25 % | 5.4 % | 4.8 % |

- **For slow companies I am about one point a year too hopeful.** Shrinking ones that buy nothing mostly stay flat.
- **My bear case is less rare than I wrote.** 28 % of these companies grew more slowly, not 21 %.

## What it does to the shortlist

FINDING-437 put history's growth and margins into the pages. With the growth above instead:

| Version | Middle return, all 351 | At 10 % or more, of 36 shortlisted |
|---|---|---|
| The page | 7.9 % | 36 |
| Growth from history, bought growth included | 9.8 % | 33 |
| **Growth from companies that buy few others** | **7.4 %** | **28** |
| Bought growth included, and margin halfway to its average | 3.2 % | 20 |
| **Few purchases, and margin halfway to its average** | **1.1 %** | **14** |

**10 of the 15 companies that passed every version still pass:** Academy, Bright Horizons, Columbia, First American, Gentex, Grand Canyon,
H&R Block, Movado, Progress Software and Silgan. Central Garden & Pet, Crocs, Hamilton Lane, La-Z-Boy and Pool drop out. They still
return 8.6 to 9.5 % in their weakest version.

**The four companies left in [FINDING-511](FINDING-511-four-companies-left-after-every-check.md) all pass:** H&R Block, First American, Grand Canyon and
Progress Software.

## Who buys companies on the shortlist

The page model leaves the cash with shareholders. Seven of the 36 spent more than half of today's yearly owner earnings on buying companies,
on average from 2021 to 2025: AZZ (122 %), Progress (107 %), Omnicell (99 %), Central Garden & Pet (72 %), Crocs (61 %), La-Z-Boy (60 %) and
Silgan (59 %). For all but Progress and La-Z-Boy, most of it was one or two large purchases. For these companies, what a purchase earns matters as much as growth.
[FINDING-420](FINDING-420-do-the-survivors-earn-on-new-money.md) found about 8 % a year for Progress and 5 % for La-Z-Boy since 2019.

## Limits

- **A company that will spend little is known only afterwards.** Some spent little because they were doing badly, so this history may be a
  little too gloomy for a healthy company that chooses not to buy.
- **62 % of the low-spending cases filed no figure at all,** and I count that as nothing spent. Among those that filed a small figure, the middle
  growth was 2.1 %, so this does not explain the result.
- Purchases paid for with shares are not counted. Growth of companies that later sold a division is not corrected.
- Companies that vanished within three years are missing, as in FINDING-436.
- I chose the limits of 2 % and 20 % before I saw the results, and tried no others.

**A rule for new pages:** compare base growth with the low-spending column. A page that assumes more must say where the growth comes from, and
take the price of planned purchases out of the cash. No published page, view or shortlist rule changes.

**To repeat it:** `docs/evidence/FINDING-599/growth_without_deals.py` and `paid_growth.py`. The figures are beside them. I recalculated the split and
the growth table with separate code and got the same.
