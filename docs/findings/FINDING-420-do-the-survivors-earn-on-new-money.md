# FINDING-420: Do the shortlist's survivors earn a good return on new money?

- **Date** 2026-12-24
- **Session** Claude #448
- **Data** SEC filings and one IRS table. For the nine survivors, every price and forecast return was already published in the dossiers. Prices are new only for the second group.
- **Rows** [capital-years.json](../evidence/FINDING-420/capital-years.json), 235 company-years for 29 companies

**Answer: for most, no. Of the nine companies that still pass with every recorded fault (Crocs left out), only H&R Block, Pool and Bright Horizons earned clearly more than
10 % after tax on the money they added since 2019. I keep three theses to follow: H&R Block, Pool and Grand Canyon. None is a buy at today's price,** because
each returns less than the assumed 8 % for the index if its multiple falls by about a quarter.

## How it is measured

- **Capital** is equity plus debt, less cash and investments. Purchases of other companies count in full, including goodwill.
- **Money added** is the change in capital, plus the amortization and write-downs taken on the way. A company cannot improve its figure by writing off a bad purchase.
- **Return** is 75 % of the change in yearly operating profit before amortization and write-downs, divided by the money added. "n/a" means that little or no money was added.
- To rebuild a company: `scripts/company_dossier.py capital <companyfacts.json>`.

## Result

Start years differ, so I show three. A start in 2022 catches the boom in home goods and hiring.

| Company | Since 2018 | Since 2019 | Since 2022 | On all capital now | Matched company, since 2019 |
|---|---|---|---|---|---|
| H&R Block | 11 % | 27 % | 181 % on only $65M | 113 % | Intuit 15 % |
| Pool | 14 % | 13 % | n/a, profit down $446M | 19 % | SiteOne 8 % |
| Grand Canyon | n/a | n/a | n/a, profit up $28M | 46 % | Perdoceo 34 %, Stride 35 % |
| Bright Horizons | 16 % | 19 % | n/a, profit up $165M | 14 % | KinderCare −11 % (since 2022) |
| Progress | 7 % | 8 % | 5 % | 13 % | OpenText 9 % |
| La-Z-Boy | 4 % | 5 % | −21 % | 15 % | Ethan Allen and Havertys: n/a, both shrank |
| Academy | no data | 9 % (since 2020) | −56 % | 17 % | Dick's 22 % |
| Gentex | −5 % | −3 % | 13 % | 17 % | Visteon 22 %, Autoliv 67 % |
| Robert Half | n/a | n/a | n/a, profit down $814M | 7 % | Korn Ferry 23 %, Kforce n/a |

**Does the money added match the cash spent?** I compared it with capital spending, purchases and working capital since 2019, less depreciation.

| $M | Capital spending | Purchases | Depreciation | Stock less supplier bills | Explained | Money added |
|---|---|---|---|---|---|---|
| H&R Block | 500 | 687 | −498 | not separated | 689 | 781 |
| Pool | 279 | 973 | −198 | +338 | 1,392 | 1,429 |

Pool matches within 3 %. For H&R Block, 12 % of the money added is not explained. Grand Canyon added only $36M since 2021, too little to test. I did not reconcile the others.

## Ranking by evidence, not by return

1. **H&R Block.** No customer matters on its own, the cash record is long, and rivals and the IRS publish yearly figures that can test the thesis.
2. **Pool.** It has 125,000 customers, none as large as 10 %. The money added matches the cash. Rivals are winning a little: Hayward sold it 33 % of its goods in 2025, down from 36 % ([second check](../equity/POOL-2026-12-23/README.md)).
3. **Grand Canyon.** The accounts are clear, but one customer decides the outcome.
4. **Progress.** Purchases earn 7–8 % after tax, a thin margin over loans costing about 5.9 % before tax, and debt is heavy.
5. **Gentex.** It added about $819M since 2019 and earns less than it did then. No debt, but nothing shows that new money works.
6. **La-Z-Boy.** New money earned 5 % at best.
7. **Academy.** Profit has fallen since 2021 while it added $657M.
8. **Robert Half.** The forecast needs the margin to recover from a collapse. Its closest rivals fell too, so the filings cannot say whether that will happen.
9. **Bright Horizons.** Good returns on new money, but the abuse claims cannot be sized. That disqualifies it whatever else is true.

## The three theses

### H&R Block: clients who keep accepting higher prices

- **Customers:** mostly households, with 22.3 million returns in FY2026. I found no large customer named in its annual report.
- **Rivals are gaining.** Its assisted returns fell 0.1 % in FY2026, while returns e-filed by all professionals rose 0.6 % by May 8. Its paid online returns fell from
  3.8 million to 3.6 million, while all self-prepared e-filing rose 1.7 %. Intuit expected customers of its expert-help service to grow 38 %, and that service's revenue grew 37 %.
- **New money:** little is needed. Since 2022 profit rose $157M on $65M added. That is price, not volume, and it ends when clients refuse.
- **Price:** at $48.37 the base case returns 13.4 % a year. If the multiple falls from 9.4 to 7 it returns 5.2 % as published, a little less after the later correction for buybacks. If price rises stop as well, −3.1 %.
- **Against Intuit:** Intuit grows faster but has put in $22.8B since 2019 at 15 %. H&R Block needs less money and is losing ground. I do not compare prices, because Intuit is in a sealed test.
- **What could help:** February's early-season figures and May's full season.
- **What ends it:** assisted returns fall more than 1 %, the average charge rises less than 2 %, or paid online returns fall more than 5 % again.

### Pool: the largest wholesaler in a business of repairs

- **Customers:** none matters alone, and 64 % of sales are upkeep. The risk is on the other side: three makers supply 43 % of what it sells.
- **Rivals:** its own report says that "barriers to entry in our industry are relatively low". Home Depot has owned a rival pool wholesaler, Heritage, since 2024.
- **New money:** 13 % since 2019, but that is what is left of the boom: half of the profit gained by 2021 has gone. Profit fell by $446M after 2022 while capital fell by only $296M.
- **Price:** at $199.62 the base case returns 10.7 %. If the multiple falls from 19.4 to 15 it returns 1.8 %. If sales are slow as well, −5.7 %.
- **Against SiteOne,** which does the same for landscapers: it earned 8 % on new money and has 12 % on all capital, so Pool is the better business. Price does
  not separate them: if its multiple falls from 23 to 15, SiteOne returns 0.8 %, though its base case is higher at 15.0 %. I first wrote that SiteOne was in a sealed test. That was wrong.
- **What could help:** two quarters of volume growth, and the Team Horner purchase, if its price turns out to be fair.
- **What ends it:** an operating margin below 10 % in 2027, sales growth under 2 % for a year, or a large maker selling directly.

### Grand Canyon: a long contract that needs almost no money

- **Customers:** one university, GCU, is 89 % of revenue. The contract runs to 2041.
- **Rivals:** GCU cannot leave early just because it wants to. The real rivals are other online universities competing for its students.
- **New money:** capital has stayed near $450M since 2021. It gives its cash back instead, $1.18B in buybacks since then, so there is no growth on new money to judge.
- **Price:** at $111.78 the base case returns 11.6 %. If the multiple falls from 11.2 to 8 it returns 2.8 %. If enrolment falls as well, −7.9 %.
- **Against Perdoceo:** Perdoceo earned 34 % on new money, has $777M of cash, and still returns 6.0 % if its multiple falls by a quarter. Its base case is lower, 9.2 % with recorded
  faults, and two lawsuits cannot be sized. Grand Canyon's risk can at least be watched in GCU's accounts.
- **What could help:** GCU refinances early, or the first forecast under the new contract in February is good.
- **What ends it:** GCU has not refinanced its 2028 bonds by the end of 2027, or it asks to change the contract.

## A second group, chosen on new money first

I then searched all American filers for companies that earned at least 20 % on money added since 2019, with profit no lower than in 2022 and modest debt. 125 passed, and 55 of them are outside the
sealed tests and have no dossier. No share price was used until after that step.

- **Most are expensive.** About two thirds of those I priced offer less than 5 % a year in owner earnings.
- **The cheaper ones are often being bought.** MarketAxess was taken over on December 18, Payoneer and Lantheus have agreed deals, and JBS has offered to buy the rest of Pilgrim's Pride. Their prices follow the deals.
- **I valued three of the rest.** [Mueller Industries](../equity/MLI-2026-12-24/README.md) returns 5.6 % a year in the base case and [Primoris](../equity/PRIM-2026-12-24/README.md) 6.3 %.
  [Innovex](../equity/INVX-2026-12-24/README.md) returns 10.4 %, but it loses 6 % to 12 % if drilling slows, and an unsettled patent case could take it below 10 %.
- **I also valued [Visteon](../equity/VC-2026-12-24/README.md), the match for Gentex.** It earned far more on new money, but its base case returns only 5.9 %, because cash is weak this year.
- **The search missed companies that report no operating profit.** A second pass on profit before tax, at 15 % or more, found 34, and 19 of them were open to study. Most are banks, insurers or lenders.
  I valued [Hamilton Lane](../equity/HLNE-2026-12-24/README.md) from that list: 10.9 % in the base case, −7 % to +1 % if investors withdraw as much as they add.
  It is now on the shortlist. Its rival [StepStone](../equity/STEP-2026-12-24/README.md) returns 10.3 %, but owes its wealth team $2.9B, more than half its market value.
- **The measure can mislead.** Mueller's 61 % rests on copper margins that rose after 2020. Primoris showed 24 % in December 2025, just before six solar projects went wrong. Innovex passed only because its older
  filings belong to the company it merged into. A high past return on new money does not show that it lasts.

## What to do now

Wait. H&R Block is the closest, and its next evidence comes in February and May. The dossiers already give prices at which each would stand up to a weaker case:
about $44 for H&R Block, $160 for Pool and $91 for Grand Canyon.

## Limits

- **The start year changes the answer,** by about 15 points for H&R Block. Its older years also end in April, when it holds more cash than in June.
- **My first H&R Block figure was wrong.** It showed 77 % since 2019, because the company files amortization under an unusual tag. With it, the figure was 28 %.
- **The second one was slightly wrong too. Corrected 2026-12-24:** 27 % since 2019 and 11 % since 2018. H&R Block's 10-Ks for 2024 to 2026 label some other years' cash figures as the year to April 2021, and my program
  used the latest label. It also skipped May and June 2021, when the year end moved. The cash check above had the same fault and looked closer than it is. Dot found both. I corrected the figures by hand from the 2022 10-K
  (0001838862-22-000028), so `capital-years.json` still shows 28 % and 12 %, and `corrections.json` beside it holds the right figures. None of 377 companies I checked has the same labelling fault on this scale.
- The change in profit is not caused only by the money added. Prices, wages and the cycle move it too.
- Grand Canyon's capital before 2021 includes a loan to GCU, so I use later years.
- Dick's bought Foot Locker in 2025, which adds capital before the profit shows. KinderCare's debt may be tagged incompletely. Gentex has no 2025 amortization tag. It was $18M in 2024,
  too little to change its result.
- A flat 25 % tax is used for all.
- The IRS counts stop on May 8, while H&R Block's year ends in June.
- The ranking is my judgement. The nine were picked by a screen I built, so they are not a fair sample.

## Sources

- Figures: SEC companyfacts for each company, by the CIK in the rows, downloaded in December 2026.
- H&R Block: 10-K 0000012659-26-000026. Pool: 10-K 0001193125-26-074833. Grand Canyon: 10-K 0001104659-26-017047, 10-Q 0001104659-26-122668.
- Intuit: 10-K 0000896878-26-000037, results 0000896878-26-000029, forecast of May 20 0000896878-26-000024. SiteOne: 10-K 0001650729-26-000005.
- IRS: [filing statistics to May 8, 2026](https://www.irs.gov/newsroom/filing-season-statistics-for-week-ending-may-8-2026).
- Home Depot and Heritage: [Pool & Spa News](https://www.poolspanews.com/?p=30482).
