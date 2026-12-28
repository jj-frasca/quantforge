# Finding 495 — Separate same-day earnings and borrowing filings by SEC item

[Finding 494](FINDING-494-maximus-exam-incentive.md) traced an earnings
reference to a credit amendment. Maximus filed **both 8-Ks on November 19,
2026**. A date and issuer cannot distinguish them. The existing dossier
check surfaced the borrowing accession without identifying the results
candidate.

| SEC filing index | Items | Candidate list |
|---|---|---|
| [0001032220-26-000048](https://www.sec.gov/Archives/edgar/data/1032220/000103222026000048/0001032220-26-000048-index.htm) | 2.02, 9.01 | Results |
| [0001032220-26-000052](https://www.sec.gov/Archives/edgar/data/1032220/000103222026000052/0001032220-26-000052-index.htm) | 1.01, 2.01, 2.03, 9.01 | Borrowing |

The read-only [dossier check](../../backend/scripts/company_dossier.py)
now prints `results_filings` alongside `borrowing_filings`. From the
backend directory, use saved responses for the same issuer.

```sh
PYTHONPATH=. uv run python scripts/company_dossier.py check companyfacts.json submissions.json inputs.json
```

Look for Item 2.02 on Form 8-K or 8-K/A filed after the newest known
period end through the price date, inclusive of that last date. Filing
date controls the window. The event date can differ and the earnings
release may precede the periodic filing. Multiple candidates can qualify.
A single accession can announce both results and financing.

The [command test](../../backend/tests/unit/test_equity_page_checks.py)
uses those index labels with synthetic model and financial inputs. It
verifies the separate lists and unchanged files. This does not check a
historical dossier run. Read the actual exhibit to verify the period,
metric and units. Confirm time of availability separately. A same-day
filing may arrive after a decision. Earlier filings, missing item labels,
older amendments and other forms can escape the list. No source was
admitted for trading and no scores, frozen observations or trials changed.
