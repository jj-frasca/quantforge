# FINDING-603: the companies that vanished do not rescue my base cases

- **Date** 2026-12-30
- **Session** Claude #464
- **Data** SEC filings and filing lists, and the prices already on the pages; no return was looked up
- **Settles** the first limit of [FINDING-601](FINDING-601-base-cases-without-bought-growth.md)

**Answer: my base cases lean hopeful whatever became of the missing companies.** FINDING-601 found that 31 % of similar companies did as well as
a typical base case. A quarter of its past cases had no end figure, so the true share could have been anywhere from 24 % to 47 %. Their filing lists narrow
that to between 26 % and 39 %. All of it is below the 40 % that would show no lean.

## What became of them

| Of the 3,457 cases without an end figure | Cases | Share |
|---|---|---|
| The company was bought or taken private | 1,690 | 49 % |
| It kept filing yearly reports, but an item I need is missing | 1,380 | 40 % |
| It went bankrupt | 165 | 5 % |
| It stopped filing, and I saw no reason | 222 | 6 % |

## What that does to the result

Every row charges purchases 8 % a year, as in FINDING-601. Companies that kept filing are left out, because a missing item says nothing about how they did.

| How the others are counted | Did as well as the bear case | As the base case | As the bull case | Enough to beat the index at the page's price |
|---|---|---|---|---|
| All left out, as in FINDING-601 | 62 % | 31 % | 18 % | 32 % |
| Bankrupt or no reason seen: missed every case | 60 % | 30 % | 17 % | 31 % |
| The same, and every bought company also missed | 52 % | 26 % | 15 % | 27 % |
| The same, but every bought company met every case | 65 % | 39 % | 28 % | 40 % |

- **The last row is too kind.** It says that every bought company would have met even the bull case. Many are bought because they struggle.
- **About one in nine cases ended with the company being bought.** (1,690 of 14,510.) Its holders were paid at once, often above the last price. My pages have no case for that,
  which is one way they can be too gloomy. These figures cannot say how much it is worth.
- **About one in ninety ended in bankruptcy** within roughly four years. Every company here began with a healthy cash margin of 2 % to 40 %.

## Limits

- I sorted companies by form names and item numbers, not by reading. "Bankrupt" is a report of item 1.03. "Bought" is a merger or tender form or a change of control.
  Nine names drawn from each group looked right.
- A company that reorganised under a new registration can be counted as bought, although it went on.
- The other limits of FINDING-601 remain: the 8 % charge is my choice, and purchases paid for with shares are missed.

**What changes:** the shortlist page now quotes FINDING-601's figure for stress cases, about four in ten and not one in three. No estimate, view or shortlist
rule changes.

**To repeat it:** `docs/evidence/FINDING-603/missing_ends.py`; the figures are in `result.json`, and what became of each case is in `fates.csv`.
