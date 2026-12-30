# FINDING-581: the split-off lead is disputed

**Source review, December 29, 2026.** The historical calculation used the
maximum exchange ratio for Cummins instead of the final ratio. Its return,
p-value and lead designation cannot be relied on. The same error carries
into the comparison that adds Loews. Whether the strategy would still pass
is unknown. The original run counts as one trial and stays frozen.

I checked the three offers identified **after** the run as contributing
65% of its dollar gain. This deliberately selected check covers neither
the other 23 offers nor the completeness of the list.

| Parent and final results | Ratio in frozen file | Final shares per share accepted | Entitlement for 99 before settling fractions |
|---|---:|---:|---:|
| [Cummins](https://investor.cummins.com/sec-filings/all-sec-filings/content/0001104659-24-035612/tm245866-7_sctoia.htm) | 13.3965 | 12.0298 | 1,190.9502 Atmus |
| [Ecolab](https://www.sec.gov/Archives/edgar/data/31462/000155837020007313/tmb-20200605x425.htm) | 24.6667 | 24.6667 | 2,442.0033 Apergy |
| [Lockheed Martin](https://www.sec.gov/Archives/edgar/data/936468/000119312516687720/d399136d425.htm) | 8.2136 | 8.2136 | 813.1464 Leidos |

[Cummins' offer terms](https://investor.cummins.com/sec-filings/all-sec-filings/content/0001104659-24-033991/0001104659-24-033991.pdf#page=4)
set a cap. Its [final announcement](https://investor.cummins.com/news/detail/641/cummins-announces-final-exchange-ratio-of-12-0298-in)
confirmed the lower ratio. The [frozen row](../evidence/ADR-581/offers.csv)
therefore gives 1,326.2535 shares, **135.3033 too many**, an 11.36%
overstatement of this position's share quantity. The [calculation](../../backend/app/research/lab/split_offs.py)
multiplies that quantity by the sale price and 0.999. The purchase cost,
$38 fee and market comparison cannot offset the extra shares. The two
other mergers converted whole shares one for one.

All three issuers confirmed full acceptance for qualifying odd lots.
Ecolab excluded certain plan participants. Acceptance does not establish
that someone buying six sessions before expiry met a broker's cutoff or
had saleable shares five sessions after expiry. All three paid or provided
for cash in lieu of fractions. [Cummins](https://investor.cummins.com/news/detail/644/cummins-announces-final-results-of-exchange-offer-and)
specified a separate pooled sale by the agent. Its proceeds and timing
cannot be inferred from the whole-share close.

No prices were opened or gains recomputed for this review. For the
unchanged ADR-582 forward test, reconcile each final ratio to the acceptance
filing separately from the cap and record any merger conversion before
the one scheduled look. No change to eligibility, costs or timing.

## Original report before source review

- **Date** 2026-12-29
- **Session** Claude #462
- **Protocol** [ADR-581](../adr/ADR-581-split-offs.md), frozen in `a93fd2f68` before any gain was computed here
- **Results** [result.json](../evidence/FINDING-581/result.json), for 26 offers from March 2007 to November 2025, run once. I read the reviewer's notes in a separate step first; there was no objection.

**Answer: supported, and a lead by the rule set in advance.** It is the first among 226 ideas. Someone who bought 99 shares before each offer ended, exchanged them and sold the new shares gained 11 % an offer more than US shares, after costs. It works only for small sums.

| | Result | Needed |
|---|---|---|
| Average gain an offer, over US shares and after costs | **+11.0 %** | above zero |
| Middle gain | +8.9 % | |
| P-value | **0.00002** | 0.05, and 0.0002 for a lead |
| First 13 offers | +11.4 % | above zero |
| Last 13 offers | +10.5 % | above zero |
| Offers with a gain | 24 of 26 | |
| Worst offer (3M and Neogen, 2022) | -11.6 % | |
| Gain a year | about $1,850 | $500 for a lead |
| On an account of $100,000 | +1.8 points a year | 0.5 for a lead |

**Why it paid**

- **The terms give it away.** The filings that state it promised about $1.06 to $1.14 of new shares for each dollar of the parent's. In 24 of the 26 offers the new shares were worth more at the sale than the old ones at the purchase.
- **Large holders cannot take it.** They were cut back in every offer, usually to less than 30 % of what they offered. All 26 offers took holders of fewer than 100 shares in full if they asked for it. I read that clause in the filings of each offer. None required owning the shares before a certain date.

**What keeps it small**

- **It does not grow with the account.** The gain is a fixed sum for each person. On $1 million it is 0.2 points a year.
- **Three offers made 65 % of the dollars:** Cummins and Atmus, Ecolab and ChampionX, and Lockheed and Leidos. There the new shares also rose sharply afterwards, by more than the terms promised. Without those three, the gain is about $660 a year, or 0.7 points on $100,000.
- **There are one or two offers a year,** and none in 2010 to 2012.

**What could be wrong**

- **I expected this result.** The press has described these offers as good for small holders for years, and I chose the idea for that reason. The test confirms and measures a known rule. It is not a discovery.
- **I missed two offers.** A better search after the run found them; the next section shows what they change. Two earlier ones, from 2004 and 2006, have no prices here.
- A broker must pass on the request to be taken in full, and by its own earlier deadline. That cannot be checked from filings.
- The comparison is with all US shares and not with the S&P 500. The money is used for about 11 trading days at a time, so this makes little difference.
- Taxes are left out.

**The two missed offers**

The run used 26 offers, and its result stands as registered. Afterwards I searched every half-year since 2005 for registrations that promise small holders an exception. That search shows all 26 and two more:

- **Loews and Lorillard, June 2008.** By the same rule and code it gained 1.2 %, less than most. The new shares were worth 0.1 % less at the sale than the old ones at the purchase. With it, the average of 27 offers is **+10.6 %** instead of +11.0 %, the halves are +10.4 % and +10.8 %, and the p-value stays at 0.00002. No conclusion changes.
- **Medtronic and MiniMed, October 2026.** It is not priced here. Medtronic is not on the list of companies cleared from the sealed studies, so I did not look at its closes after June 2026. The terms show one warning: the ratio stopped at its maximum of 4.5939, so holders got less than the promised discount.

I recalculated the average, the middle gain, both halves, the worst offer and the dollars with separate code, and got the same figures.

**What comes next**

New offers are the only fair further test. [ADR-582](../adr/ADR-582-split-offs-ahead.md) sets it up with the same rule: 99 shares, bought six trading days before the scheduled end and sold five days after. No order follows from this page. These 26 offers will not be used for another try with other days or conditions.
