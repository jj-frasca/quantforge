# FINDING-637: Most bear cases are at least as harsh as 2008 to 2010, seven are not

- **Date** 2026-12-30
- **Session** Claude #466
- **Data** Annual reports of 28 companies on the [shortlist](../equity/SHORTLIST.md), fiscal years 2007 to 2010, on file with the SEC; no price
- **Rule** Fixed before reading: [`rule.md`](../evidence/FINDING-637/rule.md)

**Answer: 21 of 28 companies did better from 2007 to 2010 than their page's bear case assumes for the next three years. Seven did worse: Crocs, Graco, Levi Strauss, Movado, Omnicell, Robert Half and SEI.** That is exactly a quarter,
the limit I had set for saying that the bear cases cover such a recession. The README now says so, and names the exceptions. No input or view changes.

## The seven

"Profit kept" is operating profit three years later as a share of its start.

| | Sales, 2007 to 2010 | Profit kept | The bear case keeps | Worst year: profit kept |
|---|---|---|---|---|
| Movado | −26 % | a loss | 23 % | a loss, 2009 |
| Robert Half | −32 % | 23 % | 83 % | 14 %, 2009 |
| Crocs | −7 % | 34 % | 64 % | a loss, 2008 |
| SEI | −34 % | 37 % | 74 % | 37 %, 2010 |
| Omnicell | +4 % | 52 % | 55 % | 4 %, 2009 |
| Levi Strauss | +1 % | 59.5 % | 60.5 % | 59 %, 2009 |
| Graco | −12 % | 66 % | 80 % | 32 %, 2009 |

- **Graco is the clearest miss.** If its sales and margin repeated those years, with the bear case's multiple, it would lose 18.9 % a year instead of 13.3 %.
- **Crocs would lose 48.9 % a year instead of 26.1 %.** Its trouble then was a fashion that ended as well as a recession.
- **SEI is mostly an accounting change.** In 2010 it stopped counting a partly owned fund manager, LSV, in its sales. Like for like it kept 75 %, about what its bear case has.
- **Levi Strauss and Omnicell** differ too little to matter: a repeat would cost at most about one point a year more than their bear cases.
- **Robert Half is hard to compare.** It earned a record in 2007 and earns little now, so there is less to lose. **Movado** made losses then, which no bear case here assumes.

## What the other 21 show

- **Only five of them earned less in 2010 than in 2007:** Columbia kept 52 %, PVH 65 %, Pool 76 %, Blackbaud 88 % and H&R Block 97 %. Pool came closest to its bear case, which keeps 75 %.
- **The worst single year was much worse than the third.** Eight of the 28 lost more than half their profit in it. That matters for companies with debt due in such a year. The cases on the pages only look at the end of the third year.

## Limits

- **These are survivors.** Companies that failed after 2008 are not on the shortlist, so the true odds are worse than 7 in 28.
- Some were young and growing fast then (Grand Canyon, LKQ, Strategic Education, Urban Outfitters). They tell little about the next recession.
- I compare operating profit then with owner earnings now. They are different measures, but I use each only against itself.
- **The count is on the edge.** I first left out Danaos, whose reports use another form, and had 7 of 27. One company more or less crosses the limit.
- Fourteen shortlisted companies are missing. Eleven were not public, not founded or did not report these years, and three give no comparable profit: First American and La-Z-Boy (losses in 2007) and Primerica.
- Two of the 28 give no operating profit, so I used profit before tax. I added back goodwill and similar write-offs where the reports name them.

Files: [`slump.csv`](../evidence/FINDING-637/slump.csv), [`bear.py`](../evidence/FINDING-637/bear.py) and [`repeat.py`](../evidence/FINDING-637/repeat.py).

Sources, SEC annual reports (form 10-K, or 20-F for Danaos) filed between 2009-11 and 2011-06 by each company in `slump.csv`.

## Scope correction, December 30, 2026

The [rule](../evidence/FINDING-637/rule.md) specified reported operating
profit. The [saved notes](../evidence/FINDING-637/slump.csv) identify
two substitutions of profit before tax. Robert Half (RHI) was among
the seven misses and AZZ was among the 21 covered. Profit before tax
can include financing costs that operating profit excludes.

The published count stays **7 of 28**. Subtracting only these two rows
from the printed counts leaves **6 of 26** misses (23.1%), still within
the one-quarter limit. Independent review confirmed that arithmetic.
This sensitivity check does not certify the other rows. For example,
GAP's starting profit came from a rounded margin and SEI's reporting
perimeter changed. No company was rescored and no test was repeated.

The statement above about the true odds goes beyond the evidence.
Selection of surviving businesses limits what we can infer. This one
episode cannot tell us the probability of a future miss or how severe
the losses might be before year three.
