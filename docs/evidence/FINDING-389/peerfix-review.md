# FINDING-389 peer wrapper mitigation independent review

Review target: ae97d0132..3cef02d86. Integrity-only; no actual market/GP input,
source retrieval, calibration, real study, economic outcome, or GP-policy adoption.

Decision: APPROVE a scoped finding-status update and factual old-lot cost
clarification. The integrated annual-June path mitigates the demonstrated
July exposure/carry defect on the constructed witness. It does NOT repair the
low-level adapter/interface or authorize the new exclusion policy. Historical
pinned witness remains valid and intentionally RED. Do not describe the new
policy as an approved scientific correction or claim actual-data prevalence.

Diff review: _schedules forms/ranks first and filters fallback names whose
TerminalEvent.last_close equals this formation, with no delisting return. It
filters both book and benchmark. No shared ADR454 account or low-level adapter
changes. The peer test checks schedules only; independently composed the new
_schedules into existing _leg/annual account below without running calibration.

Independent synthetic proof: ten invented names, June2011--June2016 monthly
flat paths, except S08 rises10% July2013. S09 has an unpriced July2013 ending
with June2013 last mark; synthetic future rosters remove S09 after2013 to avoid
inventing post-ending membership. Invented annual filings are fixture-only.
Book prior target June2012=[S08,S09]; June2013 after filtering=[S08]. Costs
c=0.001. Actual account June2013=-0.001, July2013=0.10000000000000009. This is
sale of the existing half S09 and purchase of half S08 at June, exactly the
previously missing sale/reinvestment turnover. Benchmark June=-0.0002 (remove
one of ten, reinvest to nine); July=0.01111111111111112 (S08's1/9 exposure).
Both leg carry-share maps are zero throughout this complete invented panel.
Thus an existing lot is SOLD AND CHARGED at June even though excluded from the
new target. The prose 'nothing bought, sold or charged' is false for old lots.
This is software-account conformance evidence, not GP economics.

Approved factual-only clarification: the excluded name is not bought into the
NEW June target. If carried from the previous formation, the existing June
rebalance liquidates that lot, and the unchanged account charges the resulting
sale/purchase turnover. Do not add a duplicate forced-sale cost or assert no
sale/no cost for an old lot. This explains actual unchanged arithmetic; it does
not select/adopt the peer's newly proposed future-ending-based exclusion policy.

Recommended concise status: HISTORICAL LOW-LEVEL CONFORMANCE DEFECT; demonstrated
annual-June wrapper exposure/carry path mitigated at3cef02d86 by revised proposed
construction. Historical witness retained; policy/input/independent adoption
review unresolved. Existing owner/eligible author must assess that policy,
including exclusion after ranking and retrospective non-executable timing.

The terminal endpoint June is not a traded formation in the frozen geometry;
this witness concerns an interior June rebalance and supplies no new endpoint
liquidation requirement. The old May-formation standalone witness lacks the
annual-June rebalance and therefore correctly remains RED. No threshold,
cohort, data bytes, source root, or shared scientific interface was altered.

Parent owns foreground fullgate/CI. No duplicate fullgate was run or claimed.

## Retained synthetic proof

`/tmp/qf-w51-s18-peerfix-synthetic.json` SHA256 `5ad3d7d1203773f171f0e53eded5e3a0881a4426b22dea59b902baa5a69dae57`

```json
{
  "scope": "invented annual June schedule/account composition; no calibration or study",
  "current_revision": "3cef02d86",
  "book_prior_formation": [
    "S08",
    "S09"
  ],
  "book_June2013_target": [
    "S08"
  ],
  "book_June2013_net": -0.001,
  "book_July2013_net": 0.10000000000000009,
  "benchmark_June2013_net": -0.0001999999999999999,
  "benchmark_July2013_net": 0.01111111111111112,
  "book_carried": {
    "2012": 0.0,
    "2013": 0.0,
    "2014": 0.0,
    "2015": 0.0,
    "2016": 0.0
  },
  "benchmark_carried": {
    "2012": 0.0,
    "2013": 0.0,
    "2014": 0.0,
    "2015": 0.0,
    "2016": 0.0
  }
}
```

Reproduction script retained at `/tmp/qf-w51-s18-peerfix-witness.py`, SHA256
`6f3eaa33639a50f60497fb930e3a8167185d3926a9db2f3f6c4d58eda2c4c607`.
It is the same constructed case above, saved without running an additional case.
Run from a source tree pinned at3cef02d86 with project Python and PYTHONPATH=backend.
