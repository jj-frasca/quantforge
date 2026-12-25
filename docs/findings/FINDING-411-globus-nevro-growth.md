# FINDING-411 — When does 5% growth outside Nevro suffice for Globus?

**At $79.20, 5% annual growth outside Nevro would require Nevro sales
to be nearly stable.** The [Globus Medical dossier](../equity/GMED-2026-12-23/README.md)
says a recovery to at least 5% base-business growth with margins holding
would lift the base return above 10%. With the latest quarter's sales mix,
the 10% boundary is a Nevro decline of 2.75% a year before costs or 1.84%
after costs. Faster contraction breaks the claim at 5% growth, even
allowing the dossier's modest margin improvement.

## What customers bought

The [November 5 release, base business and Nevro sales table](https://www.sec.gov/Archives/edgar/data/1237831/000162828026071042/gmed-q32026ex991.htm)
separates Q3 product sales. Figures in USD millions.

| Sales | Q3 2025 | Q3 2026 | Change |
|---|---:|---:|---:|
| Outside Nevro | 669.794 | 690.018 | +3.02% |
| Nevro | 99.254 | 73.701 | −25.75% |
| Total | 769.048 | 763.719 | −0.69% |

The [September 10-Q, management discussion of net sales](https://www.sec.gov/Archives/edgar/data/1237831/000162828026071165/gmed-20260930.htm)
attributes a $22.1m drop in US spinal cord stimulation sales to fewer
US trials. The company cut group revenue guidance to $3,090m. It did
not supply the forward paths below. Q3 gives a 9.65% Nevro share of
current sales, used here as a proxy for the full-year mix.

## Three years of 5% growth in the rest of the business

Apply the same companywide margin to combined sales each year. Keep
all other [base inputs](../equity/GMED-2026-12-23/inputs.json) fixed,
including the December 21 price. Net returns charge 10 bp each on the
funded purchase and sale under ADR-491. The assumed index earns 8% net.

| Nevro growth per year | Year 3 sales ($m) | Terminal value/share | Gross/year | Net/year | Entry for 10% net |
|---|---:|---:|---:|---:|---:|
| Flat | 3,530.06 | $106.07 | 10.23% | 10.15% | $79.53 |
| −10% | 3,449.25 | $103.86 | 9.46% | 9.38% | $77.88 |
| Q3 rate repeated | 3,353.95 | $101.23 | 8.52% | 8.45% | $75.90 |

Even the flat case leaves only $0.33 of entry price headroom. All three
clear the assumed index, but two miss the required return before fees.
A different mix narrows the cushion further. Use $237.392m of Nevro
sales out of $2,313.185m for the first nine months of 2026 (10.26%).
The three net returns become 10.12%, 9.31% and 8.31%. The 10% boundaries
move to −2.25% gross and −1.41% net for annual Nevro growth. The April
2025 acquisition makes prior nine-month sales unsuitable as a full-period
comparison.

**Keep the watch decision.** At FY2026 results, compare both product
lines with the prior Q4 and update the starting mix. Look for stabilization
in US trials alongside recovery outside Nevro. Recheck the margin and
dated price before revisiting the valuation. Product-level profitability
could also change as the mix shifts. This exercise holds it implicit in
the group margin. The original lower-margin scenario remains relevant.

## Reproduction and scope

One existing issuer selected for a specific sufficiency claim. Before
calculation, fix the Q3 mix, the three paths and the nine-month mix
check. Predict the −10% case misses. Require all three to exceed 10%
net for an unqualified pass and check the original gross assertion
separately. These are dependent sensitivities with no new strategy
trials, untouched observations, probabilities or measured outperformance.

For starting Nevro weight w, annual Nevro growth g and years t = 1, 2, 3,
compute each year's sales separately. Use 73.701 / 99.254 − 1 for the
repeated Q3 rate. Money and shares are in millions.

    R(t) = 3090 × [(1 − w) × 1.05^t + w × (1 + g)^t]
    E(t) = R(t) × (0.195 + 0.005 × t/3)
    V = [871 − 106 + E(1) + E(2) + 17.5 × E(3)] / 136

The last coefficient includes year-three cash and a 16.5× exit. Solve
V = 79.20 × 1.10³ for gross and multiply the target by 1.001 / 0.999
for net. V rises strictly with g above −100%. Bisection on [−1, 1]
bracketed each target, with opposite signs at ±0.0000001 around each
root. Setting both growth rates to 3% reproduced the original evaluator
at 8.7649% gross and the read-only net command at 8.6924%. No saved
scenario changed.
