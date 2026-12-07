# ADR430 data-loader implementation receipt

Owned tracked paths ONLY:
- backend/app/data/original_filing_bundle.py
- backend/tests/unit/test_original_filing_bundle.py
No other tracked path, data file, source, cohort root, network, commit or push touched.

Actual collected RED: before module existed, pytest collected and failed
 test_original_nodes_produce_complete_attributed_history inside its body with
 ModuleNotFoundError: app.data.original_filing_bundle.
 /tmp/qf-w50-s1-430-data-red.log; CLOSED1, not a collection/import error.
Command: cd backend && .venv/bin/python -m pytest -m 'not live and not integration'
 tests/unit/test_original_filing_bundle.py -x -q

Implemented exact agreed source-claim API and restricted XML/XHTML node verifier.
OriginalFiling retains original bytes, role-to-node claims, filing/external audit
metadata and immutable periods. Verified wrapper retains .claim and .history plus
forward properties and .exact_values of original Decimal strings. Panel entry
must reverify .claim, never trust manually constructed verified-history scalars.

Checks: actual byte hash; UTF8-only safe lxml XML with no DTD/entities/network;
unique retained IDs; fixed13financialrole/10DEIrole maps; correct namespaces,
USGAAP concepts and USD/share/divide units; exact context issuer/SEC scheme and
annual/instant dates; dimensionless financials; annual/FY/nontransition DEI;
source-bound common-class title/exchange/symbol; same context for three security
cover nodes; physical/fiscal annual continuity and filing/observation chronology.
No fallback concepts outside frozen field whitelists; diluted EPS/shares only.

Inline numeric domain supports plain decimals and explicit dot-decimal grouped
transforms, exact integral scale and negative sign. Unsupported kinds/transforms/
continuations/nil/nested facts refuse. Decimal exponent construction is exact
under caller precision; raw inputs must project to finite nonzero model floats
when source is nonzero. FCF is source OCF-capex before float projection via exact
Fraction, independent of ambient Decimal context. No production scorer changes.

Initial GREEN26tests0.54s. Final expanded meaningful GREEN31tests0.54s CLOSED0,
/tmp/qf-w50-s1-430-data-final.log. Hypothesis checks original scaled integer
extraction under30bounded examples; exact-context and adverse cases include
validXMLwrongconcept, basic-EPS substitution, wrong issuer/unit/date/DEI/class,
classcontext mismatch, forged hash/unchecked copies, unsafeXML, nil, missingroles,
unsupported transforms and very small/large unrepresentable scalars. Independent
Fraction/low-Decimal-precision control verifies original exact numeric scaling.

Ruff lint/format on both owned files PASS. Strict module mypy PASS:
cd backend && .venv/bin/python -m ruff check app/data/original_filing_bundle.py
 tests/unit/test_original_filing_bundle.py
cd backend && .venv/bin/python -m ruff format --check app/data/original_filing_bundle.py
 tests/unit/test_original_filing_bundle.py
cd backend && .venv/bin/python -m mypy app/data/original_filing_bundle.py

Full gate, final independent integrated result review and publication belong to
parent; none claimed here. Research-expert was notified early of stable API and
reports its panel fixtures now integrate. Input capability only: no actual source
coverage, historical security truth, OOS economics or alpha evidence established.
