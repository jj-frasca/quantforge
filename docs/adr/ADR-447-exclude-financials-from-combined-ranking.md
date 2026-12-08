# ADR-447: Exclude financial firms (SIC 6) from the quality and value scores

- **Status:** Accepted (pre-review APPROVE WITH CHANGES, applied); implemented `a34d9ee78`, deployed `12073aeb8`
- **Date:** 2026-12-08
- **Deciders:** Autonomous session 374 under standing autonomy
- **Trigger:** FINDING-368 and FINDING-369 (SIC-6 scope), checked against the literature prior
  the combined score is built on
- **Related:** ADR-022, ADR-029, ADR-146/161 (SIC), ADR-436/439/446 (withhold-value guards),
  ADR-418 and ADR-442 (sealed; unaffected)

## Context

ADR-029 builds `combined_score` = quality × value. The quality leg includes Novy-Marx gross
profitability and the Piotroski F-score. The value leg uses P/E, P/S and DCF margin of safety.

**The literature these legs come from defines them on non-financial firms.** Novy-Marx's
gross-profitability study (NBER w15940, published as JFE 108(1), 2013) states: "The sample …
excludes financial firms (i.e., those with a one-digit SIC code of six), though results including
financials are qualitatively identical." Checked against the paper's text in this session.
Gross profit, asset turnover, current ratio and P/S have no operating-company meaning for a bank,
an insurer or a REIT. [UNCERTAIN] Whether Piotroski (2000) screens out financials was not
verified, so this ADR does not rely on it.

**Our pool shows the predicted distortions concentrated in SIC 6:**
- FINDING-368: 114 of the 163 rows with NI/revenue > 0.5 are SIC 6, including 45 of their
  top-quintile rows.
- FINDING-369: 14 of the 19 `NARROW` revenue rows are SIC 6. Their stored revenue is the ASC 606
  slice, up to 58× smaller than the total, as for KRC and HR.
- After ADR-446, SITC (a REIT whose revenue is 6.8× too narrow) still ranks in the top 25.

FINDING-369 found that a tag-based repair is not safe even inside SIC 6: 2 of 24 rows came out
`SMALLER`. FINDING-369's contract forbids choosing a SIC-6 *tag* remedy from its splits. This ADR
is not a tag remedy.

**Honest basis and timing.** The reason is the literature: the factor's defining sample excludes
financials, and ADR-029 left out a screen the literature applies by default. The *timing* comes
from data inspection, because FINDING-367/368/369 surfaced the omission. Novy-Marx's own clause
("results including financials are qualitatively identical") rules out any claim that leaving
financials in hurts the factor's returns. The argument is **measurement validity**: gross
profitability, asset turnover, current ratio, P/S and the DCF inputs do not mean for a bank or a
REIT what they mean for an operating company. It is not an argument about expected returns.
[UNCERTAIN] Fama–French (1992) also excludes financials from its value sorts. That is cited from
memory and was not verified this session, so this ADR does not rely on it.

Size on pool `8cf0ea205`:
- 619 of 3,673 combined-scored rows are SIC 6;
- 146 of 735 in the full-pool top quintile;
- 85 of 467 combined-scored roster names;
- 0 combined-scored rows have an unknown SIC.

## Decision

`pool_guards.normalized_sic` strips the code, requires 1–4 ASCII digits and zero-pads it to 4.
Anything else is unknown. `financial_sic_scope(record)` is true when the normalized code starts
with "6".

Consolidation applies `withhold_value(records, financial_sic_scope, "financial_sic_scope",
clear_quality=True)` after the ADR-436, ADR-439 and ADR-446 guards. Flagged rows get
`value_score`, `combined_score` **and `quality_score`** set to `None`, and they are re-flagged even
when an earlier guard already withheld their value. The quality leg is cleared too, because gross
profitability (Novy-Marx) is a quality input, and `score_maps` feeds `quality_score` to
`xs_quality`. A financial left in the quality factor would contradict this ADR's own reason.
`f_score` and `gross_profitability` stay on the row as descriptive fields.

This adds one predicate to the existing registry (ADR-446 rule 3); it is not a new module.
`withhold_value` gains a keyword-only `clear_quality`, which defaults to off, so ADR-436, ADR-439
and ADR-446 are unchanged.

Unknown SIC is left alone, because no row is excluded on a guess. The guard reads only the stored
`sic_code`, which ADR-095/146 populate from EDGAR submissions.

## Alternatives considered

- **Prefer `Revenues` for SIC 6 (a scoped tag rule).** Rejected. FINDING-369 found `SMALLER` cases
  inside SIC 6, and even a correct total revenue leaves gross profitability and P/S without
  meaning for a bank.
- **A separate financials model** (P/B, ROE, a dividend leg). This is out of scope. It would need
  its own ADR, literature and tests. Excluding financials is the reversible first step.
- **Exclude only REITs (6798) and banks (60xx–61xx).** Rejected. The Novy-Marx screen is the whole
  division. Choosing sub-codes after seeing FINDING-369 would be tuning on the data.
- **Do nothing and disclose.** Rejected. 20% of the top quintile is ranked on inputs whose
  defining literature excludes them.
- **Withhold value only and keep quality** (the ADR-436/439/446 precedent). Rejected. Those guards
  target value-specific defects. Here the quality inputs themselves are out of scope, and
  `xs_quality` would keep ranking financials.

## Consequences

- **Pre-stated deployment checks** for the first sweep after this ADR:
  1. Every row whose normalized SIC starts with 6 has the flag, and no quality, value or
     combined score.
  2. No non-SIC-6 row and no unknown-SIC row carries the flag.
  3. **Same-input A/B** (the ADR-447 guard off and on over the same shards). Only flagged rows
     differ, and only in `quality_score`, `value_score`, `combined_score` and `flags`.
  4. **Equality.** Combined-scored rows lost equals the number of SIC-6 rows with non-null
     `combined_score` in the guard-off output. Quality-scored rows lost equals the number of
     SIC-6 rows with non-null `quality_score` there.

     A dry run on `8cf0ea205` changes 755 rows. Combined-scored rows go from 3,673 to 3,054,
     quality-scored from 4,208 to 3,453, and value-scored from 3,673 to 3,054. 3 rows have an
     unknown SIC.
  5. Report, not a check: the count of unknown or malformed SIC codes, and the top 25 by combined
     score.
  6. Every `POLICY_PATHS` file in `prospective_portfolio.py`, and every file in
     `docs/evidence/ADR-442/policy-manifest.json`, still matches its pinned sha256.
- **Future cohorts.** Any cohort sealed after this ADR draws from a universe without financials,
  so its benchmark (eligible equal-weight) also shrinks. A cohort protocol must state which ADR-447
  version it used. **ADR-418 and ADR-442 are unaffected.** They read frozen artifacts, and their
  selections keep the financials they sealed. Their results are read as sealed, and any
  comparison with a post-ADR-447 cohort must state the universe difference.
- **Unchanged:** the parser, `record.py`, `quality.py`, the valuation code, the merge, and every
  `POLICY_PATHS` and ADR-442-manifest file.

## Trial accounting

- ADR-447 is a **score-specification change**. It joins ADR-428 to ADR-446 as a pool correction
  chosen after inspecting scores. It changes which names can be ranked, not a parameter tuned on
  returns.
- No ADR-418 or ADR-442 return existed or was seen when it was written. The ADR-442 holding window
  opens at the 2026-12-14 close, and ADR-418's evaluation is on 2027-02-11.
- Any `xs_quality` or `xs_quality_value` hunt, or any cohort run on a pool consolidated after this
  ADR, uses a **new score vintage**. Its trials count as new trials and are never pooled with
  results from earlier vintages.

## How to reverse

Remove the `withhold_financial_sic_scope` call from `consolidate_fundamentals.py`, then delete the
predicate, `normalized_sic` and their tests. A row's scores come back when its shard re-sweeps it,
because the merge then replaces it with a freshly computed row. A carry-over row that is not
re-swept keeps its withheld values until then. The weekly sweep re-sweeps the whole roster, and to
restore everything at once, re-apply the values from the pre-deployment pool commit.

## Review

Pre-implementation review by research-expert: **APPROVE WITH CHANGES**, all applied.
1. The Context states the honest basis: the literature is the reason, and data inspection set the
   timing. It includes the "qualitatively identical" clause, and Fama–French is marked
   unverified.
2. `quality_score` is withheld too, and a test checks that `score_maps` drops flagged rows.
3. A trial-accounting section is added.
4. SIC normalization is added: strip, digits only, zero-pad, otherwise unknown.
5. Check 4 is an equality.
6. Check 5 is a report.
7. Check 6 names the pinned file sets.
8. The review's test list is implemented, including guard-order independence, re-flagging an
   already-withheld row, and consolidation order.

The tests were written before the implementation and failed at collection.

## Observed after deployment

Sweep run 48011231616 (dispatched at `a34d9ee78`) produced pool commit `12073aeb8`; the pre pool
is `8cf0ea205`. The consolidation log reads "financial SIC division 6 (ADR-447): value withheld on
755 row(s)".

1. Every SIC-6 row is fully withheld and flagged: 0 exceptions.
2. No non-SIC-6 row or unknown-SIC row carries the flag.
3. **Same-input A/B:** consolidating the run's 10 shards onto `8cf0ea205` with ADR-436, ADR-439
   and ADR-446 applied, then with ADR-447 off and on, changed 756 rows. Each change touched only
   the quality, value and combined scores and the flags, so there were 0 violations. The
   guard-on output equals the committed pool row for row, except ZSTK, which the workflow
   retired (ADR-435) and the local run did not.
4. **Equalities hold.** 620 combined scores were lost, equal to the SIC-6 combined-scored rows of
   the guard-off output. 756 quality scores were lost, equal to the SIC-6 quality-scored rows. In
   the committed pool, which excludes ZSTK:
   - combined-scored rows went from 3,673 to 3,054;
   - quality-scored rows went from 4,208 to 3,453.

   Both match the dry run exactly.
5. **Report:** 3 rows have an unknown SIC. The top 25 contain no SIC-6 name; MSB and SITC are
   gone.
6. All 24 files of the ADR-442 policy manifest match their pinned hashes. No `POLICY_PATHS` file
   has changed since the ADR-442 seal commit `9ccb80854`.
