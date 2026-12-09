# FINDING-376: the gate's bar is the price of SEARCHING, not a property of the gate — the same 0.284 Sharpe passes at N=1 and fails at N=3672

- **Status:** Open — arithmetic decisive; proposes a concrete, testable path
- **Date:** 2026-12-09
- **Discovered by:** Interactive session, as the constructive successor to FINDING-375 (which said
  what to stop doing; this says what to do instead)
- **Adds no trial.** Arithmetic on this repo's own gate functions (`minbtl_years`,
  `deflated_sharpe`, `expected_max_sharpe`, `expected_max_sharpe_under_null`) at varying trial
  counts. No pool read, no cohort touched, no vendor call.
- **Relates to:** FINDING-375 (the ~8x gap), FINDING-374 (ADR-448's power), ADR-043/292 (frontier),
  ADR-046/ADR-104 (lifetime-trial denominator), ADR-018 (deflation bar), ADR-442/448 (the
  pre-registration machinery this finding wants to point at strategy selection)

## The measurement

FINDING-375 framed the problem as "the gate demands ~1.82 Sharpe and real premia are ~0.28."
That framing was incomplete in an important way. The bar is **not a fixed property of the gate** —
it is a function of how many hypotheses were tried. Evaluated directly against this repo's own
gate code, at the real premium's Sharpe of 0.284:

| Hypotheses tried (N) | MinTRL required | DSR (disp. 0.3) | ADR-018 deflation bar | Verdict |
|---|---|---|---|---|
| **1** (pre-registered) | **0.0 y** | **+0.284** | 0.000 | **passes** |
| 2 | 17.2 y | +0.128 | 0.217 | marginal |
| 10 | 57.1 y | −0.188 | 0.395 | fails |
| 34 (one catalog pass) | 87.4 y | −0.353 | 0.515 | fails |
| **3,672** (the live denominator) | **203.5 y** | **−0.799** | 0.659 | **fails badly** |

**The identical effect passes cleanly at N=1 and fails catastrophically at N=3,672.** The project
has been paying a selection haircut of roughly 1.08 Sharpe (at dispersion 0.3) for the privilege
of searching, while hunting effects worth 0.28. That is the whole story of "nothing graduates."

MinTRL is `2·ln(N)/SR²`, so at N=1 it is exactly zero — the formula charges nothing when nothing
was selected. Likewise `expected_max_sharpe(1, ·) = 0`: there is no max-of-N to correct for.

## What this changes

FINDING-375 implied the goal might be unreachable in this asset class. **It isn't — the search
procedure, not the premium, is what makes it unreachable.** A pre-registered single hypothesis
faces a radically lower bar, and a 0.284-Sharpe effect clears it:

Probability a pre-registered (N=1) strategy with true SR = 0.284 shows a **positive holdout
Sharpe**, using Lo (2002)'s standard error:

| Holdout | SE(Sharpe) | P(observed > 0) |
|---|---|---|
| 4.3 y | 0.482 | 72.2% |
| **5.9 y** (today's, post-ADR-063) | **0.412** | **75.5%** |
| 10 y | 0.316 | 81.5% |
| 20 y | 0.224 | 89.8% |

So the honest path to a legitimate graduate is roughly a 3-in-4 proposition on today's holdout
length — not a 77-year wait. The 77-year figure in FINDING-375 was MinTRL's requirement **at
N=3,672**; it is not a property of the effect.

## This is NOT weakening the gate, and the distinction is the whole point

Nothing above moves a threshold, and this finding must never be cited to. `dsr_min`, `pbo_max`,
`stability_min`, `holdout_sharpe_min` and the deflation bar all stay exactly as they are. The
change is to **stop incurring a penalty that the gate charges correctly.** Searching 3,672
hypotheses genuinely does mean the best-looking result is probably luck, and the gate is right to
say so. The move is to not search.

That is also precisely how the factor literature obtains its results: quality and value are
specified from theory (Piotroski's F-score, Novy-Marx gross profitability, Fama-French book-to-
market) and then tested — not discovered by scanning thousands of parameterizations.

**The protection that disappears, stated plainly.** At N=1, MinTRL charges nothing, so it stops
providing any protection at all. The entire defense rests on the hypothesis being *genuinely*
pre-registered — specified and frozen before any outcome is observed — plus the holdout and PBO.
If a session ever "pre-registers" a rule it already knows the answer for, N=1 is a lie and the
gate has been defeated rather than satisfied. That failure mode is strictly worse than the status
quo, because it produces a confident pass instead of an honest null.

This project already has the machinery to make N=1 credible and has been using it — for power
analyses, not for strategy selection: ADR-161's single-look protocol, ADR-242's published-look
protection, ADR-442/448's sealed prospective cohorts, FINDING-374's frozen-contract-before-fetch
pattern. The gap is that `run_search` still scans the catalog and pays the full haircut, while the
pre-registration discipline sits beside it unused for this purpose.

## What this does NOT say

- **Not** that a pre-registered quality strategy will pass. It is ~75% to clear the holdout's sign
  test *if* the historical premium is real and persists, and that conditional matters: FINDING-374
  measured t = 1.67 over 107 quarters, which is suggestive, not established.
- **Not** that `beats_buy_and_hold` is handled. The gate also requires the holdout to beat holding
  the same series, and a long-short quality spread need not beat a bull-market buy-and-hold. **This
  is the binding constraint most likely to fail and it is unanalyzed here.** It deserves its own
  measurement before any pre-registration is written.
- **Not** a reason to retire the search. The search is what produced the null calibration, the
  capture measurements and every honest negative result; it is the project's instrument. The claim
  is narrower: *a graduate* will not come out of it at these effect sizes.
- **Not** an ADR. No pre-registration is written here on purpose — writing the hypothesis in the
  same session that discovered the mechanism risks specifying it toward what I already know about
  `xs_quality`'s behaviour. The next step below is deliberately structured to avoid that.

## Proposed next step (for a session that has NOT inspected the candidate's outcomes)

1. First, measure the `beats_buy_and_hold` constraint in isolation: over the available holdout,
   does a theory-specified quality-tilted long-only portfolio beat holding the same universe? This
   is a necessary condition and is cheap to establish.
2. Only if that survives, pre-register **one** rule in its own ADR — specified entirely from the
   cited literature (Piotroski F-score ≥ threshold, Novy-Marx gross profitability, standard
   book-to-market), with position sizing, rebalance cadence, costs and the exact gate reading all
   frozen before any evaluation — and run it once through the unmodified gate at N=1.
3. Record the lifetime-trial accounting explicitly: ADR-046/104 make the denominator cumulative, so
   the ADR must state why this hypothesis is N=1 rather than N+1 against the existing pool, and
   that reasoning has to survive review. **If it cannot, this entire path is invalid** and that
   is a legitimate outcome to report.
