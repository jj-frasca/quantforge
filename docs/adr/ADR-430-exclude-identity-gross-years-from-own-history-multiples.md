# ADR-430: Exclude identity-gross years from own-history valuation multiples

- **Status:** Accepted; implemented in `a95535aaa`, deployed in `eed74f2f6` (pre-implementation review APPROVE WITH CHANGES, applied)
- **Date:** 2026-12-07
- **Deciders:** Autonomous session 370 under standing autonomy
- **Evidence:** FINDING-359 (pre-registered; 6.64% of 2002 evaluable issuer-years are gross)
- **Related:** ADR-022 (own-history multiples), ADR-428/429 (price basis), FINDING-322

## Context

`compute_multiples` ranks the current P/E and P/S against the company's own history of
`price / eps` and `price × shares_diluted / revenue`. EPS and diluted shares come from separate
EDGAR selections, and nothing checks them against each other. FINDING-359 measured
`ρ = eps × shares_diluted / net_income` on 400 fresh pool names. 133 of 2002 evaluable years
(6.64%, 72 issuers) are **gross**: `ρ ≤ 0`, or `|ln ρ| > ln 2` even after allowing for EPS cent
rounding. The reading is exploratory. The main sources appear to be:
- shares tagged in thousands or millions (ρ ≈ 10⁻³ or 10⁻⁶), which inflates or deflates P/S
  by 10³–10⁶;
- sub-annual EPS selected as annual (ρ ≈ 0.25), which inflates P/E about 4×;
- sign disagreements.

One such year in the history moves the percentile rank. If the year is the latest one, it
sets the current ratio itself and puts it at an extreme percentile. 19 of the 72 gross issuers
have a gross latest year.

The identity cannot tell which operand is wrong. Per-operand attribution, such as comparing
shares with the issuer's own median, fails for issuers with no consistent year (29 of 103
magnitude years) and would be a heuristic layered on a heuristic.

## Decision

In `app/research/valuation/multiples.py` (not hash-pinned), add a pure predicate
`identity_gross(year: AnnualFundamentals) -> bool` that applies FINDING-359's frozen classifier
exactly.

1. A year is **checkable** when `eps`, `shares_diluted` and `net_income` are all present,
   finite and nonzero, and `|net_income| ≥ 1,000,000`. A year that is not checkable is never
   gross; it is used exactly as today. Finiteness validation (`_finite_operand`/`_ranked`)
   still runs on **every** year before the gross filter, so dropping a year never hides a
   ValueError that the current code would raise. Revenue is not an operand of the predicate,
   and non-positive revenue keeps its current path.
2. A checkable year is **gross** when its ratio is gross at the reported `eps` **and** at both
   `eps ± 0.005`. A ratio is gross if `ρ ≤ 0`, if ρ is non-finite (overflow), or if
   `|ln ρ| > ln 2`. `log` is taken only when `ρ > 0`. Negative EPS with positive NI falls in the
   sign class. It was already excluded from P/E; it now also drops the year from P/S.
3. A gross year is dropped from **both** the P/E and the P/S history, because the operand is
   unattributable.
4. If the **latest** year (`history.years[-1]`, not "latest checkable year") is gross,
   `pe_ratio` and `ps_ratio` are both None and a flag records the reason. No current multiple is
   computed from an inconsistent filing. This extends the pre-stated rule, which named only the
   histories. The justification is a priori: an unattributable operand cannot set a current
   multiple. FINDING-359's counts play no part in it.
5. For the same reason, `score_valuation` drops the DCF margin of safety when the latest year is
   gross: `intrinsic_value_per_share` and `margin_of_safety` are None, and a flag is added. The
   DCF divides by `latest.shares_diluted`, so shares tagged in thousands inflate intrinsic value
   per share about 10³×. Margin of safety would then clip to 1.0, and suppressing only the
   multiples would push the worst filings to the **top** of the value ranking. With all three
   components gone, the score is None and the existing "cannot score" path applies.
6. Thresholds are FINDING-359's frozen values (`ln 2`, half a cent, $1M). They are not tuned
   on the finding's data.

The sign class is not exempted. Some sign disagreements are legitimate (preferred dividends,
two-class EPS), but ENTX's four ρ ≈ −1.00 years show that the class also holds real errors.
Dropping a legitimate year only shortens the history, which the existing
"insufficient history" path already handles.

## Consequences

- **Positive:** A mis-scaled or sub-annual year can no longer set or distort an own-history
  percentile. The guard is operand-agnostic and needs no new data.
- **Negative:** Histories get shorter. Some issuers fall below two points and lose a percentile,
  so the value score falls back to its existing no-percentile path. Legitimate sign-class
  years are lost. Years at the `ln 2` boundary (UTI 2022, VC 2019) are kept even though they
  are probably the same defect as their neighbours. Years that are not checkable, mostly those
  missing net income, get no protection.
- **Component mix:** issuers with a gross year in their history are scored on fewer or
  different components than clean filers. Coverage drops: more scores become None. Downstream,
  `fundamental_sweep.py` and the pool's `combined_score` see more None percentiles and scores.
  Checked at implementation: nothing treats None as 0.
  - `FundamentalRecord` (`record.py`) validates that `combined_score` is None unless both
    scores exist.
  - The lab value filter treats a None score as unscored (`keep_unscored`), not as 0.
- **Not addressed:** the parser-level scale defect in `_annual_facts`, which needs its own
  pre-registered work; DCF's use of mis-scaled shares when only a *non-latest* year is gross
  (the DCF reads only the latest year); and
  non-common tickers (GOODO, BCGWW, …) whose facts belong to the issuer, which is a pool
  eligibility question.
- **Deployment:** after merge, dispatch the sweep and record the effect here: the number of
  changed value scores, the number of percentiles lost, and the top-quintile overlap.
  The ADR-418 sealed cohort is unaffected, because `multiples.py` is not in `POLICY_PATHS`.

## Review

Pre-implementation research review: APPROVE WITH CHANGES. Applied:
- Decision 4 is labelled as an a-priori extension.
- The DCF margin-of-safety hazard becomes Decision 5. The reviewer's option (a) was taken.
- Finiteness ordering, non-finite ρ, the sign-class P/S effect and the definition of "latest".
- Component-mix, coverage and None-handling consequences, plus the extra deployment metrics.

Implementation review: APPROVE. The classifier matches FINDING-359's `classify()`.
Finiteness checks still run first. One fixture in `test_valuation_numeric_evidence.py` changed:
its net income is now None. That keeps its DCF-overflow refusal tests on their original path,
and the assertions are unchanged.

## Observed after deployment

Sweep run 47783075382 produced pool commit `eed74f2f6`. It is compared with pool `72652219b`
on the 4268 names whose fiscal year is unchanged. No `quality_score` changed between the two
pools, so there was no data drift: every value change below comes from ADR-430.

| | Value |
|---|---:|
| Value scores changed | 464 (133 up, 197 down, 134 to None) |
| Of which have a gross latest year (flagged) | 125 of 141 flagged; 16 were already unscored |
| Of which changed only through history-year drops | 339 |
| Scored names | 3239 → 3105 |
| Gross-latest names still scored | 0 |
| Combined-score top quintile | 647 → 621; overlap 609 |
| Gross-latest names in the old top quintile | 31 |

31 names with a gross latest filing had been in the top value×quality quintile; they are now
unscored. Examples that left the top quintile include DDT, from FINDING-359's scale cluster. Of
the 134 names that lost a score, 9 had no gross latest year. Their filtered history fell below
two points, and they had no DCF component.

## Alternatives considered

- **Repair the operand** (rescale shares by 10³, annualize EPS): rejected. It needs attribution
  that the identity cannot give, and it would fabricate values.
- **Drop only from the multiple whose operand looks wrong:** rejected for the same
  attribution reason.
- **Do nothing:** rejected by FINDING-359's pre-stated decision rule (6.64% ≥ 2%).
- **Exempt the sign class:** rejected because of ENTX.
