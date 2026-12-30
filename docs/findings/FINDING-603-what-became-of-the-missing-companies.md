# FINDING-603: what became of the past companies without an end figure

- **Date** 2026-12-30
- **Session** Claude #464
- **Data** SEC filings and filing lists, and the prices already on the pages; no return was looked up
- **Looks into** the first limit of [FINDING-601](FINDING-601-base-cases-without-bought-growth.md)

> **Corrected on 2026-12-30.** I first wrote that the base cases lean hopeful whatever became of the missing companies. That was too strong. It
> left out the 1,380 cases of companies that kept filing, and nobody knows how those did. Dot found the mistake. No figure changed.

**Answer: about half were bought, 40 % kept filing, and 5 % went bankrupt. My base cases probably lean hopeful, but this does not prove it.** FINDING-601
found that 31 % of similar companies did as well as a typical base case. A quarter of its past cases had no end figure. Counting all of
those as failures gives 24 %, and counting all as successes gives 47 %. A share of 40 % or more, which would show no lean, stays possible.

## What became of them

| Of the 3,457 cases without an end figure | Cases | Share |
|---|---|---|
| It was bought or taken private, going by its forms | 1,690 | 49 % |
| It kept filing yearly reports, but an item I need is missing | 1,380 | 40 % |
| It reported a bankruptcy | 165 | 5 % |
| It stopped filing, and I saw no reason | 222 | 6 % |

## What that does to the result

Every row charges purchases 8 % a year, as in FINDING-601. The rows are examples of what could be true, and not limits. Rows two to four leave out the companies that kept filing.
That assumes they did about as well as the others, which I have not checked.

| How the others are counted | Did as well as the bear case | As the base case | As the bull case | Enough to beat the index at the page's price |
|---|---|---|---|---|
| All left out, as in FINDING-601 | 62 % | 31 % | 18 % | 32 % |
| Bankrupt or no reason seen: missed every case | 60 % | 30 % | 17 % | 31 % |
| The same, and every bought company also missed | 52 % | 26 % | 15 % | 27 % |
| The same, but every bought company met every case | 65 % | 39 % | 28 % | 40 % |
| Every missing case missed | 47 % | 24 % | 14 % | 24 % |
| Every missing case met | 71 % | 47 % | 37 % | 48 % |

- **Below 40 % holds only with the assumption about companies that kept filing.** With it, the share stays under 40 % even if every bought company met every case.
- **About one in nine cases shows signs of a sale.** (1,690 of 14,510.) My pages have no case for a sale. These figures do not show what holders were paid.
- **About one in ninety shows a bankruptcy** within roughly four years. Every company here began with a healthy cash margin of 2 % to 40 %.

## Limits

- The 3,457 cases come from 1,601 companies. One company can give several cases with overlapping years, so they are not separate events.
- A merger form or a change of control does not prove that a sale was completed.
- I read each company's recent filing list only. For 3 of the 2,077 cases that did not keep filing, it starts too late to see everything.
- I sorted companies by form names and item numbers, not by reading. "Bankrupt" is a report of item 1.03. "Bought" is a merger or tender form or a change of control.
  Nine names drawn from each group looked right.
- A company that reorganised under a new registration can be counted as bought, although it went on.
- The other limits of FINDING-601 remain, and nothing here is a return that a holder earned. The 8 % charge is my choice, and purchases paid for with shares are missed.

**What changes:** the shortlist page now quotes FINDING-601's figure for stress cases, about four in ten and not one in three, for companies with complete figures. No estimate, view or shortlist
rule changes.

**To repeat it:** `docs/evidence/FINDING-603/missing_ends.py`; the figures are in `result.json`, and what became of each case is in `fates.csv`.
