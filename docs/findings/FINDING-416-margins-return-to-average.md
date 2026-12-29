# FINDING-416: Do my base cases assume margins that will not last?

- **Date** 2026-12-24
- **Session** Claude #446
- **Data** SEC filings only; no prices or returns

**Answer: often, yes. In 117 of 172 dossiers the base case ends with a better margin than the company's own five-year
average. History says an unusually good margin mostly fades within three years.**

If the margin instead ends halfway between today's and that average, 13 of the 30 shortlisted companies I could check
still return 10 % a year, not 30.

## Why I asked

A second check of Graco found that I had counted $60M of capital spending. The company expects about $80M this year.
Graco's assumed margin was also far above its past. I wanted to know how common that is.

"Margin" here means owner earnings before interest as a share of revenue: operating cash, less capital spending and
stock pay.

## What usually happens

I used all US-listed companies in the [ADR-492](../adr/ADR-492-dossier-case-base-rates.md) data with revenue of
$100M to $20B and a margin of 2 % to 40 %. That gave 5,693 cases from 1,430 companies, with starting years from 2013 to 2022.
For each I compared the latest year's margin and the five-year average with the margin three years later.

| | Cases | Gap from the average at the start | Gap three years later |
|---|---|---|---|
| Latest margin above the average | 3,497 | +3.0 points | +0.8 points |
| Latest margin below the average | 2,196 | −2.0 points | −0.9 points |

Which guess came closest? These are typical (median) misses, in points of margin:

| Guess for three years later | All | Latest above average | Latest below average |
|---|---|---|---|
| Same as the latest year | 4.3 | 4.3 | 4.2 |
| The five-year average | 3.9 | 3.9 | 3.9 |
| Halfway between the two | 3.9 | 3.8 | 4.0 |

- The good margins faded in nine of the ten starting years. The exception was 2017, when they rose.
- Halfway is a mild test. After three years, about a quarter of a good gap was left, not half.
- No guess is accurate. A typical miss of about 4 points is large next to a margin of 10 %.

## What it does to the dossiers

| | Dossiers checked | Base margin above the average | Base return of 10 % or more | Same, margin halfway |
|---|---|---|---|---|
| On the shortlist | 30 | 21 | 30 | 13 |
| Not on the shortlist | 142 | 96 | 56 | 40 |

The shortlist is no more hopeful about margins than the rest. The lean is in how I set margins everywhere: I started
from the latest year.

**Still at 10 % or more:** Gentex, Central Garden & Pet, La-Z-Boy, H&R Block, Grand Canyon, Pool, Academy, Silgan,
Robert Half, Columbia, Crocs, Bright Horizons and Progress Software.

**Fall the furthest:** Blackbaud, HealthEquity, Urban Outfitters, CarGurus, Levi Strauss, Alamo and Omnicell. For some there is
a real reason for a higher margin. CarGurus closed a business that lost money. HealthEquity earns more
when interest rates are high, and they were near zero in 2021. Each of these now rests on that reason.

## What changed

- Each dossier folder holds the company's own margins by year in `margins.json`.
- The shortlist has a new column with the halfway result. The two tests for joining the list are the same.
- New dossiers must give the five-year average, and a reason if the base margin is far above it.
- No published input or result changed.

## Limits

- For nine dossiers the filings do not give five full years on the same items, so there is no figure.
- Only companies that still reported three years later can be counted. 1,329 cases have no later figure.
- The five years to 2025 include 2021 and 2022, when stimulus, shortages and overstocked warehouses moved margins both ways.
  That raises the average for some retailers, such as Academy, and lowers it for others.
- The halfway test keeps my growth and exit multiple. A multiple often rises when profit is low, so some of the falls are
  overstated.
- The figures come from standard tags. A few differ by about a point from the tables in the dossiers, which adjust for
  leases, refunds and interest received.
- I first counted AZZ as a fourteenth survivor. Its latest year held a $273M payout from a joint venture, which lifted the average. With
  the payout taken out, its base case returns 7.9 % at the halfway margin. I looked for other jumps like this only by eye, so some may remain.
- The study leaves out spending on software and accepts fewer tags than the dossier files do. I reran it the dossier way on 2026-12-24
  and the result holds. The typical good gap fell from 2.9 points to 1.0 (7,943 cases, 1,678 companies), against 3.0 to 0.8 above. The
  typical misses were the same: 4.3 for the latest year, 3.9 for the average and 3.9 for halfway. Of the 7,943, 4,927 started above their
  average and 3,016 below it. Another 1,699 cases have no figure three years later.
- The difference between the two runs comes from which companies are in them. For the 5,664 cases in both, the good gap fell from 3.0 points
  to 0.8 either way. For the 2,279 cases only the dossier way can see, it fell from 2.6 to 1.5, so more than half was left. The peer agent
  found this and I reproduced it. For companies like those, halfway is slightly harsher than history, not milder.
- "About a quarter was left" compares two medians. It does not mean that each company keeps a quarter of its gap.
- The guesses differ little: 3.8 or 3.9 points against 4.3. I did not test that on data I had not seen.
- The results can stack. Central Garden survives here, but returns only 8.6 % a year if its seasonal cash is removed too. The peer agent
  worked that out.
- I chose the halfway rule after seeing the data. It is a check on my estimates, not a trading rule.

To repeat it, from `backend/`:
`PYTHONPATH=. uv run python scripts/margin_persistence.py report ../docs/evidence/ADR-496/margins.json.gz`

For the rerun with the dossiers' own tags, use `margins-dossier-tags.json.gz` in the same folder. The tags are listed in
`app/research/equity/margin_history.py`, and the script's first lines say how to rebuild both files from SEC data.
