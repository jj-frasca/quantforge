# FINDING-478 — The tax check paired different periods ending on the same day

The dossier check could report a **three-point tax gap** from an
annual charge covering January 1 through December 31 and a payment
covering January 8 through December 31. Both figures qualified as
full years separately. The common end date hid a week of missing
coverage. This is a synthetic reproduction. The incidence in actual
filings is unknown.

## What changed

The [check command tests](../../backend/tests/unit/test_equity_page_checks.py)
use $90m expense, $30m payments and $2bn dossier revenue. Previously
the command divided the $60m difference by $2bn. It now reports no
comparable pair. A second fixture gives both payment spans in one
filing. The old annual fallback accepted the last row after the
trailing calculation rejected the ambiguity.

[ADR-523](../adr/ADR-523-matched-tax-periods.md) requires matching
dates for the year and both interim legs. The current period must
start immediately after the annual close and the comparative must
start at that year's opening. In the synthetic half-year tests the
diagnostic now falls back to the validated calendar year, explicitly
showing January 1 through December 31. Those annual figures are
$60m each. If even that pair is unsupported, the result is missing.
A year beyond the latest listed report cannot serve as a fallback
or anchor a trailing pair with reversed dates.

A matching 53-week filing with duplicate identical annual facts
still produces $40m per side. The test excludes a later revision at
the filing cutoff. The scalar trailing-year interface and the use of
dossier revenue as the scale are unchanged.

## Limits

This resolves period alignment only. It cannot establish whether
third-party tax payments were included, or reconcile a provision
with cash flow adjustments as in [Academy](FINDING-477-academy-tax-reconciliation.md).
No published inputs were replayed, and no company result is being
reclassified. No strategy trial, cost assumption, holdout, ranking
or evidence of after-cost outperformance changed.
