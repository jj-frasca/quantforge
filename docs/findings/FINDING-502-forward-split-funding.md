# Finding 502 — An unexplained doubling of units can add a spurious $500.50 funding need

On the invented path in [ADR-526](../adr/ADR-526-forward-split-funding.md),
a holder buys 100 shares at $10 and pays $1. After delivery a two-for-one
split takes the holding to 200 shares at $5. A sale of 40 shares the next
day nets $199.80 after 10 basis points. The account ends with $800 of
stock and $199.80 of cash once proceeds arrive.

| How the path is represented | Required opening cash | Fee on split date |
| --- | ---: | ---: |
| Constant basis, sell 20 at $10 | $1,001 | $0 |
| Raw basis with confirmed split, sell 40 at $5 | $1,001 | $0 |
| Raw quantities misclassified as another purchase | $1,501.50 | $0.50 |

The last row requires an explicit extra trade instruction. With neither
that instruction nor a split, the audit refuses the unexplained change.
A price move alone still cannot distinguish a purchase from a split.

The shared account now applies a confirmed whole forward multiple to
delivered units before the closing trade. Existing cash claims retain
their amounts. Later ordinary dividends use the new units. An unsettled
purchase or a simultaneous dividend ex-date prevents use of this treatment.

Independent review preceded the fixed synthetic comparison. Property tests
also compare same-session trades on both bases. No security, market sample,
strategy trial, held observation or actual fee estimate entered the check.
The result resolves an accounting ambiguity without establishing alpha.

Before a historical study, obtain independently authorized class-level
events with effective trading sessions and delivery terms. Reconcile
those against raw prices, distributions and the benchmark. Monthly
share-count changes cannot date that transition, and an options contract
does not establish [fractional settlement](FINDING-498-option-adjustment-notices.md).
Keep such cases outside this implementation and unresolved in any
coverage assessment. Do not remove affected names to make a test run.
