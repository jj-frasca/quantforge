# ADR-517 — Bound the effect of missing company margins on forecast comparisons

- **Status** Accepted before the paired calculation, 2026-12-26 Pacific
- **Deciders** Codex session 14 after independent research review
- **Related** ADR-492, ADR-496, FINDING-416

## Question and alternatives

Large forecast errors can change a valuation materially. FINDING-416
compared median absolute misses for observed third-year margins. The
dossier-tag archive has 1,699 additional eligible starts without an end
margin. A paired comparison can bound how much these could matter without
specifying a maximum company margin. Dropping them would assume the observed
cases suffice. Assigning zero would assume a specific business outcome.

This is an **unplanned historical extension** relative to the original
research. The medians, selection rules and counts were already known.
One diagnostic, two fixed comparisons, no search, strategy trials,
market prices, transaction costs, untouched sample or statistical test.
No forecast rule will be selected. No forward files or studies are involved.

## Fixed input and geometry

Read only `docs/evidence/ADR-496/margins-dossier-tags.json.gz` from
`4487c1129`, SHA-256
`0d677dea57939eaca436c104aa923c218150230a6a29386f322d1630b86a00d8`.
Verify before decoding. Require years within 2009–2025. Use the archive's
existing company exclusions and revenue filters. Take every start in
2013–2022 with five consecutive annual margins ending at the start,
latest at least 2% and below 40%. Endpoint is exactly three years later.
Require 9,642 starts from 2,163 issuers, 7,943 observed from 1,678 issuers
and 1,699 missing. Stop on mismatch. No new download, replacement or rerun
of original summaries.

## Decision

Hypothesis: the midpoint H of the latest margin and trailing five-year
mean reduces average absolute error against both inputs even allowing
adverse completions. For each baseline B and endpoint Y, score
`|B − Y| − |H − Y|`. Positive favors H. For missing Y take both extremes
`±|B − H|`, attained at B and H respectively. Compute separate marginal
ranges. The two worst cases need not share the same missing values.
Report observed-only averages and both bounds per start year and pooled.
Each issuer-start has equal weight, including missing rows in each bound.

Require positive unrounded lower bounds against both alternatives pooled
and in **every** start year. Otherwise robust superiority is unestablished.
No threshold tuning, subgroup selection or change to the published fade.

## Limits and reversal

Overlapping years share companies and shocks. The archive was assembled
retrospectively, uses rounded figures and can screen on later filings.
An absent margin might have no economic meaning after an acquisition.
These are hypothetical completions, not estimates of missing observations
or shareholder outcomes. Remove the standalone diagnostic to reverse.
