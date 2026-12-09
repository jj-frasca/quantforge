# FINDING-375: the gate's detection bar and real factor premia are ~8x apart — this explains every "nothing graduates" result in the project

- **Status:** Open — arithmetic is decisive and reproducible; the strategic response is Joe's call
- **Date:** 2026-12-09
- **Discovered by:** Interactive session, following up the successor question FINDING-374 explicitly
  left open ("a higher-powered design would need its own ADR")
- **Adds no trial.** Pure arithmetic on numbers already published in this repo. No pool read, no
  cohort touched, no vendor call, no frozen artifact involved.
- **Relates to:** FINDING-374 (power of ADR-448's series), FINDING-350 (`xs_quality`'s MinTRL
  margin), ADR-043/292 (the detectable-edge frontier), ADR-063 (which spent the history lever),
  ADR-018 (the universe-deflation bar)

## The two numbers

**What this project's gate requires.** `ARCHITECTURE.md` §0.6.1, from ADR-043/292's frontier: at the
stated design (607 symbols, 4.3y holdout) the conditional single-bar model needs a **true
annualized Sharpe of 2.13** for 80% clearance probability. ADR-063 spent the strongest available
lever — extending history, which moves the bar as `1/sqrt(T)` versus only `sqrt(2 ln N)` in
universe size — and bought **2.13 → 1.82**.

**What the premium being hunted actually is.** FINDING-374 measured the large-cap quality/value
spread on Ken French data (POST2000 / BIG_QV, 107 quarters): mean **0.41%/quarter**, per-cohort
SD **2.89%**. That is an information ratio of 0.1419 per quarter, i.e. an **annualized Sharpe of
0.284**.

**1.82 required versus 0.284 available is a factor of ~6.4; against the pre-ADR-063 bar of 2.13 it
is ~7.5.** The gate is calibrated roughly an order of magnitude above the effect it is being asked
to find.

## What that implies, arithmetically

Required quarters of a single-cohort series to detect δ = 0.41%/quarter one-sided at α = 0.05
(computed from FINDING-374's own σ, not re-estimated):

| Power | σ = 2.89% (cohort, incl. selection noise) | σ = 2.56% (series) |
|---|---|---|
| 50% | 134 q (**33.6 yr**) | 105 q (26.4 yr) |
| 80% | 307 q (**76.8 yr**) | 241 q (60.3 yr) |
| 90% | 426 q (106.4 yr) | 334 q (83.5 yr) |

At ADR-448's **registered n = 8 quarters**, the 80%-power minimum detectable effect is
**2.54%/quarter — about 6x the actual historical premium.** This independently reproduces
FINDING-374's 8.5% power figure from the opposite direction and confirms it was not an artifact of
the bootstrap.

**No feasible prospective horizon fixes this.** Not a design flaw to be engineered around: at a
Sharpe of 0.284, roughly three decades buys only coin-flip power. This is the same `1/sqrt(T)`
arithmetic ADR-043 already documented, applied to a realistic effect size instead of a hypothetical
one.

## Why this is the unifying explanation, not a new problem

Every major negative result in this project's history is the same fact viewed from a different
angle, and they stop looking like separate mysteries once the two numbers above are placed side by
side:

- **Type-I error 0/200 on both nulls, 0 of 41 graduates clearing the ADR-018 bar.** Expected. A gate
  tuned to ~1.8–2.1 Sharpe will reject essentially everything, correctly, including real effects.
- **`xs_quality` wins selection 14 of 15 times and still fails MinTRL by 32–61 years**
  (FINDING-350). That gap is not a near-miss to be closed by more history — it *is* the 77-year
  figure above, arrived at independently through `minbtl_years`.
- **ADR-094:** truncating history did not move the drift-controlled excess. Consistent — the
  binding constraint was never window length at this effect size.
- **ADR-070's walk-forward selection rule failed its criterion; ADR-056/058's added strategy moved
  capture ≤0.7pp.** Both are attempts to improve estimation inside a regime where the signal is
  ~8x below the detection threshold. Neither could have succeeded.

The research apparatus has been working correctly the entire time. **The gate is not broken and
the factor literature is not wrong — they are simply calibrated to different orders of magnitude,
and nothing in the pipeline previously stated that in one place.**

## What this does NOT say

- **Not** that quality/value has no premium. FINDING-374's series has t = 1.67 over 107 quarters;
  the point estimate is positive and of the size the literature reports. The claim is strictly
  about *detectability under this gate*, never about the economics.
- **Not** that the gate should be weakened. The 2.13/1.82 bar is what makes this project's
  "nothing graduated" statements trustworthy, and charter §4 forbids moving a threshold to obtain a
  preferred result. **This finding must never be cited as justification for lowering DSR, PBO,
  MinTRL, or the deflation bar** — that would convert an honest null into a manufactured pass and
  destroy the one thing of value here.
- **Not** a claim that ADR-448 should stop. Its test, n and cadence were registered before any
  cohort existed; changing them now is a post-registration protocol change. FINDING-374 already
  fixed how its result must be *worded* (a FAIL reads "not informative", never "premium absent").
- **Not** a complete power analysis of the composite pipeline. ADR-043 is explicit that its
  frontier is a conditional single-bar model and does not certify pipeline power. The ~8x
  comparison is an order-of-magnitude statement, not a precise one.

## The decision this surfaces (Joe's, not an agent's)

The project's stated objective is to beat index funds with enough confidence to justify real
money. The arithmetic above says those two requirements are in tension in liquid US large-cap
equities on a daily-bar horizon, because:

1. Durable, replicated factor premia in that space run ~0.2–0.5 annualized Sharpe.
2. A gate strong enough to make "we found something" trustworthy demands ~1.8–2.1.
3. Closing that gap by waiting requires decades; closing it by weakening the gate forfeits the
   trustworthiness that was the point.

Four honest responses exist, and three of them are strategic choices only Joe can make:

- **(a) Accept decades-long confirmation.** Internally consistent, matches how real factor
  investing actually works, and incompatible with a near-term decision about real money.
- **(b) Change the opportunity set** to where Sharpes are structurally higher — shorter horizons,
  less liquid names, or microstructure. Each is explicitly out of scope today (ADR-001 rules out
  WebSockets and order-book/HFT microstructure), so this is a scope decision, not a research task.
- **(c) Reframe the deliverable**: use the apparatus as an honest *risk and overfitting* assessor
  over a passive or factor-tilted core, rather than an alpha-discovery engine. This is the option
  most consistent with what the project has actually proven it is excellent at.
- **(d) Weaken the gate.** Available, and **explicitly rejected here** for the reasons above.

An agent should not pick among (a)–(c). What an agent *can* stop doing is spending sessions on
estimation improvements inside a regime where the arithmetic says they cannot pay off — which is
the concrete process change this finding recommends.

## Reproduction

```
delta=0.0041  sigma=0.0289  z_a=1.6449  z_b=0.8416   # one-sided alpha .05, power .80
n = ((z_a + z_b) * sigma / delta)**2                  # -> 307 quarters
MDE(n=8) = (z_a + z_b) * sigma / sqrt(8)              # -> 0.0254 per quarter
sharpe_annual = (delta / sigma) * sqrt(4)             # -> 0.284
```

All inputs are FINDING-374's published table; the bar figures are `ARCHITECTURE.md` §0.6.1.
