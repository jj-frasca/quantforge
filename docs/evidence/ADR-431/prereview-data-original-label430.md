# Independent data review — ADR430 before adoption

Decision: APPROVE WITH REQUIRED CLARIFICATIONS below; no implementation or source
execution approved before parent incorporates them. Reviewed exact proposed
ADR430 on2026Dec7, including the revised broader quote interval, seven-day fiscal
quote age, >=2positive historical P/E AND P/S values, full quote-basis-vintage audit
span, exact five-session lag and original-Fraction funded-account rules.

No tracked edit, implementation, acquisition, target source, prices, cohort root,
economic experiment or frozen-source replay occurred during this review.

## Required final clarifications

1. Filing chronology: require filed_date >= latest asserted annual report_end,
   and retained observation date/time compatible with that declared filing date.
   These are internal consistency checks on externally audited metadata, not proof
   of actual SEC availability. Without them an impossible future annual interval
   could be made eligible by a supplied earlier filed_date.
2. Each named financial operand must bind a FIXED allowed US-GAAP concept set for
   that field, as well as exact unit/context. An arbitrary us-gaap:Assets node
   cannot become revenue merely through the claim's field name. Freeze the sets
   from existing scorer/parser concept conventions before implementation; issuer
   extensions and unsupported concepts refuse, no inference after exposure.

These do not demand a general parser or any new numerical-guard project. They
make the proposed original-fact-to-scorer meaning and causality explicit.

## Why the revised scope is defensible

The source capability is one complete OFFLINE original-node/cover/audit/lag/price/
actual-score/funded-account pipeline over constructed data. It is materially
integrated, not another isolated CompanyFacts/filing witness or helper-only chain.
Actual historical acquisition remains unadopted and none is needed to implement
or validate this narrow capability. No new roster or dataset is selected here.

Manual audited claims appropriately replace universal selection/interpretation;
executable checks still verify each original numeric node, context issuer/period,
unit and scale/sign before producing model floats. Hashes do not authenticate SEC
origin, historical byte availability, filing labels or continuous security identity;
those external assumptions are now clearly distinguished from computed checks.

The no-capital-change domain is deliberately narrower than ADR429. The corrected
span through the declared vendor adjustment vintage is essential: post-evaluation
splits can otherwise rescale old vendor closes while old EPS remains unchanged.
All source/audit bounds and basis assertions must cover the full earlier-fact/
quote-to-vintage interval. Unknown span refuses before any account. Canonical
return prices and close/adj_factor valuation quotes remain separate roles.

Wider quote coverage and seven-day backward as-of maximum age close the earlier
risk that504decision prices supply no historical fiscal-end multiple prices.
Actual value acceptance must verify positive, usable P/E AND P/S observations
rather than let existing optional-blend semantics silently fabricate complete
source qualification. No production scorer formula or global threshold changes.

Five complete supplied sessions strictly after filed date, with selection/quotes
cut off at the previous close, is a coherent conditional information policy. A
calendar is a supplied audited claim, not an exchange certification. Later facts
must never alter earlier history/selection. Each252-close account has251intervals
and its own funded entry/liquidation; original-Fraction endpoints, matched controls
and unchanged native companion reports avoid fake switching or float-tie screens.

## Implementation conformance required for final approval

- Freeze/detach original inputs and returned evidence. Retain actual source bytes,
  exact source-node claims and original/priced histories in the complete result.
  Panel entry must revalidate source claims or reconstruct them; accepting a
  caller-built 'VerifiedOriginalFiling' containing only arbitrary history scalars
  would bypass the very node checks this capability claims to enforce.
- Numeric parsing must reject nonfinite/nil facts, unsupported transforms,
  continuations, ambiguous/duplicate IDs and malformed XML; do not resolve external
  entities/schemas. Match namespace-resolved concept/unit names, not local-name
  coincidences or broad namespace-substring tests. Preserve exact Decimal source
  values and original scale/sign before the checked float projection.
- Cover/security claims must be bound to exact retained original nodes and issuer.
  Consolidated financial contexts forbid dimensions; class-specific cover contexts
  may need separately stated supported rules. Do not accidentally require all
  security-cover facts to use dimensionless financial contexts unless that is an
  intentionally documented synthetic-only domain.
- Event evidence needs actual bytes/hash, date and independent audit binding;
  complete inventory and no-event continuity remain explicit assertions. Empty
  documents or missing dispositions cannot silently certify continuity. Any
  supplied split/change/ambiguity or unsupported amendment refuses the whole
  object, including the post-evaluation adjustment-vintage portion.
- Complete5x504 scores and every required price/control label must validate before
  account results. Reject stale/future annual join quotes, missing/failed quality,
  wrong symbol, missing eligible filing or source/basis/calendar contradictions.
  Do not average/drop/fill to manufacture coverage.
- TDD must observe collected RED before code. Cover wrong concept with otherwise
  valid context/unit, wrong issuer/unit/period, conflicting originals/DEI/class,
  chronology and fifth-session boundary, later-filing noninterference, audit-span
  refusal, full504 integration, and independent exact cost/wealth controls. Final
  research/data review must inspect actual integrated evidence and protected-file
  preservation; synthetic success is capability only.

Prior studies/cohorts418/422 stay frozen; pinned source/scorer/normalizer files,
all financial thresholds and generated records stay untouched. Zero actual
market/configuration/source trials or financial evidence are added by this review.
Alpha unchanged. One policy and synthetic fixtures do not create a legitimate
PBO/DSR/full-gate claim. Publish the complete reviewed capability and evidence
only after required foreground gates and exact CI, never parser fragments.

## Final pre-adoption conformance — APPROVE

Parent incorporated both required clarifications into the exact proposedADR:
fixed per-field concept whitelists, filed>=latestannualend and retrieval>=filed,
plus retained original claims with panel revalidation. Revised quote/audit/lag/
cost requirements reviewed above remain. APPROVE adoption and TDD implementation
of this complete OFFLINE constructed capability, subject to the listed final
implementation conformance checks. This is not approval of actual acquisition,
source coverage, historical economics or any frozen-root action.

Exact proposedADR SHA256: 28abaddaa2864ce1e240b5ddbb378f043cbe62ba000be9c85cc44b25a0618085

## Concrete interface proposal for cross-agent integration

Immutable OriginalPeriod(fiscal_year:int,start:date,end:date,
fact_ids:tuple[tuple[str,str],...]). Required field keys EXACTLY:
revenue, net_income, eps, shares_diluted, total_assets, total_current_assets,
total_current_liabilities, long_term_debt, gross_profit, operating_cash_flow,
retained_earnings, total_equity, capex. Thirteen raw operands; free_cash_flow
is derived OCF-capex, not a fourteenth source claim. Duplicate/missing/extra
field roles refuse. eps and shares_diluted should use only the diluted concepts
under this initial strict domain, never silently basic-EPS/basic-share fallbacks.

Immutable OriginalFiling(document:bytes,sha256:str,source_url:str,
retrieved_at:aware datetime,filed_date:date,accession:str,symbol:str,cik:int,
entity_name:str,periods:tuple[OriginalPeriod,...],
cover_ids:tuple[tuple[str,str],...],audit_reference:str).
cover_ids role keys should be actual DEI concept local names EXACTLY:
EntityCentralIndexKey, DocumentType, DocumentFiscalPeriodFocus,
DocumentFiscalYearFocus, DocumentPeriodEndDate, DocumentAnnualReport,
DocumentTransitionReport, TradingSymbol, Security12bTitle, SecurityExchangeName.
Require the three security-cover nodes to share a class context (or verified
identical class/context identity) to avoid pairing one class's symbol with
another class's title/exchange. Financial facts remain dimensionless.

verify_original_filing(claim:OriginalFiling)->VerifiedOriginalFiling retains
.claim and .history and exposes .filed_date,.symbol,.cik,.security_title,
.exchange,.source_sha256,.audit_reference. Forward immutable properties may
read claim fields; title/exchange are verified source text. Panel should call
verify_original_filing on each retained .claim at its trust boundary.
Do not treat the constructor name 'Verified' as proof of verification.

The source validator can intentionally restrict cover titles/exchange vocabulary
and DEI booleans/dates to a stated narrow literal domain; other representations
refuse. Common-equity classification must not be a substring test that accepts
'preferred stock convertible into common stock'. Numeric fields bind existing
US-GAAP field-tag sets, with diluted-onlyEPS/shares in this domain. Exact QName
namespaces, USD/share divide units, contexts and Decimal values are checked.
These are implementation conventions under the approved bounded source policy,
not adoption of actual original filings or a universal SEC parser.
