# FINDING-592 — Open Source Asset Pricing has a long leg but no execution record

**Hold before data access.** The October 2026 release documents a
long-only candidate. Its published return schema cannot establish what
an investor would pay to trade it. Separately, the authors give broad
reuse permission, but the documents reviewed do not settle upstream
rights for our intended use. Neither issue is resolved by changing the
download location.

## Documentation checked December 30, 2026

| Record | What it establishes |
|---|---|
| [Authors' release page](https://www.openassetpricing.com/data/) | October 2026, code 2.1.0, mostly through December 2025. The release switches to CRSP CIZ and revises earlier signals. Historical observations would be retrospective. |
| [Dataset card at the reviewed commit](https://huggingface.co/datasets/OpenSourceAP/CrossSection/raw/ad1dfba5a6d80c4ce53ce6b8127f5a949dda1e40/README.md) | The authors explicitly license data under CC BY 4.0 and link the monthly value-weighted quintile file. The card is stronger evidence than a metadata tag alone. |
| [October release notes](https://huggingface.co/datasets/OpenSourceAP/CrossSection/raw/dd1054254c4501776432caa6d7ce5ecd9586f6a9/Release%20Notes%202026.10.md) | The Data-Release-2026.10 branch resolved to a different revision from the card. Its notes were readable. README.md, LICENSE, LICENSE.md and LICENSE.txt returned EntryNotFound at that revision. This does not negate the card or imply a missing portfolio. |
| [Federal Reserve paper and downloads](https://www.federalreserve.gov/econres/feds/open-source-cross-sectional-asset-pricing.htm) | The older 205-predictor monthly download contains spreads. Long minus short cannot identify the long return. The [Board's notice](https://www.federalreserve.gov/disclaimer.htm) cannot grant rights to all linked third-party material. |

The specific candidate is
`Portfolios/Full Sets Alt/PredictorAltPorts_QuintilesVW.parquet`.
The card distinguishes numbered portfolios from `LS`. Monthly returns
are percentages dated at month end. A quantile has zero `Nshort`.
“Long” file layout alone says nothing about direction. Verify the
economic sort sign, bin numbering, weighting and signal publication lag
before choosing a leg. No portfolio, signal file, preview or outcome
was opened. These are documentation revisions, not payload checksums.

## Rights and costs are separate decisions

[CC BY 4.0 sections 1–3](https://creativecommons.org/licenses/by/4.0/legalcode.en)
permit copying and adaptation within the rights the authors can grant.
That supports local retention and private analysis of covered material.
For shared work credit Andrew Y. Chen and Tom Zimmermann, *Open Source
Cross Sectional Asset Pricing*, Critical Finance Review (2022), link
the source and license, keep required notices and mark changes.

The [authors' build documentation](https://github.com/OpenSourceAP/CrossSection/blob/v2.1.0/README.md)
identifies CRSP inputs. [CRSP describes licensed access](https://www.crsp.org/research/crsp-us-stock-databases/).
Neither establishes whether restrictions attach to this particular
aggregate. I found no basis to assert either a blanket prohibition or
complete clearance. Before any retrieval, require a dated director
decision covering the exact aggregate, retention of immutable copies,
private AI processing and publication of derived results. Confirm
benchmark rights separately. No upload of source material is implied.

Counts and returns cannot distinguish unchanged holdings from a complete
replacement with the same number of names. Even unchanged names can
require trading after weights drift. The documented monthly fields lack
target and drifted weights, traded notional, spreads and impact. A
full-turnover assumption cannot verify actual costs. A numbered portfolio
also supplies no assurance of executable size or timely constituent
availability. This cannot fill a paper account or reproduce the project's
point-in-time combined score.

## One candidate considered and stopped

The hypothesis is that firms issuing fewer net shares face less dilution
and may invest more selectively. [ADR-499](../adr/ADR-499-industry-hypothesis-batch.md)
already tried three industry issuance windows without passing its screen.
[ADR-501](../adr/ADR-501-large-company-batch.md) explicitly omitted
company issuance while ADR-454 and ADR-480 were pending. A company sort
is related research. Neither those holds nor prior trial counts reset.

Independent review supported a hold. The following describes what would
have to be feasible before proposing an experiment.

- One fully funded, unlevered, value-weighted lowest net issuance quintile,
  one trailing 12-month split-adjusted share change definition, no alternate
  weighting or signal search. Exact availability in the archive is unverified.
- Compare with a passive value-weighted portfolio of the same eligible
  universe and an independently authorized S&P 500 total-return series
  in USD. No benchmark source has been cleared by this review.
- Require timely formation records and dated trades or independently
  documented net series with equivalent costs. Include entry, rebalancing,
  corporate actions, delistings and exit. Apply consistent implementation
  costs to the passive portfolio and retain the gross index hurdle.
- A possible blind window was January 2027 through December 2036, with
  one final look. It requires authorization, an independently reviewed
  protocol and immutable formation records before the first trade date.
  An annual retrospective file cannot create that record. If the start
  is missed, discard the window. No backfill.
- Count one additional idea and setting if adopted, preserving prior
  attempts and all applicable validation gates. Require positive compounded
  net excess against both comparators and statistical support against both
  under predeclared dependence and multiplicity controls. Failure against
  either ends the claim.

No window was reserved, no test registered and no return measured.
The decision changes only if both source rights and execution evidence
become available.
