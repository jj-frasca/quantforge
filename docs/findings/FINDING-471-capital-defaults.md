# FINDING-471 — Distinguish missing capital inputs from filed zeros

The capital calculation can show a plausible return even when no
recognized debt balance or annual amortization survives selection.
[Gentex](FINDING-469-gentex-amortization.md) reported an expense in
its annual note despite a zero in the table. [KinderCare](FINDING-470-kindercare-opening-debt.md)
owed $1,359m at a date where the table showed no debt. The published
rows alone cannot tell us which disclosures were in the original feed.

From `backend/`, use an authorized saved CompanyFacts response:

```sh
PYTHONPATH=. uv run python scripts/company_dossier.py capital --show-defaults companyfacts.json
```

Read stderr alongside the unchanged JSON. For example, the synthetic
[CLI test](../../backend/tests/unit/test_capital_defaults.py) prints:

```text
2022-12-31: debt defaulted to zero (no recognized USD balance)
2024-12-28: amortization defaulted to zero (no eligible annual USD fact)
```

That example still reports $51m added and a $5m increase in annual
profit. An opening debt omission can overstate capital added and
understate the opening balance used for the 5% eligibility test.
Missing closing debt can understate capital added. An intermediate
balance affects a comparison starting there, but does not enter the
change between two other dates.

Opening amortization enters starting profit only. Subsequent annual
charges enter capital added, and the last also enters ending profit.
Use the [annual source audit](FINDING-463-capital-amortization-lineage.md)
for conflicting amounts and periods between year ends.

The check uses the same input maps as the calculation. One recognized
current or long-term balance, including an explicit zero, suppresses
the debt warning. Silence cannot establish completeness. Reconcile
both parts with the filing, including separately presented related-party
debt. Check missing charges against realized annual expenses before
drawing a conclusion.

Independent review preceded the synthetic checks. No figures are
imputed beyond the existing defaults. No published table, threshold,
ranking, trial count or cost assumption changed. This diagnostic
provides no new out-of-sample evidence.
