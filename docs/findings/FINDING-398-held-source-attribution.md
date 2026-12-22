# FINDING-398 — A past holding could inherit a later fallback

2026-12-22. Resolves the two open source disclosures from FINDING-397
for completed monthly evaluations under ADR-488.

At 97cd1f64d the receipt intersected all panel fallbacks with all benchmark
names ever held. The synthetic runner reported S00, S01 and S24. S00 had
left the benchmark at the last mark, S24's next month was outside the
evaluation and only S01 actually incurred the zero month. Neither leg's
source flags survived panel assembly. These are disclosure defects. No
incorrect return or actual incidence was demonstrated.

The same test now reports S01 in the benchmark only. The formation owns
its following July through June, so a last close at formation counts and
one at the following June belongs to the next schedule, if any. Repeated
flags count per step. A three-month carry from one gap yields one gap flag.
Late ending flags describe fallback provenance separately from booked
steps, and pending acquisitions create no fictional source flags.

The three new tests failed before the patch. All 34 runner and input tests
passed afterward. A paired synthetic run gave p-values 1.0558099293689291e-24
and 1.0558099293689207e-24. The cause of this last-digit variation was not
isolated. The test now directly requires byte-identical net series on both
legs, identical gate decisions and verdict, and agreement within 1e-12
relative for that diagnostic comparison. The production p cutoff is unchanged.
No new trial, input approval, price, cohort, freeze or alpha evidence.
