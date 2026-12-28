# FINDING-463 — Trace which amortization figures enter the capital calculation

The [H&R Block correction](../evidence/FINDING-420/corrections.json)
describes two ways to understate capital added. A later comparative
replaced $83.4m with $61.1m. A separate $13.8m transition period
fell outside the full years. The capital command reports the distance
between year ends. It cannot show which disclosure supplied a value.

## Reproduce the source check

From `backend/`, run
`PYTHONPATH=. uv run python scripts/company_dossier.py capital-amortization <companyfacts.json>`
on an authorized saved response. The command writes only to standard
output. Amounts are in reported USD. The original `capital` command
continues to report millions.

The [CLI tests](../../backend/tests/unit/test_capital_amortization.py)
use invented filings with the correction's amounts. They demonstrate
the following distinctions without fetching or replaying issuer data.

| Observation | What appears in the audit |
|---|---|
| April 2021 year end | Selected $61.1m and conflicting $83.4m with separate accessions |
| May 1 through June 30, 2021 | A 61-day gap for both affected starting dates |
| Transition disclosure supplied | $13.8m short fact alongside the gap, excluded from annual totals |
| Transition disclosure absent | Same gap with no inferred amount |
| Explicit zero versus missing | A selected row with zero USD versus a null selection |

For each start, coverage begins after the opening balance. The opening
year can affect the change in profit but its amortization is never
added to the subsequent investment. An overlapping flow is clipped
for counting dates only. An identical disclosure is retained separately
and counts toward neither a conflict nor another charge.

Independent review preceded implementation under
[ADR-522](../adr/ADR-522-capital-amortization-lineage.md). The two
synthetic variants preserve the original capital output byte for byte.
The audit cannot tell which filing is economically correct, validate
other inputs or reconstruct the vintage available to an investor.
Read the original filing before correcting any ratio. No new market
data, strategy trial, costs, holdout or evidence of alpha.
