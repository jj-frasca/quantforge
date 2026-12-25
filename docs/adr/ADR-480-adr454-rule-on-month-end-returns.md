# ADR-480: ADR-454's rule on month-end total returns from fund filings (successor pre-registration)

- **Status:** Proposed. **Not frozen and not runnable.** Blind research-expert pre-review (session
  417): APPROVE WITH CHANGES. All 10 required changes and 3 of the 4 optional ones are applied. The
  outside reviewer's review is still needed before the freeze. Nothing is run by this ADR.
- **Amended before the freeze (2026-12-23, session 442), pending the same outside review:** the primary
  test (§2.12), the undefined-test verdict (§2.13) and the cost wording (§2.8). The reasons are
  FINDING-399 to FINDING-404, which used synthetic data and arithmetic only.
- **Date:** 2026-12-18
- **Deciders:** Autonomous Claude session 417 under standing autonomy
- **Related:** ADR-454 (frozen, unrun; never edited), ADR-455 to ADR-460 and ADR-466/467 (its inputs),
  ADR-474 to ADR-479 (the free month-end return route)

## Author blindness (stated first)

The author (session #417) has not opened FINDING-375 to 378, `docs/evidence/FINDING-37[4-8]/`,
ADR-452's document, `.claude/STEP2_SEALED_CONTEXT.md`, the Codex handoff or ledger, or `docs/findings/`.
No gross-profitability score, rank or portfolio return has been computed or seen by the author or, as
far as the record shows, by anyone.

What the author has seen, disclosed so a reviewer can judge it:
- every price input, because the author built ADR-474 to ADR-479. That includes single monthly returns
  of named classes (Apple, Abbott, Sara Lee and Coventry in ADR-479's spot checks, and the outliers of
  its yfinance check) and the ratio of each acquired class's ending value to its last mark (median about
  1.00). The author saw that ratio before choosing the last-mark fallback in §2.5. The ratio is not
  linked to GP, but it bears on how much the fallback costs;
- no figure that combines returns with any fundamental.

## Context

ADR-454 fixed one rule before its input existed: Novy-Marx's GP/A, long-only top quintile, equal
weight, against the equal-weight scorable universe of S&P 500 ex-financials, with a one-sided HAC t-test
on monthly active returns. Its input requirement 3 asks for **daily** adjusted closes for every member,
including departed ones. No free source of daily departed-name prices was found
(`source-audit-departed-prices.md`), and the outside reviewer's acceptance checklist for a paid one
(identity, uninterrupted session path, terminal adjustment, usage rights) has not been met.

ADR-474 to ADR-479 built a different, free route: one admitted month-end price per class from fund
holdings filings, with splits, separations, dividends and ending values from SEC filings, assembled
into monthly gross returns with every gap flagged. That route has no daily path, no traded volume and
no session record. ADR-454 cannot run on it as written, and ADR-454 is never edited. This ADR states
the same rule on that input, and changes only what the input forces.

## Decision

### 1. Unchanged from ADR-454 and its implementation record

The signal (GP/A from the as-first-filed 10-K), the exclusions (SIC 6000–6999, non-positive assets),
the June formation, the five-session filing lag, the 18-month fiscal-year limit, ties, the top
quintile (`k = max(1, int(0.2 · n_valid))`), equal weight, the benchmark as the scorable eligible set
(implementation choice 5), membership and CIKs (ADR-455 to ADR-459, ADR-466), share-class keys
(ADR-467), costs (10 bp per unit of one-way turnover; 25 and 50 bp as description only), H₀ (E[a] ≤ 0
on raw active return), the size calibration grid, its 0.06 limit and seed 454, α = 0.05, the Bonferroni
line for three candidates, the verdict classes (§2.13 adds one), and the reported quantities. The test
itself changes (§2.12).

### 2. Forced changes

1. **Returns.** Each member's return in month m is its ADR-479 gross step whose `by` month is m. The
   formation price is the member's June mark. There are no daily series, so a_m is the difference of
   the two legs' monthly net returns, not of daily returns compounded within the month.
2. **Account.** Equal weight at each June formation. Within the year each holding's value moves with
   its monthly gross return (buy and hold). Costs are charged at formation and on each forced sale, as
   in implementation choice 3.
3. **Share-class choice without volume.** ADR-454 keeps the class with the larger formation-date dollar
   volume. Fund filings give no volume. *Proposed:* keep the class whose June mark more fund families
   admit; if they tie, take the first ticker alphabetically. This is a breadth-of-holding proxy chosen
   without any return. "Admit" means the number of distinct fund families that corroborate the
   class's admitted June mark in ADR-474's tables. If one class has an admitted June mark and its
   sibling has none, the marked class is kept and the issuer is not counted as unpriced. Ties go to
   the ADR-467 key that sorts first. In practice the funds that hold one class usually hold both, so
   the tie-break will usually decide.
4. **A member without an admitted June mark** cannot be bought. That includes June marks that ADR-474
   leaves `single_family` or `conflict`, not only members that stopped trading. It counts toward
   ADR-455's `unpriced_share`, whose 2 % limit is unchanged and is measured against the original
   snapshot row count. The unknown-SIC and unresolved limits are unchanged. A June price carried flat
   through a gap (§2.6) is not an admitted mark: such a member is not bought, whatever the carried
   share, because the 2 % cap limits carry inside a holding, not entry at an unobserved price.

   **Estimand scope for §2.3 and §2.4 (Dot, QF-ADR474-PRICE-QA-01).** No fund report of June 30
   holdings is public on June 30; N-PORT, N-CSR and N-Q reports are accepted up to about 60 days
   later (Vanguard's and iShares' 2025-06-30 reports: 58 and 59 days). Admission, and so which
   members can be bought and which sibling class is kept, uses that later corroboration. The result is
   therefore an estimate for **the June rosters and classes that fund families later corroborated**,
   not for a roster a trader could have fixed on the formation date, in addition to the
   non-executable valuation of §2.11. Counted on the committed tables before the freeze (no return,
   rank or fundamental read; implementation record, "Later-corroboration exposure"): 3
   member-formations are excluded for lack of an admitted June mark (2015 TEG and QEP, 2020 TMUS);
   in 2 a sibling class is kept because the other has none (Under Armour 2017 and 2018); in 9 the
   family count picks the class, and in all 9 it picks the class the alphabetical tie-break would
   also pick on these tables (not a claim about what a June-only rule would have chosen); 187 of
   the 7,497 issuer-formations with an admitted class (7,500 screened; about 4 % a year in
   2011–2019, 1 in 2020–2025) keep a class resting on exactly two families, so one fewer later
   report would have excluded them. The census reads no filing acceptance timestamp: the 58/59-day
   examples show that late corroboration happens, not how late each mark's reports were. A roster rule that uses
   only information public at formation would be a different study and needs its own
   pre-registration; this ADR does not substitute one.
5. **A class whose marks stop before the end of the holding year.**
   - (a) **Ending inside the year.** An ADR-478 entry for an acquisition, with an effective date in the
     holding year, valued (`valued` or `lower bound`) in a month inside the year. The ending step is the
     member's return for that month. Its proceeds are reinvested pro rata at that month-end and
     charged as a forced sale.
   - (b) **Ending without a usable value.** An ADR-478 acquisition with an effective date in the
     holding year, whose value is pending, unpriced, or valued only after the year's last month (like
     Coca-Cola Enterprises in July 2016). The member is held through its last mark. In the next month
     it earns zero, as ADR-454's fallback does for a delisting without a vendor return; its value is
     then reinvested pro rata at that month-end, the sale is charged as forced, and the member is
     listed in `last_close_fallbacks`. That zero month counts as carried under §2.6. No price, target
     or sale at or before the last mark depends on the later ending (Dot's paired-world rule,
     QF-ADR474-PRICE-QA-01): a member whose last mark is a June formation close is formed like any
     other and sold in July. FINDING-389 found that an earlier draft's "sold at the last mark" could
     not be met without that look-ahead.
   - (c) **No ending.** A class that kept trading (ADR-478 pending reasons for QEP, Under Armour
     class C and Yahoo/Altaba), or that has no ADR-478 entry, and has no closing June mark. Its missing
     price is not evidence of an ending (ADR-460). If such a member is held in either leg, the verdict
     is `NOT_RUN_INPUT`. A presence check on the pinned FSDS, with no value read, finds that under the
     pinned parser QEP's FY2013 and Yahoo's FY2015 10-Ks yield no admissible gross-profit tag and no
     admissible aggregate revenue and cost-of-revenue pair. Both issuers report disaggregated cost
     lines, which the parser does not recombine. Both are therefore unscorable at the 2014 and 2016 formations, outside both legs, and the
     rule is not expected to bind. It stays in force as a sentinel. Under Armour class C's missing
     2018 June lies inside a gap that §2.6 carries, and it is never bought without an admitted June
     mark (§2.4).
   - (d) **Failed banks.** SVB is excluded as a financial (SIC 6022). Signature and First Republic leave
     through unknown SIC (ADR-466). This is a sentinel, not an assumption: if any of the three is held
     in either leg, the verdict is `NOT_RUN_INPUT`.
6. **A step that spans several months** (`gap`) inside a holding year. The member is carried at its last
   mark through the missing months (zero return), and the whole step is booked in its `by` month. Each
   year's compounded return is kept, and no path is invented. ADR-454's daily account refuses any
   unexplained missing close, but with 498 gap steps that rule would refuse the run, so some tolerance
   is forced. The tolerance is capped:
   - **Carried member-months** = months spanned − 1, for each gap step and each multi-month ending
     step (flag `ending after effective month`) inside the year.
   - **Denominator:** held member-months in the July-to-June holding year, counted for each leg
     separately.
   - **Cap:** above 2 % in either leg in any holding year, the verdict is `NOT_RUN_INPUT`.
   - A gap step whose `by` month falls after the holding year's June is not a gap inside the year. The
     member's marks stop inside the year, so §2.5 decides.
7. **Every other ADR-479 flag and status**, counted per formation:
   - `large move`: the two-family marks stand. These steps are never reviewed or corrected after the
     freeze.
   - `split unconfirmed`: no split is applied, as ADR-475 rules.
   - `dividend under review`: no dividend.
   - `ending lower bound`: the contingent right is valued at zero.
   - `ending unpriced`: §2.5(b).
   - `separation unpriced`, or any held step that is not an ending and has no computed return:
     `NOT_RUN_INPUT`.
8. **Costs, months and annualisation.**
   - The charge is 10 bp of the leg's **wealth at the start of the month** per unit of one-way turnover,
     with turnover measured in closing weights: net = r − cT. It is ADR-454's additive convention, not
     a fee on the dollars traded at the close. For a full switch after a ±10 % month the two differ by
     about ±2 bp of opening wealth (FINDING-403). Both legs use the same convention, but the
     difference does not cancel when their turnover or returns differ.
   - The rebalancing cost at formation F is deducted from the month that ends at F (June). The first
     formation's cost falls in June 2011, outside the window, as in ADR-454's implementation choices
     3 and 8. The 2026-06 formation is not traded and costs nothing.
   - M is fixed at 180 by the calendar. A month without a computable a_m makes the verdict
     `NOT_RUN_INPUT`. Such a month is never dropped.
   - Annualisation: the mean × 12; tracking error and Sharpe × √12.
   - The gate conditions use the monthly net series. The holdout tail is
     `split_panel_holdout(panel, holdout_fraction=0.2, min_holdout_bars=12, min_search_bars=12)` on the monthly panel (one row per month), about the
     last 36 months.
9. **DataQualityEngine.** ADR-454's input requirement 4 runs the engine on daily OHLCV bars, and there
   are none here. ADR-474's two-family admission and ADR-475 to ADR-479's statuses and flags take its
   place. The principle of requirement 4 still holds: every flag is reported, and no row is dropped
   unless this ADR says so.
10. **Input freeze.** The freeze commit pins the SHA-256 of all of these:
    - ADR-474's marks and aliases;
    - ADR-475's, ADR-476's and ADR-477's tables;
    - ADR-478's `terminals.json`, with its pending list as it stands, and `values.json`;
    - ADR-479's return files;
    - the commit that built them.

    The runner refuses on any mismatch. A data correction after the freeze needs a new ADR, and the
    frozen run stays the primary result.
    **Provenance (Dot, QF-ADR474-PRICE-QA-01).** The operator passes the accepted freeze commit on
    the command line; it is never read from the commit it identifies. Before the claim or any input
    read, the launcher refuses unless HEAD is that commit and it is on `origin/master`, the checkout
    is clean (untracked files included), `pins.json` is committed in it, the recorded building
    commit is its ancestor with every pinned input byte-identical, the running code is imported
    from that checkout, and the installed packages match its `uv.lock` (`uv sync --locked --check`). The receipt records the freeze commit, its tree, the `pins.json` blob and
    the building commit. ADR-479's own outside review must be finished before the
    freeze.
11. **Execution.** A June mark is a filed month-end valuation, not a fill. The result is retrospective
    only and makes no claim that the trades could have been made at those prices (the outside
    reviewer's acceptance gate 5).
12. **Primary test.** ADR-454 §6 has two branches, and neither holds its size at 180 months. The HAC
    t-test's worst size is 0.0778 against the 0.06 limit. The bootstrap passes the registered check at
    seed 454 but at only 14 of 40 other seeds, and a full double loop on the seed-454 series gives
    0.0652 (FINDING-400). One published test replaces both:
    - **Statistic:** the same Newey-West t (Bartlett kernel) with lag ⌈1.3·√M⌉ − 1, which is 17 at
      M = 180 (Lazarus, Lewis, Stock & Watson 2018).
    - **Reference:** the distribution of that t on Gaussian white noise of length M, from 400,000 draws
      with seed 454. Both tails are pooled, because the distribution is symmetric. With B draws and
      c = #{|t*| ≥ |t|}, p = (1 + c) / (2(1 + B)) for t ≥ 0, and one minus that for t < 0.
    - **Upper bound:** 12 × (mean + q·SE), where q is the 5 % critical value of the same reference
      (about 1.84). The reference is symmetric, so FINDING-399's question about which tail to use does
      not arise.
    - **Size check before the data are read:** ADR-454's six cells and 0.06 limit, with 100,000
      replicates a cell instead of 10,000, so that seed noise is about 0.0007 a cell, not 0.002. If any
      cell exceeds 0.06, the verdict is `NOT_RUN_SIZE`. There is no second branch.
      The launcher makes this decision itself, after the pins, the archive copies and the exclusive
      claim, from the pinned calendar and synthetic draws only. It saves the decision in the receipt
      before the first financial reader runs. If the check refuses, no filing, membership, return or
      price table is parsed, and the attempt is spent (FINDING-404). This run-time decision is the
      binding one. The advance measurement below is evidence for review and decides nothing.
    - **Measured:** the worst cell is 0.0563 at seed 454 and 0.0550 to 0.0572 at five other seeds
      (`docs/evidence/ADR-480/fixed_b_size_check.json`).
    - **Known weakness, outside the acceptance grid:** negative skew raises the false-positive rate. At
      innovation skewness −1 the worst size is 0.063, and at −2 it is 0.073. Positive skew makes the
      upper bound too low: its 5 % miss rate reaches 0.064 at +1 and 0.074 at +2 (FINDING-401). The
      sample skewness of a_m is therefore reported beside p, and any verdict quotes it.
13. **`UNDEFINED_TEST`.** ADR-454 §9 calls its verdict classes exhaustive, but none covers active
    returns with no variation, where the t statistic does not exist. If the range of a_m is at most
    10⁻¹², the verdict is `UNDEFINED_TEST`. The account summaries are reported. There is no p-value,
    no bound and no claim about the effect, and the attempt is spent and never retried. The Bartlett
    variance is positive for any series that varies, so this is the only case.

### 3. Window and power

Monthly legs change the meaning of three things. Drawdown is measured at month-ends only. ADR-477's
even dividend spread and §2.6's lump booking add autocorrelation to a_m. The size calibration covers
AR(1) up to φ = 0.4.

Formations run from 2011-06 to 2025-06, and returns from 2011-07 to 2026-06, so M = 180 months. ADR-474
has no price after 2026-06-30. With ADR-454's assumed tracking error of 4–8 % a year, the 80 %-power
detectable effect is about 2.6–5.1 % a year. That is still several times the roughly 1 % that ADR-454
§10 expects, so the likely honest outcome is `NULL` with an upper bound. At a 1 % premium even a test
that knew the true volatility would detect it only 12–25 % of the time (FINDING-402), so a `NULL` says
little about whether a premium of that size exists. The fixed-b test's mean power at 2.49 standard
errors is 0.786 (FINDING-401), so its own detectable effect is slightly larger than the range above.

### 4. Trial count

N = 1. A trial count prices configurations that were evaluated, and ADR-454 never has been. Changing
the input or its frequency changes the measurement, not the hypothesis or the selection rule. The
replacement test (§2.12) was chosen on synthetic series, by a rule written before that run, so it adds
no trial either. All this holds only if ADR-454 is closed first. **The freeze commit records ADR-454 as
`NOT_RUN_INPUT`** (no daily departed-name prices) in its implementation record, before the run. A later run of ADR-454 would not
be blind. It would be reported only as a robustness check that cannot upgrade this verdict, and counted
with this one at N = 2 with the Bonferroni line.

### 5. Sentinels before the freeze (no return read)

- **Nicor and AGL (GAS, 2011):** two class keys, no splice. Nicor's ending is cash plus AGL shares,
  valued from fund rows in 2011-12.
- **Forest Laboratories (2014):** the June 2014 mark is a June price. The July 2014 ending ($26.04 plus
  0.3306 Actavis) is booked in July, inside the 2014–15 holding year.
- **Coca-Cola Enterprises (2016):** the July 2016 value cannot close the 2015–16 year. The class falls
  back to its last mark under §2.5(b).
- **Coventry (2013):** the May 2013 ending ($27.30 plus 0.3885 Aetna) falls inside the 2012–13 year,
  under §2.5(a).
- **A still-trading pending class (QEP, Under Armour class C or Yahoo):** if held in either leg without
  a reviewed June price, the run refuses under §2.5(c).

## What this ADR does NOT do

- It runs nothing and freezes nothing. The freeze comes after the review, in its own commit, with this
  ADR's SHA-256 and an implementation record, as ADR-454 required.
- It does not edit ADR-454 or relax any of its thresholds.
- It does not authorise a paper or live position on any result.

## Alternatives considered

- **Wait for a daily departed-name source.** None is free. The paid candidates fail the outside
  reviewer's rights and identity checks. Waiting leaves the question unanswered indefinitely.
- **Run ADR-454 on survivors only.** ADR-454 §3 forbids it, rightly.
- **Equal-weighted cosine test (12 terms, Student-t(12)).** It has a lower worst size on the registered
  grid (0.052) and still meets 0.06 at skewness −1, with slightly less power (0.770 against 0.786).
  FINDING-401's contract said to recommend the more powerful of the tests that hold their size, so
  this draft follows it. A reviewer who wants skewed cells in the acceptance grid should choose this
  one: Newey-West would fail at skewness −1.
- **Keep ADR-454's bootstrap with a corrected bound.** Its size check depends on the seed (§2.12).
- **Raise the 0.06 limit.** That would weaken a gate to let a test through.
- **Daily returns interpolated from month-end marks.** That would invent the path. Monthly is what the
  input supports, and ADR-454's own statistic is monthly.

## Consequences

- The rule gets a real test, on free and checkable inputs, with every substitution stated before any
  outcome.
- The monthly account cannot see intra-month exits or costs exactly. The gaps, fallbacks and flags are
  counted, so a reader can judge how much of the window they touch.
- Known limits:
  - The even dividend spread moves special dividends into earlier months. Because ADR-477's quarters
    are fiscal, it can move them across a June boundary.
  - Month-end drawdown understates the drawdown within a month.
  - Valuing contingent rights at zero biases endings slightly down, in both legs.
- §2.5(c) is not expected to bind: QEP and Yahoo are unscorable under the pinned parser at the
  formations that would hold them across their missing Junes (implementation record). That is the
  stated tag-coverage limit (ADR-454 implementation record, "Coverage measurement"), not a finding
  that either issuer lacked a cost of revenue.

## How to reverse

Before the freeze: mark this ADR `Withdrawn` and say why. After the run: impossible by design.
