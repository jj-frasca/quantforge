# ADR-513 — A holding with an unknown final return must not decide a result

- **Status** Accepted
- **Date** 2026-12-26
- **Deciders** Claude session #456, on Dot's review of 2026-12-26 06:35 UTC
- **Relates to** ADR-454, ADR-480, ADR-507, FINDING-434, FINDING-435
- **Corrected** 2026-12-28: the first version accepted any stated maximum. Dot showed that this could turn an open result
  into a decided one. Nothing had used it

## Context

A test on single companies loses some of them along the way, through takeovers and failures. If the
final return is unknown, two easy answers are both wrong. Leaving the company out makes results
look better when failures go missing. Counting it as a total loss makes them look worse when it was a takeover.

Small gaps matter. Take 30 equal holdings, of which 29 return 10 % and one is unknown. If that one was a
total loss, the whole returns 6.3 %. An index that returned 8 % then wins, although the 29 beat it by 2 points.

## Decision

`app/research/cross_sectional/missing_payoffs.py` gives three answers for one holding period:

1. **The range of the result.** Each missing holding may return anything from a total loss upwards, without a
   limit. The range is for the portfolio less its benchmark.
2. **Whether the result is decided.** It is only if the lowest value in the range is above the hurdle.
3. **How much may be missing.** In the example, 1.82 % of the starting money is enough to remove the lead.

A company held by both sides has the same unknown return on both, so only the difference in weight
counts. A company of which the benchmark holds more hurts most when it did well. A share has no highest return, so such a
result is never decided, unless a document caps the return, such as a fixed cash offer.

**Rule for every new study of single companies:** its plan names the hurdle, and any documented cap, in advance. If the result
is not decided, it is reported as "not decided, final returns missing", never as a lead. This adds a
condition. It replaces no existing one.

## Options considered

1. **Report a range.** Chosen. It makes no guess about what happened.
2. **Refuse any missing return.** Safest, and ADR-507 already does so. It would block old studies in
   which one tiny holding cannot be traced.
3. **Assume a typical loss.** Common in the literature, but the choice of number can create the result.

## Limits

- It covers buying once and holding. With several periods, apply it to each, using the weights at the start of that period.
- The range covers missing returns only. It says nothing about chance, costs or wrong prices.
- A cap that is only a guess is a stress test and cannot decide a result.
- Frozen studies keep their own rules. ADR-454 counts a departed company without a final return as sold at its last close
  and lists it. That does not change.

## How to reverse

Delete the module and its test. Nothing else uses it yet.
