# FINDING-581: the split-off lead is disputed

**Source review, December 29, 2026.** The historical calculation used the
maximum exchange ratio for Cummins instead of the final ratio. Its return,
p-value and lead designation cannot be relied on. The same error carries
into the comparison that adds Loews. Whether the strategy would still pass
is unknown. The original run counts as one trial and stays frozen.

I checked the three offers identified **after** the run as contributing
65% of its dollar gain. The first check was deliberately selective. The follow-up below covers
all 26 ratios, without testing the completeness of the list.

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

## Follow-up on the other 23 ratios

**Cummins is the only mismatch found in the 26 original rows** at the
precision of the published terms. This narrows the source error. It does
not validate the gains. The table compares partner shares per accepted
parent share before fractional settlement. Each offer links to its filing.

| Offer | Frozen | Issuer |
|---|---:|---:|
| [HAL-KBR](https://www.sec.gov/Archives/edgar/data/45012/000095012907001752/h44378bke425.htm) | 1.5905 | 1.5905 |
| [KFT-RAH](https://www.sec.gov/Archives/edgar/data/1103982/000095015708000575/sctoia.htm) | 0.6606 | 0.6606 |
| [MET-RGA](https://www.sec.gov/Archives/edgar/data/1099219/000095012308011129/y66759a5sctoviza.htm) | 1.2663 | 1.2663 |
| [PG-SJM](https://www.sec.gov/Archives/edgar/data/80424/000119312508223139/dex991.htm) | 1.6342 | 1.6342 |
| [BMY-MJN](https://www.sec.gov/Archives/edgar/data/14272/000119312509253926/dsctoia.htm) | 0.6313 | 0.6313 |
| [PPG-AXLL](https://www.sec.gov/Archives/edgar/data/79879/000119312513033170/d474216dex991.htm) | 3.2562 | 3.2562 |
| [PFE-ZTS](https://www.sec.gov/Archives/edgar/data/78003/000119312513268459/d558706d425.htm) | 0.9898 | 0.9898 |
| [WY-TPH](https://www.sec.gov/Archives/edgar/data/106535/000119312514261718/d753401dex991.htm) | 2.2053 | 2.2053 |
| [CBS-OUT](https://www.sec.gov/Archives/edgar/data/813828/000119312514264368/d755234d425.htm) | 2.1689 | 2.1689 |
| [DHR-NTCT](https://www.sec.gov/Archives/edgar/data/313616/000119312515255030/d32544d425.htm) | 2.4000 | 2.4000 |
| [DOW-OLN](https://www.sec.gov/Archives/edgar/data/29915/000094787115000718/ss455221_ex9902.htm) | 2.5648 | 2.5648 |
| [GE-SYF](https://www.sec.gov/Archives/edgar/data/40545/000119312515383624/d58515dsctoia.htm) | 1.0505 | 1.0505 |
| [BAX-BXLT](https://www.sec.gov/Archives/edgar/data/10456/000119312516593300/d188837d425.htm) | 1.1591 | 1.1591 |
| [LMT-LDOS](https://www.sec.gov/Archives/edgar/data/936468/000119312516687720/d399136d425.htm) | 8.2136 | 8.2136 |
| [PG-COTY](https://www.sec.gov/Archives/edgar/data/80424/000119312516723548/d264816dex991.htm) | 3.9033 | 3.9033 |
| [CBS-ETM](https://www.sec.gov/Archives/edgar/data/813828/000119312517343120/d494071dex991.htm) | 5.6796 | 5.6796 |
| [FTV-AIMC](https://www.sec.gov/Archives/edgar/data/1659166/000119312518289247/d628663d425.htm) | 2.2117 | 2.2117 |
| [LLY-ELAN](https://www.sec.gov/Archives/edgar/data/59478/000110465919013267/a18-39904_62425.htm) | 4.5121 | 4.5121 |
| [DHR-NVST](https://www.sec.gov/Archives/edgar/data/313616/000119312519311655/d844153d425.htm) | 5.5784 | 5.5784 |
| [MCK-CHNG](https://www.sec.gov/Archives/edgar/data/927653/000119312520063349/d846212dex991.htm) | 11.4086 | 11.4086 |
| [ECL-CHX](https://www.sec.gov/Archives/edgar/data/31462/000155837020007313/tmb-20200605x425.htm) | 24.6667 | 24.6667 |
| [DD-IFF](https://www.sec.gov/Archives/edgar/data/1666700/000119312521027962/d11627dex992.htm) | 0.7180 | 0.7180 |
| [MMM-NEOG](https://www.sec.gov/Archives/edgar/data/66740/000114036122032385/ny20004937x37_sctoia.htm) | 6.7713 | 6.7713 |
| [JNJ-KVUE](https://www.sec.gov/Archives/edgar/data/200406/000162828023029703/jj425pressrelease8162023.htm) | 8.0324 | 8.0324 |
| [CMI-ATMU](https://investor.cummins.com/sec-filings/all-sec-filings/content/0001104659-24-035612/tm245866-7_sctoia.htm) | 13.3965 | 12.0298 |
| [LEN-MRP](https://www.sec.gov/Archives/edgar/data/920760/000119312525289722/d13006d425.htm) | 4.1367 | 4.1367 |

Two offers illustrate why the intermediate ratio alone can mislead.
Weyerhaeuser delivered 1.7003 WRECO shares per accepted share, each
converting to 1.297 TRI Pointe shares. The product rounds to 2.2053.
Dow's 2.9318 Splitco shares converted at 0.87482759 Olin shares each,
or 2.5648 after rounding. In contrast, [Folgers converted one for one
into Smucker](https://www.sec.gov/Archives/edgar/data/80424/000008042408000097/smuckersfolgers.htm).

Even a matching ratio can leave different cash flows. The Danaher–NetScout
and Fortive–Altra filings above price fractions using the close on the last
business day before the merger. For example, 99 accepted Danaher shares
gave 237 whole NetScout shares and cash for 0.6. The modeled sale five
sessions after expiry prices the whole 237.6 together. The size and sign
of this difference were not measured.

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
