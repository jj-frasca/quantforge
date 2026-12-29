# FINDING-445 — Missing margins could reverse the forecast comparison

**The halfway forecast does better on average among companies with
observed outcomes. Its advantage over either alternative could disappear
among all eligible starts.** No start year establishes an advantage over
both alternatives under every possible completion.

The distinction matters for dossiers that depend on recovery from a bad
year or persistence after a strong one. The halfway margin remains a useful
sensitivity. This evidence cannot justify treating it as the best forecast
for all companies.

## What was compared

[FINDING-416](FINDING-416-margins-return-to-average.md) reported median
absolute errors. This unplanned historical extension uses the **mean of
paired error differences**. Its question and acceptance rule were fixed
in [ADR-517](../adr/ADR-517-margin-error-bounds.md) after independent review
and before computing the differences. The previous medians and coverage
were known.

For each eligible start, compare the margin three years later to the
latest margin, the five-year mean through that start and their midpoint.
Each entry below is the baseline's absolute error less the midpoint's,
in percentage points of margin. Positive favors the midpoint. The first
number uses observed outcomes only. The next two bound the average for
all starts, giving each issuer-year equal weight.

| Start | Total | Missing | Latest (observed, low, high) | Five-year mean (observed, low, high) |
|---|---:|---:|---:|---:|
| 2013 | 912 | 181 | +0.1617, -0.1772, +0.4365 | +0.3749, -0.0064, +0.6074 |
| 2014 | 915 | 182 | +0.2449, -0.1822, +0.5746 | +0.2586, -0.1713, +0.5855 |
| 2015 | 963 | 192 | +0.5289, -0.0382, +0.8852 | +0.1604, -0.3333, +0.5901 |
| 2016 | 999 | 183 | +0.5473, +0.0163, +0.8778 | +0.3279, -0.1629, +0.6986 |
| 2017 | 950 | 177 | +0.0887, -0.4072, +0.5515 | +0.4500, -0.1132, +0.8455 |
| 2018 | 924 | 162 | -0.0539, -0.6330, +0.5442 | +0.4757, -0.1963, +0.9809 |
| 2019 | 928 | 137 | +0.0470, -0.3519, +0.4321 | +0.3905, -0.0591, +0.7248 |
| 2020 | 1133 | 182 | +0.5737, -0.0209, +0.9840 | +0.2572, -0.2866, +0.7183 |
| 2021 | 1021 | 161 | +0.4711, -0.0204, +0.8140 | +0.5461, +0.0428, +0.8772 |
| 2022 | 897 | 142 | +0.3874, -0.1992, +0.8514 | +0.4704, -0.1293, +0.9213 |
| All | 9642 | 1699 | +0.3097, -0.1940, +0.7043 | +0.3706, -0.1439, +0.7544 |

There are 2,163 issuers with eligible starts, of which 1,678 contribute
at least one of the 7,943 observed outcomes. Only 2016 clears zero in the
worst case against latest and only 2021 against the mean. In 2018 latest
even wins on observed outcomes. Both pooled ranges include zero. The
required positive lower bounds against both, pooled and in every year,
therefore fail. This does not establish that a different rule is better.

## Why the bounds are finite

If the latest margin is 20% and the mean is 10%, halfway is 15%.
Against latest, a later 20% gives halfway a five-point disadvantage and
a later 15% gives it a five-point advantage. No outcome can move the
error difference outside those limits because the two forecasts are five
points apart. Add and subtract each missing pair's distance from the
sum of observed advantages, then divide by **all** starts.

The lower bound occurs at the baseline and the upper at the midpoint.
These extrema apply separately. A missing result equal to latest hurts
halfway against latest but helps it against the mean. For any one outcome,
absolute error at the midpoint cannot exceed the average of the two
endpoint errors. The two adverse bounds therefore cannot be interpreted
as one scenario where both alternatives win together.

## Reproduction and scope

From the repository root run `python3 -m unittest discover -s docs/evidence/FINDING-445`
and `python3 docs/evidence/FINDING-445/bounds.py`. The [calculation](../evidence/FINDING-445/bounds.py)
checks the compressed archive digest before reading the 2009–2025 values,
then checks the published denominators. No company or missing value is
replaced. Five consecutive margins and a latest margin in [2%, 40%) are
required at the start.

These are hypothetical bounds, not confidence intervals. Missing margins
can reflect changes in eligibility or a business that no longer exists.
The archive uses retrospective screens, rounded values and overlapping
histories. There is no untouched sample, price, trading cost, new strategy
trial or demonstrated alpha. No forward evaluation or shortlist changes.
A future independent study should preserve reasons for missing outcomes
so confirmed reporting gaps can be distinguished from company exits.
