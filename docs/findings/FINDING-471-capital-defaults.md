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
the zero-default warning. Silence cannot establish completeness. Reconcile
both parts with the filing, including separately presented related-party
debt. Check missing charges against realized annual expenses before
drawing a conclusion.

Independent review preceded the synthetic checks. No figures are
imputed beyond the existing defaults. No published table, threshold,
ranking, trial count or cost assumption changed. This diagnostic
provides no new out-of-sample evidence.

## A recognized debt balance can still be incomplete

Apple's [2024 balance sheets](https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm)
show commercial paper separately from current term debt. Adding both to
accounts payable, other current liabilities and deferred revenue exactly
reconciles total current liabilities in both columns. The [tagged statement](https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/R5.htm)
identifies the debt lines as `CommercialPaper`, `LongTermDebtCurrent`
and `LongTermDebtNoncurrent`.

| Carrying amounts, $ millions | Sep 30, 2023 | Sep 28, 2024 | Change |
|---|---:|---:|---:|
| Commercial paper | 5,985 | 9,967 | +3,982 |
| Current term debt | 9,822 | 10,912 | +1,090 |
| Noncurrent term debt | 95,281 | 85,750 | −9,531 |
| Term debt alone | 105,103 | 96,662 | −8,441 |
| All three lines | 111,088 | 106,629 | −4,459 |

The [reconciliation](../evidence/FINDING-471/current_debt.py) passes
those three balances to the existing capital calculation, holding
unrelated inputs constant. Run it from `backend/` with
`PYTHONPATH=. uv run python ../docs/evidence/FINDING-471/current_debt.py`.

The calculation selects term debt alone without warning. It does not
recognize `CommercialPaper`. In a separate invented control replacing
that tag with `ShortTermBorrowings`, the current term debt still takes
precedence. Supplying a constructed `DebtCurrent` total alongside both
components restores the three-line amount. Summing every tag would
double count the two current components in that control.

The omission understates added capital by **$3,982 million** with all
other inputs fixed. That is the change in the omitted balance. Neither
the ending balance nor the year's net financing cash flow measures it.
The opening balance also enters the 5% test through absolute opening
capital. This check uses one filing's comparative figures and invented
non-debt inputs. It does not reproduce a historical CompanyFacts
response, estimate Apple's return on capital or change any ranking.

With `--show-defaults`, the command now flags nonzero USD
`CommercialPaper` and `ShortTermBorrowings` balances left out of the
current debt selection at each reported year end. It names the selected
line, if any. For example, a selected `DebtCurrent` may already include
the short borrowings. Check the balance sheet and note before making
any adjustment. The messages go to stderr and do not change the JSON
or certify that all debt was identified.
